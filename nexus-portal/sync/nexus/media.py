"""Pictures and films in the sizes the portal wants. Nothing is written next to the originals, results go to a working folder and are deleted after the upload."""
import base64
import hashlib
import io
import json
import shutil
import threading
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from .config import Stop

EDITION = '1'                 # change it when the conversion changes: everything is then converted anew
THUMB, VIEW = 480, 1600
FULL_MAX = 4_000_000
VIDEO_MAX = 45_000_000
RATE, RATE_SMALL = 6_000_000, 4_000_000     # bits per second at most, for 1080 and for 720 lines. More would only make a phone wait
COLOUR = 'out_range=tv:out_color_matrix=bt709,format=yuv420p'      # what every phone expects. Game pictures come with full range, which some players show too dark
TYPES = {'.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.mp4': 'video/mp4', '.csv': 'text/csv; charset=utf-8', '.json': 'application/json'}
Image.MAX_IMAGE_PIXELS = 250_000_000


class Bad(Exception):
    """A file that is no use: broken, empty, one colour."""


def fingerprint(spec):
    """Name for the content of a film that lies there as single pictures: sizes of the pictures and of the sound. Reading thousands of files would take minutes."""
    h = hashlib.sha256()
    for n in range(spec['count']):
        h.update(b'%d,' % Path(str(spec['frames']) % (spec['number']+n)).stat().st_size)
    for f in spec.get('sound') or []:
        h.update(digest(f).encode())
    return h.hexdigest()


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


FACE = (48, 27)


def face(im):
    """Tiny grey copy as text, enough to tell whether two pictures show nearly the same."""
    return base64.b64encode(im.convert('L').resize(FACE, Image.BOX).tobytes()).decode()


def alike(a, b, mean=1.5, single=14):
    """Nearly the same picture: neither the mean nor any single spot of the tiny copies differs much (of 255)."""
    if not a or not b or len(a) != len(b):
        return False
    d = [abs(x-y) for x, y in zip(base64.b64decode(a), base64.b64decode(b))]
    return sum(d)/len(d) < mean and max(d) < single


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


def labels(w, h, words):
    """Transparent picture with one word in the corner of the upper and of the lower half, and a line between them."""
    im = Image.new('RGBA', (w, h))
    d, font = ImageDraw.Draw(im), ImageFont.load_default(size=round(w/30))
    for n, word in enumerate(words):
        x, y = round(w/60), round(h/2*n+w/60)
        a, b, c, e = d.textbbox((x+12, y+8), word, font=font)
        d.rounded_rectangle((a-12, b-8, c+12, e+8), 8, fill=(12, 14, 20, 210))
        d.text((x+12, y+8), word, font=font, fill=(240, 236, 226, 255))
    d.rectangle((0, h//2-1, w, h//2+1), fill=(12, 14, 20, 255))
    return im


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
        """spec: `path` of a film, or `frames` (pattern such as film_%04d.jpg), `number` of the first picture, `count`, `fps` and `sound` (sound files, one after the other).
        Optional: `start` and `end` in seconds, `height` and `rate` (upper limits for size and bits per second), `below` (a second spec that is shown under the first one, in step), `words` (a label for each of the two), `poster` (part of the film)."""
        self.quiet.wait()
        with self.film:
            return self._video(spec)

    def _open(self, spec, n):
        """(arguments for ffmpeg, facts, label of the sound or None, filter of the sound) of one source that becomes input number n."""
        start = spec.get('start') or 0
        if spec.get('frames'):
            fps, sound = spec['fps'], spec.get('sound') or []
            with Image.open(str(spec['frames']) % spec['number']) as im:
                w, h = im.size
            info = dict(w=w, h=h, fps=fps, seconds=spec['count']/fps, audio=bool(sound))
            args = ['-framerate', str(fps), '-start_number', str(spec['number']+round(start*fps)), '-i', str(spec['frames'])]
            for f in sound:
                args += ['-i', str(f)]
            return args, info, ''.join(f'[{n+1+k}:a]' for k in range(len(sound)))+f'concat=n={len(sound)}:v=0:a=1,atrim=start={start:.4f},asetpts=PTS-STARTPTS[a]' if sound else ''
        info = self.probe(spec['path'])
        return [*(['-ss', f'{start:.3f}'] if start else []), '-i', str(spec['path'])], info, f'[{n}:a:0]anull[a]' if info['audio'] else ''

    def _video(self, spec):
        source, info, sound = self._open(spec, 0)
        start, end = spec.get('start') or 0, min(spec.get('end') or info['seconds'], info['seconds'])
        seconds, audio, fps, w, h = end-start, info['audio'], info['fps'], info['w'], info['h']
        words, before = self.work/f'worte_{threading.get_ident()}.png', '[0:v]'
        if spec.get('below'):
            n = source.count('-i')
            more, _, _ = self._open(spec['below'], n)
            source += [*more, '-i', str(words)]
            before = f'[0:v]scale={w}:{h}:{COLOUR}[o];[{n}:v]scale={w}:{h}:{COLOUR}[u];[o][u]vstack[s];[s][{source.count("-i")-1}:v]overlay=0:0,'
            h *= 2
        if seconds < .5:
            raise Bad('Film kürzer als eine halbe Sekunde')
        out = self.work/f'film_{threading.get_ident()}.mp4'
        self.work.mkdir(parents=True, exist_ok=True)
        if spec.get('below'):
            labels(w, h, spec['words']).save(words)
        try:
            most = min(h, spec.get('height') or 1080)
            for height in sorted({most, min(most, 720)}, reverse=True):
                rate = min(VIDEO_MAX*8*.9/seconds-(160_000 if audio else 0), spec.get('rate') or (RATE if height > 720 else RATE_SMALL))
                if height > 720 and rate < 3_000_000:
                    continue
                k = height/h
                size = (round(w*k/2)*2, round(h*k/2)*2)
                command = [self.ffmpeg, '-v', 'error', '-y', *source, '-t', f'{seconds:.3f}', '-map_metadata', '-1', '-filter_complex', f'{before}scale={size[0]}:{size[1]}:flags=lanczos:{COLOUR}[v]'+(';'+sound if sound else ''), '-map', '[v]', *(['-map', '[a]', '-c:a', 'aac', '-b:a', '160k'] if audio else []),
                           '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '23',
                           '-maxrate', f'{rate:.0f}', '-bufsize', f'{rate*2:.0f}', '-threads', '2', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', str(out)]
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
            words.unlink(missing_ok=True)

    def table(self, paths):
        """Measured values as a file to download. Several tables with the same head become one."""
        data = b''
        for path in paths:
            text = Path(path).read_bytes()
            data += text if not data else b'\n'.join(text.splitlines()[1:])+b'\n'
        s = Set()
        s.add('data', Path(paths[0]).suffix.lower(), data)
        return s.write(self.work), None
