"""Settings, folders and sources. Nothing private stands in this file: addresses, folders and the key come from the settings folder, which is not part of the repository."""
import json
import os
import re
import subprocess
from pathlib import Path

CODE = Path(__file__).resolve().parent.parent
PARTS = ('vorschau', 'figuren', 'welten', 'piloten', 'einstiege', 'waffen', 'ausruestung', 'medien', 'vergleiche', 'faehigkeiten', 'qualitaet', 'dokumente', 'builds')
KINDS = ('eintrag', 'bild', 'video', 'vergleich', 'dokument', 'messung', 'pruefung', 'build', 'problem')
ORIGINS = ('spielbild', 'konzept', 'rendering', 'demonstrator', 'messung', 'text')
STAGES = ('implementiert', 'teilweise', 'vorbereitet', 'geplant')
MATURITY = ('zwischenstand', 'final')
DEFAULTS = {
    'adresse': '', 'wurzeln': [], 'fertig': ['0.2', '0.2.3', '0.2.4', '0.3.0', '0.3.1', '0.3.2'], 'ffmpeg': '',
    'stand': '',      # While a new version is being built: the finished one that all sections but the preview go on showing.
    'grenze_mb': 800, 'warnung_mb': 600, 'prozesse': 3, 'ruhezeit_s': 30,
}


class Stop(Exception):
    """Ends the run with a sentence for the owner."""


def main_checkout():
    """Folder of the main working copy, also when this file lies in a second work tree."""
    try:
        out = subprocess.run(['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'], cwd=CODE, capture_output=True, text=True, timeout=20)
        if out.returncode == 0:
            return Path(out.stdout.strip()).parent
    except (OSError, subprocess.SubprocessError):
        pass
    return CODE.parent.parent


def home():
    if os.environ.get('NEXUS_PORTAL_HOME'):
        return Path(os.environ['NEXUS_PORTAL_HOME'])
    return main_checkout()/'project-nexus'/'.pipeline'/'portal'


class Settings:
    def __init__(self, folder=None):
        self.home = Path(folder) if folder else home()
        self.file = self.home/'einstellungen.json'
        data = dict(DEFAULTS)
        if self.file.exists():
            data.update(json.loads(self.file.read_text(encoding='utf-8-sig')))
        self.data = data
        self.address = (os.environ.get('NEXUS_PORTAL_URL') or data['adresse']).rstrip('/')
        self.key = os.environ.get('NEXUS_SYNC_KEY') or self._key()
        self.roots = [Path(p) for p in data['wurzeln']]

    def _key(self):
        f = self.home/'schluessel.txt'
        return f.read_text(encoding='utf-8-sig').strip() if f.exists() else ''

    def __getitem__(self, name):
        return self.data[name]

    def prepare(self):
        """Creates the folder and a settings file with the likely project folders. An existing file stays as it is."""
        for f in (self.home, self.home/'protokoll', self.home/'arbeit'):
            f.mkdir(parents=True, exist_ok=True)
        if not self.file.exists():
            main = main_checkout()
            near = [main/'wt'/'join'/'project-nexus', main/'project-nexus']
            self.data['wurzeln'] = [p.as_posix() for p in near if p.is_dir()]
            self.roots = [Path(p) for p in self.data['wurzeln']]
            self.file.write_text(json.dumps(self.data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
            return True
        return False


class Sources:
    """Named folders from freigabe.json. `projekt` is the first project root that has documents, `haupt` the last one in the list, where the archives lie."""

    def __init__(self, settings, rules):
        roots = [r for r in settings.roots if (r/'Docs').is_dir()]
        if not roots:
            raise Stop('Kein Projektordner gefunden. In einstellungen.json unter "wurzeln" steht kein Ordner, der "Docs" enthält.')
        self.project = roots[0]
        self.main = roots[-1]
        self.version = settings['stand'] or project_version(self.project)
        # The last finished version. What was not played again since then keeps its picture and its version number.
        self.previous = next((v for v in reversed(settings['fertig']) if v != self.version and (self.main/'Unity'/'Builds'/f'Archiv-{v}'/'Shots').is_dir()), None)
        self.named = {}
        for name, s in rules['quellen'].items():
            base = self.project if s.get('wurzel', 'projekt') == 'projekt' else self.main
            places = [base/p.replace('{version}', self.version) for p in (s['pfad'] if isinstance(s['pfad'], list) else [s['pfad']])]
            self.named[name] = dict(s, folder=next((p for p in places if p.is_dir()), places[-1]))
            if self.previous and 'sonst' in s:
                self.named[name]['before'] = self.main/s['sonst'].replace('{vorige}', self.previous)

    @property
    def build(self):
        """The Windows build of the present version: the kept one as soon as the version is in the archive, so that a later trial build never passes for it."""
        builds = self.project/'Unity'/'Builds'
        kept = builds/f'Archiv-{self.version}'/'Windows'
        return kept if kept.is_dir() else builds/'Windows'

    def folder(self, name):
        return self.named[name]['folder']

    def kept(self, name):
        """Does this source lie in the archive of a finished version?"""
        return any(p.name.startswith('Archiv-') for p in self.folder(name).parents)

    def path(self, name, relative):
        return self.named[name]['folder']/relative

    def shown(self, path):
        """Path as the owner sees it: inside the project, never with a drive."""
        path = Path(path)
        for root in (self.project, self.main):
            try:
                return path.relative_to(root).as_posix()
            except ValueError:
                continue
        return path.name


def project_version(root):
    f = root/'Unity'/'ProjectSettings'/'ProjectSettings.asset'
    if f.exists():
        m = re.search(r'bundleVersion:\s*([\w.\-]+)', f.read_text(encoding='utf-8', errors='replace'))
        if m:
            return m.group(1)
    return 'unbekannt'
