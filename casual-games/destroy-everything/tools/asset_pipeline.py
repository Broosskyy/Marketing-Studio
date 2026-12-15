#!/usr/bin/env python3
"""Destroy Everything asset pipeline: sprite sheet -> checked, named, registered game assets.

  python3 tools/asset_pipeline.py wave 1            # process every art/incoming/wave01_sheetNN.png present
  python3 tools/asset_pipeline.py wave 1 --sheet 3  # only sheet 3
  python3 tools/asset_pipeline.py check             # verify art/asset_manifest.gd against files on disk

Steps per sheet: load -> background removal (alpha, or chroma key from the corner color) ->
slice by grid -> per cell checks (empty, cut at the cell edge, leftover background) -> trim ->
scale into a square of the target size with an even margin -> WebP with alpha into the target
folder -> manifest entry (in-game key, path, anchor, collision) -> contact-sheet report.
Nothing in the game is overwritten: old files stay and are only bypassed by the manifest, so
removing a manifest entry restores the old art.  Requires Pillow and numpy.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = "art/asset_manifest.gd"
INCOMING = "art/incoming"
MARGIN = 0.06          # empty border around the object in the final square
ALPHA_ON = 24          # alpha above this counts as object
SOLID = 160            # alpha above this separates objects from each other
KEY_TOLERANCE = 70     # RGB distance to the background colour that gets keyed out
EDGE_PX = 2            # object closer than this to a cell edge -> probably cut off / overlapping


def load_spec(root: Path, wave: int, variant: str = "") -> dict:
    suffix = f"_{variant}" if variant else ""
    return json.loads((root / f"docs/assets/welle_{wave:02d}{suffix}.json").read_text())


def _dist(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5


def remove_background(img: Image.Image):
    """Return (RGBA image, mode). Uses existing alpha; otherwise keys out the uniform corner colour."""
    img = img.convert("RGBA")
    w, h = img.size
    alpha = img.getchannel("A")
    lo, _ = alpha.getextrema()
    if lo < 200:
        return img, "alpha"
    px = img.load()
    corners = [px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3]]
    key = corners[0]
    if any(_dist(c, key) > 40 for c in corners):
        raise ValueError("Kein transparenter Hintergrund und keine einheitliche Hintergrundfarbe in den Ecken")
    arr = np.asarray(img).astype(np.float32)
    d = np.sqrt(((arr[..., :3] - np.array(key[:3], np.float32)) ** 2).sum(-1))
    hard, soft = KEY_TOLERANCE * 0.6, KEY_TOLERANCE
    alpha = np.clip((d - hard) / (soft - hard), 0, 1) * arr[..., 3]
    arr[..., 3] = alpha
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    return img, "key %02x%02x%02x" % key[:3]


def label_components(mask: np.ndarray):
    """4-connected labels of a boolean mask (small images only; no scipy needed)."""
    h, w = mask.shape
    labels = np.zeros((h, w), np.int32)
    current = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if labels[y0, x0]:
            continue
        current += 1
        stack = [(y0, x0)]
        labels[y0, x0] = current
        while stack:
            y, x = stack.pop()
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not labels[ny, nx]:
                    labels[ny, nx] = current
                    stack.append((ny, nx))
    return labels, current


def split_by_objects(img: Image.Image, cols: int, rows: int, scale: int = 4):
    """Cut a sheet into cols*rows images by object, not by fixed lines: every connected
    blob goes to the grid cell holding its centre of mass, so objects that cross the
    nominal grid lines stay whole and neighbours' parts are masked out."""
    alpha = np.asarray(img.getchannel("A"))
    hp, wp = -(-alpha.shape[0] // scale) * scale, -(-alpha.shape[1] // scale) * scale
    padded = np.zeros((hp, wp), alpha.dtype)
    padded[:alpha.shape[0], :alpha.shape[1]] = alpha
    # block "any" pooling: a block counts if any pixel in it is opaque, so no edge pixel is lost
    blocks = padded.reshape(hp // scale, scale, wp // scale, scale).max(axis=(1, 3))
    # objects are found on solid pixels only, so soft glows/halos cannot bridge two objects
    labels, count = label_components(blocks > SOLID)
    cw, ch = img.width / cols, img.height / rows
    owner = np.full(count + 1, -1, np.int32)
    for lab in range(1, count + 1):
        ys, xs = np.nonzero(labels == lab)
        cx, cy = (xs.mean() + 0.5) * scale, (ys.mean() + 0.5) * scale  # block centres
        owner[lab] = min(rows - 1, int(cy // ch)) * cols + min(cols - 1, int(cx // cw))
    cell_of_pixel = owner[labels]  # -1 for background
    # then soft edge blocks join the neighbouring object (a few growth steps)
    faint = (blocks > ALPHA_ON) & (cell_of_pixel < 0)
    for _ in range(6):
        if not faint.any():
            break
        grown = cell_of_pixel.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            shifted = np.roll(cell_of_pixel, (dy, dx), axis=(0, 1))
            take = faint & (grown < 0) & (shifted >= 0)
            grown[take] = shifted[take]
        cell_of_pixel = grown
        faint = faint & (cell_of_pixel < 0)
    full = np.kron(cell_of_pixel, np.ones((scale, scale), np.int32))[:img.height, :img.width]
    rgba = np.asarray(img).copy()
    cells = []
    for index in range(cols * rows):
        part = rgba.copy()
        part[..., 3] = np.where(full == index, part[..., 3], 0)
        cells.append(Image.fromarray(part, "RGBA"))
    return cells


def parse_anchor(text: str):
    nums = re.findall(r"[0-9.]+", text)
    return [float(nums[0]), float(nums[1])] if len(nums) >= 2 else [0.5, 0.5]


def process_cell(cell: Image.Image, size: int, edge_check: bool = True):
    """Trim and fit one cell. Returns (image or None, problems list, info)."""
    problems = []
    mask = cell.getchannel("A").point(lambda v: 255 if v > ALPHA_ON else 0)
    box = mask.getbbox()
    w, h = cell.size
    if box is None:
        return None, ["FEHLER leer: kein Objekt in der Zelle"], {}
    coverage = mask.histogram()[255] / (w * h if edge_check else max(1, (box[2]-box[0]) * (box[3]-box[1])))
    if coverage < 0.01:
        problems.append("FEHLER fast leer (%.1f %% Fläche)" % (coverage * 100))
    if edge_check and (box[0] < EDGE_PX or box[1] < EDGE_PX or box[2] > w - EDGE_PX or box[3] > h - EDGE_PX):
        problems.append("WARNUNG berührt Zellrand: evtl. angeschnitten oder überlappt Nachbarzelle")
    if coverage > 0.85 and edge_check:
        problems.append("WARNUNG füllt fast die ganze Zelle: Hintergrund evtl. nicht entfernt")
    obj = cell.crop(box)
    inner = int(size * (1 - 2 * MARGIN))
    scale = min(inner / obj.width, inner / obj.height)
    if scale > 1.0:
        problems.append("HINWEIS hochskaliert ×%.2f (Quelle kleiner als Ziel)" % scale)
    obj = obj.resize((max(1, round(obj.width * scale)), max(1, round(obj.height * scale))), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.alpha_composite(obj, ((size - obj.width) // 2, (size - obj.height) // 2))
    return out, problems, {"coverage": round(coverage, 3), "bbox": list(box)}


def read_manifest(root: Path) -> dict:
    path = root / MANIFEST
    if not path.exists():
        return {}
    m = re.search(r"# JSON\n# (.*)\n", path.read_text())
    return json.loads(m.group(1)) if m else {}


def write_manifest(root: Path, entries: dict):
    lines = ["extends RefCounted",
             "# Generated by tools/asset_pipeline.py; do not edit by hand.",
             "# Maps in-game texture keys (ui/world_eater_skin.gd art()) to processed assets.",
             "# Remove an entry to fall back to the previous art.",
             "# JSON",
             "# " + json.dumps(entries, sort_keys=True, ensure_ascii=False),
             "const ENTRIES := {"]
    for key in sorted(entries):
        e = entries[key]
        lines.append('\t"%s": {"path": "%s", "anchor": Vector2(%s, %s), "wave": %d, "name": "%s"},'
                     % (key, e["path"], e["anchor"][0], e["anchor"][1], e["wave"], e["name"]))
    lines.append("}")
    (root / MANIFEST).write_text("\n".join(lines) + "\n")


def run_wave(root: Path, wave: int, only_sheet=None, variant: str = "") -> int:
    spec = load_spec(root, wave, variant)
    entries = read_manifest(root)
    incoming = root / INCOMING
    report = {"wave": wave, "sheets": []}
    errors = 0
    previews = []
    for sheet in spec["sheets"]:
        if only_sheet and sheet["no"] != only_sheet:
            continue
        src = incoming / sheet["file"]
        if not src.exists():
            report["sheets"].append({"sheet": sheet["no"], "status": "fehlt", "file": str(src.relative_to(root))})
            continue
        img, mode = remove_background(Image.open(src))
        cols, rows = sheet["grid"]
        if abs(img.width / img.height - 1.5) > 0.05:
            print(f"  HINWEIS Blatt {sheet['no']}: Seitenverhältnis {img.width}x{img.height} statt 3:2")
        cells = split_by_objects(img, cols, rows)
        done = []
        for asset in sheet["assets"]:
            out, problems, info = process_cell(cells[asset["slot"] - 1], int(asset["res"]), edge_check=False)
            status = "ok"
            if any(p.startswith("FEHLER") for p in problems):
                status = "fehler"
                errors += 1
            if out is not None and status == "ok":
                dest = root / asset["folder"] / (asset["name"] + ".webp")
                dest.parent.mkdir(parents=True, exist_ok=True)
                out.save(dest, "WEBP", quality=92, method=4)
                entries[asset["game_key"]] = {"path": "res://" + str(dest.relative_to(root)), "name": asset["name"],
                                              "anchor": parse_anchor(asset["anchor"]), "wave": wave,
                                              "collision": asset["collision"]}
                previews.append((asset["name"], out))
            done.append({"slot": asset["slot"], "name": asset["name"], "key": asset["game_key"],
                         "status": status, "problems": problems, **info})
            flag = "✓" if status == "ok" and not problems else ("✗" if status != "ok" else "!")
            print(f"  {flag} Blatt {sheet['no']:02d} #{asset['slot']} {asset['name']:<24} {'; '.join(problems)}")
        report["sheets"].append({"sheet": sheet["no"], "status": "verarbeitet", "background": mode, "assets": done})
    write_manifest(root, entries)
    incoming.mkdir(parents=True, exist_ok=True)
    (incoming / f"report_wave{wave:02d}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    if previews:
        contact_sheet(previews).save(incoming / f"report_wave{wave:02d}.png")
    missing = [s["sheet"] for s in report["sheets"] if s["status"] == "fehlt"]
    print(f"Welle {wave}: {len(previews)} Assets übernommen, {errors} Fehler, fehlende Blätter: {missing or 'keine'}")
    return 1 if errors else 0


def contact_sheet(items, cell=160, cols=8):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell, rows * (cell + 18)), (26, 36, 57, 255))
    d = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(items):
        x, y = (i % cols) * cell, (i // cols) * (cell + 18)
        d.rectangle([x + 2, y + 2, x + cell - 3, y + cell - 3], fill=(47, 63, 96, 255))
        t = im.copy()
        t.thumbnail((cell - 12, cell - 12))
        sheet.alpha_composite(t, (x + (cell - t.width) // 2, y + (cell - t.height) // 2))
        d.text((x + 4, y + cell), name[:26], fill=(230, 236, 245, 255))
    return sheet


def check(root: Path) -> int:
    entries = read_manifest(root)
    bad = 0
    for key, e in sorted(entries.items()):
        path = root / e["path"].replace("res://", "")
        if not path.exists():
            print(f"✗ {key}: Datei fehlt {path}")
            bad += 1
            continue
        im = Image.open(path)
        if im.mode != "RGBA" or im.width != im.height:
            print(f"✗ {key}: erwartet quadratisch mit Alpha, ist {im.size} {im.mode}")
            bad += 1
    print(f"Manifest: {len(entries)} Einträge, {bad} Probleme")
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("wave")
    w.add_argument("number", type=int)
    w.add_argument("--sheet", type=int)
    w.add_argument("--spec", default="", help="variant, e.g. geliefert -> welle_01_geliefert.json")
    sub.add_parser("check")
    a = ap.parse_args(argv)
    if a.cmd == "wave":
        return run_wave(a.root, a.number, a.sheet, a.spec)
    return check(a.root)


if __name__ == "__main__":
    sys.exit(main())
