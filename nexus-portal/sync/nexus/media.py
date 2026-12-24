"""Pictures and films in the sizes the portal wants. Nothing is written next to the originals, results go to a working folder and are deleted after the upload."""
import hashlib
import io
import json
import shutil
import threading
from pathlib import Path

from PIL import Image, ImageOps

from .config import Stop

EDITION = '1'                 # change it when the conversion changes: everything is then converted anew
THUMB, VIEW = 480, 1600
FULL_MAX = 4_000_000
VIDEO_MAX = 45_000_000
TYPES = {'.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.mp4': 'video/mp4', '.csv': 'text/csv; charset=utf-8', '.json': 'application/json'}
Image.MAX_IMAGE_PIXELS = 250_000_000


class Bad(Exception):
    """A file that is no use: broken, empty, one colour."""


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for part in iter(lambda: f.read(1 << 20), b''):
            h.update(part)
    return h.hexdigest()


def strip_jpeg(data):
    """JPEG without remarks, EXIF and the like, the picture itself stays bit for bit. Returns None when the file is not built as expected."""
    if data[:2] != b'\xff\xd8':
        return None
    out, i = bytearray(b'\xff\xd8'), 2
    while i+4 <= len(data):
        if data[i] != 0xff:
            return None
        mark = data[i+1]
        if mark == 0xff:
            i += 1
            continue
        if mark == 0xda:
            return bytes(out+data[i:])
        size = int.from_bytes(data[i+2:i+4], 'big')
        keep = mark not in (0xe1, 0xfe) and not 0xe3 <= mark <= 0xed and mark != 0xef
        if keep:
            out += data[i:i+2+size]
        i += 2+size
    return None


def open_picture(path):
    try:
        im = Image.open(path)
        im.load()
    except (OSError, ValueError, SyntaxError) as e:
        raise Bad(f'Bild nicht lesbar ({type(e).__name__})') from e
    if im.width < 32 or im.height < 32:
        raise Bad('Bild zu klein')
    return im


def flat(im):
    """True when the picture shows one colour only, for example a black frame."""
    small = im.convert('L').resize((64, 36), Image.BOX)
    lo, hi = small.getextrema()
    return hi-lo < 4


def face(im):
    """Tiny grey copy, enough to tell whether two pictures show nearly the same."""
    return list(im.convert('L').resize((24, 14), Image.BOX).tobytes())


def alike(a, b, limit=2.0):
    """Nearly the same picture: mean difference of the tiny copies below `limit` of 255."""
    return bool(a and b) and len(a) == len(b) and sum(abs(x-y) for x, y in zip(a, b))/len(a) < limit


def scaled(im, width, top=16000):
    k = min(1, width/im.width, top/im.height)
    return im if k >= 1 else im.resize((max(1, round(im.width*k)), max(1, round(im.height*k))), Image.LANCZOS)


def webp(im, quality):
    b = io.BytesIO()
    im.save(b, 'WEBP', quality=quality, method=5)
    return b.getvalue()


def jpeg(im, quality):
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=quality, optimize=True, progressive=True, subsampling=0 if quality >= 90 else 2)
    return b.getvalue()


def thumb(im):
    """At most 480 px wide. Very tall sheets show their upper part, a strip 20 px wide helps nobody."""
    if im.height > im.width*1.6:
        im = im.crop((0, 0, im.width, round(im.width*1.25)))
    return webp(scaled(im, THUMB), 74)


class Set:
    """Files of one content. The folder in the store is named after the content of all of them."""

    def __init__(self):
        self.parts = []

    def add(self, role, ending, data, **more):
        self.parts.append((role, ending, data, more))

    def write(self, work):
        name = hashlib.sha256(b''.join(hashlib.sha256(d).digest() for _, _, d, _ in self.parts)).hexdigest()[:16]
        folder = Path(work)/name
        folder.mkdir(parents=True, exist_ok=True)
        files = []
        for role, ending, data, more in self.parts:
            (folder/f'{role}{ending}').write_bytes(data)
            files.append({'role': role, 'path': f'{name}/{role}{ending}', 'type': TYPES[ending], 'bytes': len(data), **more})
        return files


class Converter:
    def __init__(self, work, quiet, ffmpeg=''):
        self.work, self.quiet = Path(work), quiet
        self.ffmpeg = ffmpeg or shutil.which('ffmpeg')
        self.ffprobe = str(Path(self.ffmpeg).with_name('ffprobe'+Path(self.ffmpeg).suffix)) if self.ffmpeg else None
        self.film = threading.Lock()

    def picture(self, path):
        self.quiet.wait()
        path = Path(path)
        im = open_picture(path)
        if flat(im):
            raise Bad('Bild zeigt nur eine Farbe')
        raw = strip_jpeg(path.read_bytes()) if im.format == 'JPEG' and path.stat().st_size <= FULL_MAX else None
        turned = im.getexif().get(0x0112, 1) != 1
        im = ImageOps.exif_transpose(im)
        if im.mode != 'RGB':
            back = Image.new('RGB', im.size, (16, 18, 24))
            rgba = im.convert('RGBA')
            back.paste(rgba, mask=rgba.getchannel('A'))
            im = back
        s = Set()
        small = scaled(im, THUMB)
        s.add('thumb', '.webp', thumb(im), w=small.width, h=min(small.height, round(small.width*1.25)) if im.height > im.width*1.6 else small.height)
        v = scaled(im, VIEW)
        s.add('view', '.webp', webp(v, 80), w=v.width, h=v.height)
        if raw and not turned:
            s.add('full', '.jpg', raw, w=im.width, h=im.height)
        else:
            for q in (90, 86, 82, 76, 70, 60):
                data = jpeg(im, q)
                if len(data) <= (FULL_MAX if im.width > 2000 or im.height > 2400 else 900_000) or q == 60:
                    break
            if len(data) > FULL_MAX:
                raise Bad('Bild bleibt auch verkleinert über 4 MB')
            s.add('full', '.jpg', data, w=im.width, h=im.height)
        return s.write(self.work), face(im)

    def probe(self, path):
        if not self.ffprobe:
            raise Stop('ffmpeg fehlt. Filme lassen sich ohne ffmpeg nicht umwandeln.')
        code, out, err = self.quiet.run([self.ffprobe, '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', str(path)])
        if code:
            raise Bad('Film nicht lesbar')
        d = json.loads(out)
        v = next((x for x in d['streams'] if x['codec_type'] == 'video'), None)
        if not v:
            raise Bad('Film ohne Bild')
        a, b = map(float, v['r_frame_rate'].split('/'))
        return dict(w=v['width'], h=v['height'], fps=a/b if b else 30, seconds=float(d['format']['duration']), audio=any(x['codec_type'] == 'audio' for x in d['streams']))

    def video(self, spec):
        """spec: path, optional start and end in seconds. Or frames (pattern of ffmpeg), first, count, fps."""
        self.quiet.wait()
        with self.film:
            return self._video(spec)

    def _video(self, spec):
        if spec.get('frames'):
            seconds, audio, fps = spec['count']/spec['fps'], False, spec['fps']
            source = ['-framerate', str(fps), '-start_number', str(spec['first']), '-i', str(spec['frames'])]
            with Image.open(str(spec['frames']) % spec['first']) as im:
                w, h = im.size
            cut = ['-frames:v', str(spec['count'])]
        else:
            info = self.probe(spec['path'])
            start, end = spec.get('start') or 0, min(spec.get('end') or info['seconds'], info['seconds'])
            seconds, audio, fps, w, h = end-start, info['audio'], info['fps'], info['w'], info['h']
            source = (['-ss', f'{start:.3f}'] if start else [])+['-i', str(spec['path'])]
            cut = ['-t', f'{seconds:.3f}']
        if seconds < .5:
            raise Bad('Film kürzer als eine halbe Sekunde')
        out = self.work/f'film_{threading.get_ident()}.mp4'
        self.work.mkdir(parents=True, exist_ok=True)
        try:
            for height in [x for x in (1080, 720) if x < h] or [h]:
                high = min(h, height) if h > 1080 or height < 1080 else h
                rate = VIDEO_MAX*8*.9/seconds-(160_000 if audio else 0)
                k = high/h
                size = (round(w*k/2)*2, round(h*k/2)*2)
                command = [self.ffmpeg, '-v', 'error', '-y', *source, *cut, '-map_metadata', '-1', '-map', '0:v:0', *(['-map', '0:a:0', '-c:a', 'aac', '-b:a', '160k'] if audio else []),
                           '-vf', f'scale={size[0]}:{size[1]}:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '23',
                           '-maxrate', f'{min(rate, 9_000_000):.0f}', '-bufsize', f'{min(rate, 9_000_000)*2:.0f}', '-threads', '2', '-movflags', '+faststart', str(out)]
                code, _, err = self.quiet.run(command)
                if code:
                    raise Bad('ffmpeg: '+(err.strip().splitlines() or ['unbekannter Fehler'])[-1][:160])
                if out.stat().st_size <= VIDEO_MAX:
                    break
            if out.stat().st_size > VIDEO_MAX:
                raise Bad('Film bleibt über 45 MB')
            code, still, err = self.quiet.run([self.ffmpeg, '-v', 'error', '-ss', f'{seconds*spec.get("poster", .35):.2f}', '-i', str(out), '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'])
            if code or not still:
                raise Bad('Kein Standbild aus dem Film')
            im = Image.open(io.BytesIO(still)).convert('RGB')
            s = Set()
            small, p = scaled(im, THUMB), scaled(im, VIEW)
            s.add('thumb', '.webp', webp(small, 74), w=small.width, h=small.height)
            s.add('poster', '.webp', webp(p, 80), w=p.width, h=p.height)
            s.add('video', '.mp4', out.read_bytes(), w=size[0], h=size[1], seconds=round(seconds, 2), fps=round(fps, 2), audio=audio)
            return s.write(self.work), face(im)
        finally:
            out.unlink(missing_ok=True)

    def table(self, path):
        """Measured values as a file to download."""
        s = Set()
        s.add('data', Path(path).suffix.lower(), Path(path).read_bytes())
        return s.write(self.work), None

    def drop(self, files):
        for f in {x['path'].split('/')[0] for x in files}:
            shutil.rmtree(self.work/f, ignore_errors=True)
