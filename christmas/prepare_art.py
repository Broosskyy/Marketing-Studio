"""Turn the original triptych into three inline illustrations and a book cover."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

art = Path(__file__).resolve().parent / "art"
art.mkdir(exist_ok=True)
original = Image.open(sys.argv[1]).convert("RGB")
panels = []
for i, name in enumerate(("kids", "fantasy", "adults")):
    left = i * original.width // 3
    right = (i + 1) * original.width // 3
    panel = original.crop((left, 0, right, original.height))
    panel.thumbnail((480, 850), Image.Resampling.LANCZOS)
    panel.save(art / (name + ".jpg"), quality=86, optimize=True)
    panels.append(panel)

canvas = Image.new("RGB", (1080, 1620), "#152c2b")
draw = ImageDraw.Draw(canvas)
font_dir = Path("/usr/share/fonts/truetype/dejavu")
def centered(text, y, filename, size, color):
    font = ImageFont.truetype(str(font_dir / filename), size)
    draw.text((540, y), text, anchor="mt", fill=color, font=font)

draw.rectangle((38, 38, 1042, 1582), outline="#d2af77", width=2)
centered("Weihnachten", 125, "DejaVuSerif.ttf", 99, "#fff5dc")
centered("mit einem Rätsel", 253, "DejaVuSerif-Italic.ttf", 84, "#fff5dc")
centered("A CHRISTMAS MYSTERY", 385, "DejaVuSans.ttf", 29, "#d2af77")
for i, panel in enumerate(panels):
    crop = ImageOps.fit(panel, (290, 765), method=Image.Resampling.LANCZOS)
    canvas.paste(crop, (84 + i * 311, 485))
centered("Drei Geschichten zum Lesen und Miträtseln", 1338, "DejaVuSerif.ttf", 34, "#fff5dc")
centered("Three stories to read or solve together", 1401, "DejaVuSerif-Italic.ttf", 31, "#d2af77")
canvas.save(art / "collection.jpg", quality=91, optimize=True)
