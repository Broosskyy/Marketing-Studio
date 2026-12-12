"""Verify spine, internal navigation and the boundary of the public excerpt."""
from pathlib import Path
import posixpath
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import fitz

root = Path(__file__).resolve().parent

for title, count in (("Der-Stern-im-Nachtzug", 6), ("Nachtzug-Leseprobe", 2)):
    with ZipFile(root / (title + ".epub")) as archive:
        assert archive.testzip() is None
        assert archive.namelist()[0] == "mimetype"
        assert archive.getinfo("mimetype").compress_type == 0
        assert archive.read("mimetype") == b"application/epub+zip"
        opf_path = ET.fromstring(archive.read("META-INF/container.xml")).find(".//{*}rootfile").get("full-path")
        base = posixpath.dirname(opf_path)
        package = ET.fromstring(archive.read(opf_path))
        files = {
            item.get("id"): posixpath.join(base, item.get("href"))
            for item in package.findall(".//{*}manifest/{*}item")
        }
        assert set(files.values()) <= set(archive.namelist())
        spine = [files[item.get("idref")] for item in package.findall(".//{*}spine/{*}itemref")]
        chapters = [path for path in spine if Path(path).stem.startswith("ch")]
        assert len(chapters) == count
        chapter_text = " ".join(
            node.text or ""
            for path in chapters
            for node in ET.fromstring(archive.read(path)).iter()
        )
        assert ("Ende der Leseprobe." in chapter_text) == (count == 2)
        assert ("Ohne Schild" in chapter_text) == (count == 6)
        nav = next(item for item in package.findall(".//{*}manifest/{*}item")
                   if item.get("properties") == "nav")
        nav_path = files[nav.get("id")]
        links = ET.fromstring(archive.read(nav_path)).findall(".//{*}a")
        for link in links:
            relative, _, anchor = link.get("href").partition("#")
            target = nav_path if not relative else posixpath.normpath(posixpath.join(posixpath.dirname(nav_path), relative))
            assert target in spine
            if anchor:
                assert any(node.get("id") == anchor for node in ET.fromstring(archive.read(target)).iter())
    with fitz.open(root / (title + ".pdf")) as pdf:
        assert pdf[0].get_images()
        text = " ".join(page.get_text() for page in pdf)
        assert "Die fehlende Zacke" in text and "Drei Schachteln" in text
        assert ("Ohne Schild" in text) == (count == 6)
    print(f"{title}: {count} Kapitel, EPUB-Navigation und PDF geprüft")
