"""Reads the reports and tables that the test robot writes. A report only counts for a build when it is younger than that build."""
import csv
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path


def iso(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def day(seconds):
    return datetime.fromtimestamp(seconds).strftime('%d.%m.%Y')


def clock(seconds):
    return datetime.fromtimestamp(seconds).strftime('%d.%m.%Y, %H:%M Uhr')


def rows(path):
    """Table with ; between the cells. Lines with # in front are remarks."""
    text = Path(path).read_text(encoding='utf-8-sig')
    lines = [x for x in text.splitlines() if x.strip() and not x.startswith('#')]
    return list(csv.DictReader(lines, delimiter=';'))


def value(row, name):
    try:
        return float(row[name].replace(',', '.'))
    except (KeyError, ValueError, AttributeError):
        return None


def built(unity):
    """Time of the newest part of the Windows build below a Unity folder, None without a build."""
    b = Path(unity)/'Builds'/'Windows'
    data = b/'NexusAscension_Data'
    files = [b/'NexusAscension.exe', *(data/'Managed').glob('Nexus*.dll'), *data.glob('*.assets')]
    times = [f.stat().st_mtime for f in files if f.exists()]
    return max(times) if times else None


class Report:
    def __init__(self, path):
        self.path = Path(path)
        self.part = self.path.parent.name
        self.time = self.path.stat().st_mtime
        t = self.path.read_text(encoding='utf-8-sig', errors='replace')
        m = re.search(r'passed (\d+), failed (\d+), errors (\d+)', t)
        self.done = bool(m)
        self.passed, self.failed, self.errors = map(int, m.groups()) if m else (0, 0, 0)
        num = lambda x: float(x.replace(',', '.'))
        m = re.search(r'median ([\d,.]+) ms, p95 ([\d,.]+) ms, p99 ([\d,.]+) ms', t)
        self.frames = tuple(map(num, m.groups())) if m else None
        m = re.search(r'main thread median ([\d,.]+) ms, graphics card median ([\d,.]+) ms', t)
        self.threads = tuple(map(num, m.groups())) if m else None
        m = re.search(r'memory (\d+) MiB', t)
        self.memory = int(m.group(1)) if m else None
        m = re.search(r'(\d+x\d+), quality (\w+)', t)
        self.setting = f'{m.group(1).replace("x", " × ")}, Stufe {m.group(2)}' if m else ''
        self.bad = [re.sub(r'\s+t=[\d,]+.*', '', x.strip()) for x in t.splitlines() if re.match(r'\s*(FAIL|ERROR)', x)]

    @property
    def result(self):
        if not self.done:
            return 'nicht_getestet'
        return 'bestanden' if self.failed == 0 and self.errors == 0 and self.passed > 0 else 'fehlgeschlagen'


def collect(folder, before=None, after=None):
    """{part: Report} of a Shots folder, inside of a window of time."""
    out = {}
    for f in sorted(Path(folder).glob('*/report.txt')):
        try:
            r = Report(f)
        except OSError:
            continue
        if (before and r.time >= before) or (after and r.time < after):
            continue
        out[r.part] = r
    return out


OLD = 'share by the formula of 0.2.3 %'
SHARE = 'share of speed %'
GAIT = [('walk slowly', 'hardly walk', 'Ganz langsam gehen'), ('walk', 'walk slowly', 'Gehen'), ('run', 'run', 'Laufen'), ('sprint', 'sprint', 'Sprinten'), ('crouch', 'crouch', 'Schleichen'),
        ('aim forward', 'aim forward', 'Zielen, vorwärts'), ('aim right', 'aim right', 'Zielen, nach rechts'), ('aim left', 'aim left', 'Zielen, nach links'), ('aim back', 'aim back', 'Zielen, rückwärts')]


def gait(path):
    """{(body, movement): share of foot sliding in % by the old formula, so that both versions compare}"""
    return {(r['body'], r['movement']): (value(r, OLD) if value(r, OLD) is not None else value(r, SHARE)) for r in rows(path)}


def light(path):
    k = 'median brightness 0-255'
    return {(r['place'], value(r, 'hour')): (value(r, k), value(r, 'nearly black %')) for r in rows(path)}


def dark(table):
    """Views below brightness 40 and views that are nearly black on more than 30 % of the picture."""
    return sum(v[0] < 40 for v in table.values()), sum(v[1] > 30 for v in table.values()), len(table)


GRIP = [('Waffe schräg in der Hand', '°', 'gun turned in the hand deg', 'weapon turned in the hand deg', 8), ('Rechte Handfläche zum Griff', 'mm', 'palm to grip mm', 'right palm mm', 15),
        ('Linke Handfläche zum Kontakt', 'mm', 'left palm to support mm', 'left palm mm', 20), ('Handgelenk gebeugt', '°', 'right wrist bend deg', 'right wrist deg', 35), ('Mündung zum Ziel', '°', 'muzzle off target deg', 'muzzle off target deg', 1)]


def grips(path):
    return [r for r in rows(path) if r.get('body') and r['body'] != 'body' and r.get('pose') != 'pose']


def worst(table, column, test=lambda r: True):
    v = [value(r, column) for r in table if test(r)]
    v = [abs(x) for x in v if x is not None]
    return max(v) if v else None


def middle(values):
    return statistics.median(values) if values else None
