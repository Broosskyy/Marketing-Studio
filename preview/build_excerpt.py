"""Generate the mobile reading page from the packaged two-chapter EPUB."""
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

preview = Path(__file__).resolve().parent
with ZipFile(preview.parent / "books/Nachtzug-Leseprobe.epub") as sample:
    chapters = []
    for name in ("ch001.xhtml", "ch002.xhtml"):
        chapter = ET.fromstring(sample.read("EPUB/text/" + name))
        heading = chapter.find(".//{*}h1")
        paragraphs = chapter.findall(".//{*}p")
        chapters.append(
            f'<section><h2>{escape("".join(heading.itertext()))}</h2>'
            + "".join(f'<p>{escape("".join(p.itertext()))}</p>' for p in paragraphs)
            + "</section>"
        )

page = """<!doctype html>
<html lang="de">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Der Stern im Nachtzug · Leseprobe</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#fff7e8;color:#292135;font:1.13rem/1.65 Georgia,serif}
main{width:min(100% - 32px, 42rem);margin:24px auto 60px}
header{background:#19243a;color:#fff4df;border-radius:20px;padding:20px;display:flex;flex-wrap:wrap;gap:16px;align-items:center}
img{width:78px;border-radius:4px}header div{flex:1;min-width:min(100%,160px)}
h1{font-size:clamp(28px,6vw,42px);line-height:1.14;margin:0}
header p{margin:6px 0 0}
nav{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}
a{color:#402237}nav a{padding:9px 13px;border:1px solid #977b89;border-radius:16px}
a:focus-visible{outline:2px solid #963939;outline-offset:3px}
section{margin-top:32px}h2{line-height:1.2}
</style>
<main>
<header>
<img src="../books/nachtzug-cover.jpg" alt="">
<div><h1>Der Stern im Nachtzug</h1><p>Die ersten zwei Kapitel</p></div>
</header>
<nav aria-label="Leseprobe und Übersicht">
<a href="index.html">Zur Übersicht</a>
<a href="../books/Nachtzug-Leseprobe.pdf" download>PDF laden</a>
<a href="../books/Nachtzug-Leseprobe.epub" download>EPUB laden</a>
</nav>
{chapters}
</main>
</html>
"""
(preview / "nachtzug.html").write_text(
    page.replace("{chapters}", "\n".join(chapters)), encoding="utf-8"
)
