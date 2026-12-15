"""Automated asset-pipeline tests: python3 -m unittest tools/test_asset_pipeline.py"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import asset_pipeline as ap  # noqa: E402

REAL = Path(__file__).resolve().parent.parent


def fake_sheet(cols, rows, bg, skip=(), touch=()):
    img = Image.new("RGBA", (1536, 1024), bg)
    d = ImageDraw.Draw(img)
    cw, ch = 1536 // cols, 1024 // rows
    for i in range(cols * rows):
        if i + 1 in skip:
            continue
        r, c = divmod(i, cols)
        x0, y0 = c * cw, r * ch
        pad = 0 if i + 1 in touch else 40
        d.ellipse([x0 + pad, y0 + pad + 20, x0 + cw - pad, y0 + ch - pad], fill=(60 + i * 20, 200, 90, 255),
                  outline=(13, 20, 36, 255), width=8)
    return img


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "docs/assets").mkdir(parents=True)
        shutil.copy(REAL / "docs/assets/welle_01.json", self.root / "docs/assets/welle_01.json")
        (self.root / "art/incoming").mkdir(parents=True)
        self.spec = ap.load_spec(self.root, 1)

    def tearDown(self):
        shutil.rmtree(self.root)

    def test_spec_complete(self):
        self.assertEqual(len(self.spec["sheets"]), 10)
        names = set()
        for s in self.spec["sheets"]:
            c, r = s["grid"]
            self.assertIn((c, r), [(3, 2), (4, 2), (4, 3)])
            self.assertEqual(len(s["assets"]), c * r)
            self.assertEqual([a["slot"] for a in s["assets"]], list(range(1, c * r + 1)))
            self.assertNotIn("text", s["prompt"].lower().replace("no text", ""))
            for a in s["assets"]:
                for f in ("name", "motif", "facing", "res", "folder", "purpose", "mode", "replaces", "anchor",
                          "collision", "game_key"):
                    self.assertTrue(str(a[f]), f"{a['name']} {f}")
                self.assertNotIn(a["name"], names, "duplicate asset name")
                names.add(a["name"])
                self.assertLessEqual(a["res"], 512)

    def test_transparent_sheet(self):
        fake_sheet(4, 2, (0, 0, 0, 0)).save(self.root / "art/incoming/wave01_sheet01.png")
        self.assertEqual(ap.run_wave(self.root, 1, 1), 0)
        out = Image.open(self.root / "art/wave01/player/player_mk1.webp")
        self.assertEqual(out.size, (512, 512))
        self.assertEqual(out.mode, "RGBA")
        self.assertEqual(out.getpixel((2, 2))[3], 0, "corner must stay transparent")
        self.assertGreater(out.getpixel((256, 256))[3], 200, "object in the middle")
        entries = ap.read_manifest(self.root)
        self.assertEqual(entries["player_mk1"]["path"], "res://art/wave01/player/player_mk1.webp")
        self.assertEqual(entries["player_mk1"]["anchor"], [0.5, 0.85])
        self.assertIn('"player_mk1": {"path"', (self.root / ap.MANIFEST).read_text())
        self.assertEqual(ap.check(self.root), 0)

    def test_magenta_key(self):
        fake_sheet(3, 2, (255, 0, 255, 255)).save(self.root / "art/incoming/wave01_sheet03.png")
        self.assertEqual(ap.run_wave(self.root, 1, 3), 0)
        out = Image.open(self.root / "art/wave01/bosses/boss_colossus.webp")
        self.assertEqual(out.getpixel((3, 3))[3], 0)
        self.assertIn("colossus", ap.read_manifest(self.root), "maps to the in-game key")

    def test_empty_cell_is_error_and_not_registered(self):
        fake_sheet(4, 2, (0, 0, 0, 0), skip=(2,)).save(self.root / "art/incoming/wave01_sheet02.png")
        self.assertEqual(ap.run_wave(self.root, 1, 2), 1)
        self.assertNotIn("shooter", ap.read_manifest(self.root))
        self.assertIn("scout", ap.read_manifest(self.root))
        report = json.loads((self.root / "art/incoming/report_wave01.json").read_text())
        slot2 = report["sheets"][0]["assets"][1]
        self.assertEqual(slot2["status"], "fehler")

    def test_edge_touch_warns_for_fixed_cells(self):
        cell = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        ImageDraw.Draw(cell).ellipse([0, 30, 150, 170], fill=(200, 80, 40, 255))
        _, problems, _ = ap.process_cell(cell, 128)
        self.assertTrue(any("Zellrand" in p for p in problems))

    def test_objects_crossing_grid_lines_stay_whole(self):
        img = Image.new("RGBA", (1536, 1024), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # object 1 spills 60 px into cell 2; object 2 sits in cell 2
        d.rectangle([100, 100, 444, 400], fill=(255, 0, 0, 255))
        d.rectangle([600, 150, 700, 350], fill=(0, 0, 255, 255))
        cells = ap.split_by_objects(img, 4, 2)
        b1 = cells[0].getchannel("A").getbbox()
        b2 = cells[1].getchannel("A").getbbox()
        self.assertEqual(b1, (100, 100, 445, 401), "spilled object kept whole")
        self.assertEqual(b2, (600, 150, 701, 351), "neighbour gets only its own object")
        self.assertIsNone(cells[2].getchannel("A").getbbox())

    def test_missing_sheets_listed_and_manifest_kept(self):
        ap.write_manifest(self.root, {"old": {"path": "res://x.webp", "name": "old", "anchor": [0.5, 0.5], "wave": 0}})
        ap.run_wave(self.root, 1)
        self.assertIn("old", ap.read_manifest(self.root), "existing entries are never dropped")

    def test_non_uniform_background_rejected(self):
        img = fake_sheet(4, 2, (255, 0, 255, 255))
        ImageDraw.Draw(img).rectangle([1500, 990, 1536, 1024], fill=(0, 255, 0, 255))
        with self.assertRaises(ValueError):
            ap.remove_background(img)


class DeliveredSpecTest(unittest.TestCase):
    def test_delivered_wave1_mapping(self):
        spec = ap.load_spec(REAL, 1, "geliefert")
        keys = [a["game_key"] for sh in spec["sheets"] for a in sh["assets"]]
        self.assertEqual(len(keys), len(set(keys)), "every in-game key mapped once")
        self.assertEqual(sum(len(sh["assets"]) for sh in spec["sheets"]), 86)
        for sh in spec["sheets"]:
            self.assertEqual(len(sh["assets"]), sh["grid"][0] * sh["grid"][1])


if __name__ == "__main__":
    unittest.main()
