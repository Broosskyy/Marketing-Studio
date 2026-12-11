"""Erzeugt das Originalcover für die EPUB-Ausgabe."""
from math import cos, sin, pi
from pathlib import Path
from random import Random
from PIL import Image, ImageDraw, ImageFont

width, height = 1200, 1800
cover = Image.new("RGB", (width, height))
draw = ImageDraw.Draw(cover)
for y in range(height):
    t = y / height
    draw.line((0, y, width, y), fill=(int(15+19*t), int(25+17*t), int(45+19*t)))
rng = Random(31)
for _ in range(330):
    x, y = rng.randrange(width), rng.randrange(height)
    radius = rng.choice((1, 2, 2, 3))
    draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=rng.choice(("#405575", "#637898", "#a9b5c4")))
draw.rectangle((43, 43, 1157, 1757), outline="#af8962", width=2)
draw.ellipse((242, 706, 958, 1422), outline="#8b755e", width=3)
draw.ellipse((260, 724, 940, 1404), outline="#514a51", width=2)
cx, cy = 600, 1064
for mark in range(60):
    angle = mark*pi/30
    inner = 315 if mark % 5 == 0 else 330
    draw.line((cx+inner*sin(angle), cy+inner*cos(angle), cx+341*sin(angle), cy+341*cos(angle)), fill="#b68e64", width=3)
points = [(cx+sin(i*pi/5)*(270 if i%2==0 else 105), cy-cos(i*pi/5)*(270 if i%2==0 else 105)) for i in range(10)]
for i in range(10):
    draw.polygon([(cx, cy), points[i], points[(i+1)%10]], fill=("#f8ce81" if i%2==0 else "#bd8049"))
draw.line(points+[points[0]], fill="#ffe7ad", width=4)
font_dir = Path("/usr/share/fonts/truetype/dejavu")
def label(text, y, font, size, color):
    draw.text((600, y), text, font=ImageFont.truetype(str(font_dir/font), size), fill=color, anchor="mt")
label("E I N E   W E I H N A C H T S G E S C H I C H T E", 172, "DejaVuSans.ttf", 28, "#e4b98e")
label("Der Stern", 273, "DejaVuSerif.ttf", 132, "#fff4df")
label("im Nachtzug", 431, "DejaVuSerif-Italic.ttf", 122, "#fff4df")
label("Kurzgeschichte", 1540, "DejaVuSerif-Italic.ttf", 45, "#e4b98e")
cover.save(Path(__file__).with_name("nachtzug-cover.jpg"), quality=92, optimize=True)
