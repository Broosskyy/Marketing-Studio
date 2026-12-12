"""Build the German preview from the first two chapters of the manuscript."""
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import fitz

root = Path(__file__).resolve().parent
cover = root / "nachtzug-cover.jpg"
manuscript = (root / "nachtzug.md").read_text(encoding="utf-8")
start_of_third = re.search(r"^# 3\. ", manuscript, re.MULTILINE)
assert start_of_third, "Chapter 3 missing"
sample = manuscript[:start_of_third.start()].replace(
    "subtitle: Eine Weihnachtsgeschichte in sechs Kapiteln",
    "subtitle: Leseprobe mit den ersten zwei Kapiteln",
    1,
).rstrip()
sample += "\n\n***\n\n*Ende der Leseprobe. Die Geschichte geht im dritten Kapitel weiter.*\n"
epub = root / "Nachtzug-Leseprobe.epub"
pdf = root / "Nachtzug-Leseprobe.pdf"
with TemporaryDirectory() as temp:
    source = Path(temp) / "probe.md"
    source.write_text(sample, encoding="utf-8")
    subprocess.run(
        ["pandoc", str(source), "--toc", f"--epub-cover-image={cover}", "-o", str(epub)],
        check=True,
    )
    body_path = Path(temp) / "reading.pdf"
    subprocess.run(
        ["pandoc", str(source), "--toc", "--pdf-engine=xelatex", "-V",
         "geometry:paperwidth=115mm,paperheight=185mm,margin=14mm",
         "-V", "mainfont=DejaVu Serif", "-o", str(body_path)],
        check=True,
    )
    with fitz.open(body_path) as body, fitz.open() as document:
        page = document.new_page(width=body[0].rect.width, height=body[0].rect.height)
        page.insert_image(page.rect, filename=str(cover), keep_proportion=True)
        document.insert_pdf(body, links=True)
        document.set_metadata({"title": "Der Stern im Nachtzug – Leseprobe"})
        document.save(pdf)
