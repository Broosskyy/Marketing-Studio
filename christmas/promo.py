"""Generate localized social cards and silent, captioned portrait videos."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont, ImageOps

root = Path(__file__).resolve().parent
output = root / "marketing"
output.mkdir(parents=True, exist_ok=True)
fonts = Path("/usr/share/fonts/truetype/dejavu")
palette = {"dark": "#172923", "cream": "#fff5dc", "gold": "#f0d091", "mute": "#d8d0bb"}
panels = {
    key: Image.open(root / "art" / f"{key}.jpg").convert("RGB")
    for key in ("kids", "fantasy", "adults")
}

copy = {
    "DE": {
        "story": "DER STERN IM NACHTZUG",
        "hook": "Drei Schachteln.\nEin echter Stern.",
        "detail": "Juna sucht den Stern der Bahnhofsuhr.",
        "question": "Welche Schachtel\nwürdest du öffnen?",
        "clue": "Die Kopien wiegen gleich viel.\nDer echte Stern ist schwerer.",
        "colors": ["Blau", "Rot", "Grün"],
        "name": "Weihnachten\nmit einem Rätsel",
        "product": "Drei Geschichten · 24 Rätsel",
        "editions": ["Kinder", "Fantasy", "Erwachsene"],
        "cta": "Kostenlose Spielprobe",
        "subtitle": "Eine Person liest. Alle rätseln.",
    },
    "EN": {
        "story": "THE NIGHT TRAIN STAR",
        "hook": "Three boxes.\nOne real star.",
        "detail": "Juna is looking for the station clock’s star.",
        "question": "Which box would\nyou open?",
        "clue": "The copies weigh the same.\nThe real star is heavier.",
        "colors": ["Blue", "Red", "Green"],
        "name": "A Christmas\nMystery",
        "product": "Three stories · 24 puzzles",
        "editions": ["Kids", "Fantasy", "Grown-ups"],
        "cta": "Try the free preview",
        "subtitle": "One reads. Everyone solves.",
    },
}

def font(size, serif=False):
    return ImageFont.truetype(str(fonts / ("DejaVuSerif.ttf" if serif else "DejaVuSans.ttf")), size)

def title(draw, x, y, text, size, serif=False, color=palette["cream"], anchor="lt"):
    face = font(size, serif)
    for row, line in enumerate(text.splitlines()):
        location = (x, y + row * round(size * 1.16))
        box = draw.textbbox(location, line, font=face, anchor=anchor)
        assert 0 <= box[0] and box[2] <= 720, (line, box)
        draw.text(location, line, font=face, fill=color, anchor=anchor)

def frame(height):
    return Image.new("RGB", (720, height), palette["dark"])

def ornament(draw, y):
    draw.line((62, y, 298, y), fill=palette["gold"], width=1)
    draw.polygon([(318,y),(327,y-8),(336,y),(327,y+8)], fill=palette["gold"])
    draw.line((356, y, 658, y), fill=palette["gold"], width=1)

def opening(words):
    image = frame(1280)
    image.paste(ImageOps.fit(panels["kids"], (720, 678), centering=(.5, .47)), (0, 0))
    draw = ImageDraw.Draw(image)
    title(draw, 62, 720, words["story"], 22, color=palette["gold"])
    title(draw, 62, 780, words["hook"], 62, serif=True)
    title(draw, 62, 966, words["detail"], 23)
    ornament(draw, 1030)
    return image

def puzzle(words, height):
    image = frame(height)
    draw = ImageDraw.Draw(image)
    top = 120 if height == 1280 else 76
    title(draw, 62, top, words["story"], 22, color=palette["gold"])
    title(draw, 62, top + 60, words["question"], 55, serif=True)
    title(draw, 62, top + 208, words["clue"], 31)
    row_colors = ("#304563", "#733f43", "#345543")
    for i, count in enumerate((2, 4, 2)):
        y = top + 321 + i * 94
        draw.rounded_rectangle((62, y, 658, y+74), radius=16, fill=row_colors[i])
        title(draw, 90, y+17, words["colors"][i], 30)
        for j in range(count):
            x = 440 + j * 42
            draw.ellipse((x, y+26, x+20, y+46), fill=palette["cream"])
    ornament(draw, top + 622)
    title(draw, 62, top + 655, words["cta"], 31, color=palette["gold"])
    return image

def closing(words, height):
    image = frame(height)
    draw = ImageDraw.Draw(image)
    top = 115 if height == 1280 else 60
    title(draw, 360, top, words["name"], 54, serif=True, anchor="mt")
    picture_top = top + 170
    picture_height = 450 if height == 1280 else 420
    for i, panel in enumerate(panels.values()):
        x = 62 + i * 202
        image.paste(ImageOps.fit(panel, (192, picture_height)), (x, picture_top))
        title(draw, x + 96, picture_top + picture_height + 12,
              words["editions"][i], 23, anchor="mt")
    y = picture_top + picture_height
    title(draw, 360, y + 67, words["product"], 31, anchor="mt")
    title(draw, 360, y + 113, words["subtitle"], 25, anchor="mt")
    title(draw, 360, y + 167, words["cta"], 31, color=palette["gold"], anchor="mt")
    return image

for lang, words in copy.items():
    puzzle(words, 1080).save(output / f"Pin-Raetsel-{lang}.jpg", quality=94, optimize=True)
    closing(words, 1080).save(output / f"Pin-Sammlung-{lang}.jpg", quality=94, optimize=True)
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        filenames = []
        for i, image in enumerate((opening(words), puzzle(words, 1280), closing(words, 1280))):
            path = temp / f"scene-{i}.png"
            image.save(path)
            filenames.append(path.name)
        schedule = "".join(f"file '{name}'\nduration {seconds}\n"
                           for name, seconds in zip(filenames, (4, 8, 5)))
        (temp / "edit.txt").write_text(schedule + f"file '{filenames[-1]}'\n", encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat",
                        "-safe", "1", "-i", str(temp / "edit.txt"), "-vf", "fps=30,tpad=stop_mode=clone:stop_duration=2", "-t", "17",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        str(output / f"Short-{lang}.mp4")], check=True)

download = Path("/workspace/shared/downloads")
download.mkdir(parents=True, exist_ok=True)
with ZipFile(download / "Weihnachts-Werbepaket.zip", "w", ZIP_DEFLATED) as bundle:
    for path in sorted(output.iterdir()):
        bundle.write(path, path.name)
    bundle.write(root / "art/collection.jpg", "Shop-Cover.jpg")
    bundle.write(root.parent / "ops/Weihnachtskampagne.md", "Texte-und-Links.md")
with ZipFile(download / "Weihnachts-Werbepaket.zip") as bundle:
    assert bundle.testzip() is None
