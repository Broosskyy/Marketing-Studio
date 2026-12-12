"""Build the offline game, book editions and spoiler-separated table sheets."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile
from xml.etree import ElementTree as ET

import fitz

root = Path(__file__).resolve().parent
output = root / "edition"
output.mkdir(exist_ok=True)
stories = [json.loads((root / (name + ".json")).read_text(encoding="utf-8"))
           for name in ("kids", "fantasy", "adults")]
languages = {
    "de": ("Weihnachten mit einem Rätsel", "Spieltisch", "Auflösung", "Hinweise für die Spielleitung"),
    "en": ("A Christmas Mystery", "Table sheets", "Ending", "Host notes"),
}
for lang, (title, sheets, ending, host_notes) in languages.items():
    header = f"---\ntitle: {title}\nlang: {lang}\n---\n\n"
    book = [header]
    table = [f"# {sheets}\n"]
    host = [f"# {host_notes}\n"]
    for name, pair in zip(("kids", "fantasy", "adults"), stories):
        story = pair[lang]
        book += [f"# {story['title']}\n", f"![ ](art/{name}.jpg){{width=45%}}\n"]
        table += [f"## {story['title']}\n"]
        host += [f"## {story['title']}\n"]
        for number, scene in enumerate(story["scenes"], 1):
            book += [f"## {scene['heading']}\n", scene["story"], scene["reveal"]]
            table += [f"{number}. **{scene['question']}**\n    "
                      + " / ".join(scene["options"]) + "\n"]
            host += [f"{number}. **{scene['options'][scene['answer']]}**\n    "
                     + scene["hint"] + "\n"]
        book += [f"## {ending}\n", story["ending"]]
    with TemporaryDirectory() as temp:
        source = Path(temp) / "book.md"
        source.write_text("\n\n".join(book), encoding="utf-8")
        subprocess.run(["pandoc", str(source), "--toc", f"--resource-path={root}",
                        f"--epub-cover-image={root / 'art/collection.jpg'}",
                        "-o", str(output / f"Christmas-{lang.upper()}.epub")], check=True)
        for group, basename in ((table, "Spieltisch"), (host, "Spielleitung")):
            source.write_text(header + "\n\n".join(group), encoding="utf-8")
            subprocess.run(["pandoc", str(source), "--pdf-engine=xelatex", "-V",
                            "mainfont=DejaVu Serif", "-V", "geometry:margin=19mm",
                            "-o", str(output / f"{basename}-{lang.upper()}.pdf")], check=True)

for lang in languages:
    with ZipFile(output / f"Christmas-{lang.upper()}.epub") as archive:
        assert archive.testzip() is None
        paragraphs = []
        chapters = []
        for member in archive.namelist():
            if member.startswith("EPUB/text/ch") and member.endswith(".xhtml"):
                document = ET.fromstring(archive.read(member))
                paragraphs.extend(" ".join(part.itertext()) for part in document.findall(".//{*}p"))
                chapters.extend(" ".join(part.itertext()) for part in document.findall(".//{*}h2"))
        assert len(chapters) == sum(len(pair[lang]["scenes"]) + 1 for pair in stories)
        assert paragraphs
    for basename in ("Spieltisch", "Spielleitung"):
        with fitz.open(output / f"{basename}-{lang.upper()}.pdf") as document:
            text = " ".join(page.get_text() for page in document)
            assert all(pair[lang]["title"] in text for pair in stories)
            if basename == "Spieltisch":
                assert all(pair[lang]["scenes"][-1]["hint"][:12] not in text for pair in stories)

download = Path("/workspace/shared/downloads")
download.mkdir(parents=True, exist_ok=True)
package = download / "Weihnachtsfaelle.zip"
with ZipFile(package, "w", ZIP_DEFLATED) as archive:
    archive.write(root / "index.html", "Weihnachten mit einem Raetsel.html")
    archive.write(root / "START.txt", "Start.txt")
    for path in sorted(output.iterdir()):
        archive.write(path, path.name)
    archive.write(root / "art/collection.jpg", "Cover.jpg")
with ZipFile(package) as archive:
    assert archive.testzip() is None
(download / "Weihnachts-Spielprobe.html").write_bytes((root / "spielprobe.html").read_bytes())

# The studio preview only carries samples, never the paid Christmas edition.
preview_files = (
    "preview/index.html", "preview/nachtzug.html",
    "media/de.png", "media/en.png", "shop/index.html", "shop/de.pdf", "shop/en.pdf",
    "stories/Stern.html", "stories/Mond.html", "game.html", "books/nachtzug-cover.jpg",
    "books/Nachtzug-Leseprobe.epub", "books/Nachtzug-Leseprobe.pdf",
    "stories/glasdach.html", "stories/archive.html", "stories/cases.html", "stories/more-cases.html",
    "christmas/spielprobe.html",
)
with ZipFile(download / "Mobile-Vorschau.zip", "w", ZIP_DEFLATED) as archive:
    for name in preview_files:
        archive.write(root.parent / name, name)
with ZipFile(download / "Mobile-Vorschau.zip") as archive:
    assert archive.testzip() is None
