"""Collects everything the portal shows: entries built from the documents, pictures and films found by the allow list. Knows nothing about uploading."""
import json
import posixpath
import re
import subprocess
import time
from collections import Counter
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from . import md, reports, rules as allow
from .config import KINDS, ORIGINS, PARTS, STAGES, Stop
from .gamedata import Game
from .guard import Refused

PICTURES = ('.png', '.jpg', '.jpeg', '.webp')
RUNNING = 'Prüfteil ohne fertigen Bericht'
MISSING = 'In den Unterlagen steht dazu nichts.'
# Entries that only hold others together. The portal shows what is in them and links them in the headings.
COLLECTIONS = re.compile(r'(figuren-(konzepte|spiel|pilotwesen)|familie-\w+|welten-konzepte|kraefte)\Z')


class Media:
    """One original. `video`: spec for the converter, else a picture or a table."""

    def __init__(self, path, match, source, relative, shown, video=None, version=None):
        self.path, self.match, self.source, self.relative, self.shown, self.video = Path(path), match, source, relative, shown, video
        self.kind = 'video' if video else {'.csv': 'table', '.json': 'table', '.md': 'text', '.txt': 'text'}.get(self.path.suffix.lower(), 'picture')
        self.always, self.version = bool(match['immer']), version      # version: only when it is not the one the source stands for
        self.time = self.path.stat().st_mtime
        self.files = [self.path]

    def together(self, others, shown):
        """One table out of several with the same head."""
        m = Media(self.path, self.match, self.source, self.relative, shown, version=self.version)
        m.files, m.time = [o.path for o in others], max(o.time for o in others)
        return m


class Item:
    FIELDS = ('id', 'section', 'kind', 'title', 'summary', 'body', 'tags', 'origin', 'stage', 'maturity', 'version', 'parent', 'sort', 'data', 'captured_at')

    def __init__(self, media=None, table=None, note=None, judge=None, **fields):
        """`judge`: what a judgement of the owner is about, when that is less than everything. Only a change of it makes a new revision, the rest is simply updated."""
        for name in self.FIELDS:
            setattr(self, name, fields.get(name))
        self.tags = [t for t in dict.fromkeys(self.tags or []) if t]
        self.data = {k: v for k, v in (self.data or {}).items() if v not in (None, '', [])}
        self.media, self.table, self.note, self.judge = media, table, note, judge

    def fields(self):
        return {name: getattr(self, name) for name in self.FIELDS}


def stamp(text):
    return datetime.fromisoformat(text).timestamp() if text else None


class Catalog:
    def __init__(self, settings, sources, rules, guard, say=print, now=None):
        self.settings, self.sources, self.rules, self.guard, self.say = settings, sources, rules, guard, say
        self.now = now or time.time()
        self.version = sources.version
        self.items, self.left, self.unused = {}, Counter(), Counter()
        self.waiting, self.problems, self.board = [], [], {}
        self.used, self.seen, self.captions = set(), set(), {}
        self.game = Game(sources.project)
        self.docs = sources.folder('dokumente')
        self.files, self.reports, self.older, self.stale = {}, {}, {}, {}
        for name in sources.named:
            self.files[name] = self._scan(name)

    # ---- reading the sources

    def window(self, name):
        s = self.sources.named[name]
        return stamp(s.get('vor')), stamp(s.get('nach'))

    def _scan(self, name):
        """{relative path: Media or reason}. Parts that were not played in this version yet come from the last finished one."""
        s, window = self.sources.named[name], self.window(name)
        if s.get('bericht'):
            self.reports[name] = reports.collect(self.sources.folder(name), *window)
        found = self._look(name, self.sources.folder(name), self.reports.get(name), self.sources.kept(name))
        if 'before' in s:
            self.older[name] = reports.collect(s['before'], *window)
            new = {p for p, r in self.reports[name].items() if r.done}
            found.update((rel, m) for rel, m in self._look(name, s['before'], self.older[name], True, self.sources.previous).items() if rel.split('/')[0] not in new)
        return found

    def _look(self, name, folder, played, kept, version=None):
        """Only files that a pattern names are touched at all."""
        found = {}
        if not folder.is_dir():
            return found
        before, after = self.window(name)
        patterns = {re.sub(r'\{[^}]*\}', '*', r['muster']) for r in self.rules['regeln'] if name in r['_quellen']}
        for p in sorted(patterns):
            for f in sorted(folder.glob(p)):
                rel = f.relative_to(folder).as_posix()
                if rel not in found and f.is_file():
                    found[rel] = self._judge(name, f, rel, before, after, played, kept, version)
        return found

    def _judge(self, name, f, rel, before, after, played, kept, version):
        m = allow.match(self.rules, name, rel)
        if m is None:
            return None
        if isinstance(m, str):
            return m
        s = f.stat()
        if (before and s.st_mtime >= before) or (after and s.st_mtime < after):
            return 'aus einem anderen Lauf'
        if s.st_size == 0:
            return 'leere Datei'
        if self.now-s.st_mtime < self.settings['ruhezeit_s']:
            self.waiting.append(rel)
            return 'wird gerade geschrieben'
        if self.sources.named[name].get('bericht'):
            r = played.get(rel.split('/')[0])
            # Pictures younger than the report: the part is playing right now. In an archive nothing plays any more, there a part may have been repeated.
            if not r or not r.done or r.time < s.st_mtime-120 and not kept:
                return RUNNING
        try:
            self.guard.name(self.sources.shown(f))
        except Refused as e:
            self.problems.append(f'{rel}: {e}')
            return 'gesperrt'
        return Media(f, m, name, rel, self.sources.shown(f), version=version)

    def count_rest(self):
        """Counts what no rule mentions, for the summary. Folders with thousands of single pictures are not opened."""
        for name in ('runde', 'dokumente', 'vorschau'):
            folder = self.sources.folder(name)
            known = self.files[name]
            for f in folder.rglob('*') if folder.is_dir() else ():
                if f.suffix.lower() in (*PICTURES, '.mp4') and f.is_file() and known.get(f.relative_to(folder).as_posix()) is None:
                    self.left['keine Regel'] += 1

    # ---- looking things up

    def document(self, name):
        """Text of a document, '' when it does not exist. Names are relative to the documents folder."""
        f = self.docs/name
        return md.read(f) if f.is_file() else ''

    @lru_cache(None)
    def dates(self, folder):
        """{path below the repository: time of the last change} from the history, because a checkout forgets when a file was made."""
        try:
            out = subprocess.run(['git', '-c', 'core.quotepath=off', 'log', '--format=@%ct', '--name-only', '--', '.'], cwd=folder, capture_output=True, timeout=120).stdout.decode('utf-8', 'replace')
        except (OSError, subprocess.SubprocessError):
            return {}
        found, now = {}, 0
        for line in out.splitlines():
            if line.startswith('@'):
                now = int(line[1:])
            elif line:
                found.setdefault(line, now)
        return found

    def changed(self, path):
        """Time a file was made: from the history for documents, from the disk for everything else."""
        path = Path(path)
        docs = self.sources.folder('handbuch')
        if docs in path.parents:
            tail = 'project-nexus/Docs/'+path.relative_to(docs).as_posix()
            known = self.dates(docs).get(tail)
            if known:
                return known
        return path.stat().st_mtime

    def made(self, m):
        """The same for an original. The time comes from the first look at it: a test round may be replacing the file right now."""
        return self.changed(m.path) if m.source in ('dokumente', 'handbuch', 'vorschau', 'messwerte') else m.time

    def media(self, source, relative, video=None):
        """Allowed original or None. Whoever uses a file asks here, so nothing gets around the allow list."""
        m = self.files.get(source, {}).get(relative)
        if not isinstance(m, Media):
            return None
        self.used.add((source, relative))
        return Media(m.path, m.match, source, relative, m.shown, video, m.version) if video else m

    def find(self, source, pattern):
        """First allowed original whose relative path fits the regular expression."""
        for rel, m in self.files.get(source, {}).items():
            if isinstance(m, Media) and re.fullmatch(pattern, rel):
                return self.media(source, rel)
        return None

    def caption(self, base, text):
        """Remembers the words below the pictures of a document. They describe a picture better than its rule can."""
        for words, target in md.pictures(text):
            if words:
                self.captions.setdefault(posixpath.normpath(posixpath.join(base, target)), md.clean(words))

    def report(self, part, source='runde'):
        return self.reports.get(source, {}).get(part) or self.older.get(source, {}).get(part)

    def edition(self, media=None, given=None):
        v = given or (media and (media.match['fassung'] or media.version or self.sources.named[media.source].get('fassung'))) or '@projekt'
        return self.version if v == '@projekt' else v

    def ripe(self, version, stage):
        return 'final' if version in self.settings['fertig'] and stage == 'implementiert' else 'zwischenstand'

    # ---- adding

    def add(self, id, section, kind, title, media=None, stage=None, origin=None, version=None, captured=None, maturity=None, base=None, body=None, **more):
        """Adds one content. Values that are not given come from the rule of its picture."""
        id = allow.md_id(id) if not re.fullmatch(r'[a-z0-9][a-z0-9._-]*', id) else id
        rule = media.match if media else {}
        origin = origin or (rule['herkunft'] if media else 'text')
        stage = stage or (rule['stand'] if media else 'geplant')
        assert section in PARTS and kind in KINDS and origin in ORIGINS and stage in STAGES, (id, section, kind, origin, stage)
        if id in self.items:
            self.problems.append(f'{id} kommt zweimal vor, der zweite Inhalt bleibt weg')
            return None
        version = self.edition(media, version)
        when = captured or (self.made(media) if media else None)
        item = Item(id=id, section=section, kind=kind, title=title, origin=origin, stage=stage, version=version, media=media, body=body,
                    maturity=maturity or self.ripe(version, stage), captured_at=when if isinstance(when, str) or when is None else reports.iso(when), **more)
        if media and 'path' not in item.data and media.shown not in self.seen:
            item.data['path'] = media.shown
            self.seen.add(media.shown)
        elif media and item.data.get('path') == media.shown:
            self.seen.add(media.shown)
        if item.body and base:
            item.body = relink(item.body, base, item.data.get('path'))
        self.items[id] = item
        return item

    def pictures(self):
        """Every allowed picture that stands on its own becomes a content of its own, in the words of its rule."""
        place = Counter()        # counted per rule: one more picture somewhere must not move all the others
        for source, found in self.files.items():
            for rel, m in found.items():
                if isinstance(m, str):
                    self.left[m] += 1
                if not isinstance(m, Media):
                    continue
                if not m.match.own:
                    continue
                id = m.match.id
                if source == 'alt024':
                    id += '-0.2.4'
                    if (source, rel) not in self.used:
                        self.unused['ältere Aufnahme ohne Gegenstück'] += 1
                        continue
                if id in self.items:
                    if self.items[id].media is not m:
                        self.unused['zweite Aufnahme derselben Stelle'] += 1
                    continue
                r = m.match
                place[r['_nummer']] += 1
                parent = r.parent if r.parent != id else None
                film = {'path': m.path} if r['art'] == 'video' else None
                self.add(id, r['abschnitt'], r['art'], r.title[:1].upper()+r.title[1:], media=self.media(source, rel, film), summary=self.captions.get(m.shown) or r.summary, parent=parent, tags=list(r['schlagworte'] or []),
                         sort=round(1000+r['_nummer']+place[r['_nummer']]/1000, 3), data={'group': allow.fill(r['gruppe'], r.found, self.rules['woerter']) if r['gruppe'] else None})
        for source, found in self.files.items():
            for rel, m in found.items():
                if isinstance(m, Media) and not m.match.own and (source, rel) not in self.used and m.kind == 'picture' and m.match['art'] == 'bild':
                    self.unused['erlaubt, aber von keinem Eintrag gebraucht'] += 1

    def finish(self):
        """Parents that do not exist are dropped, private things stop an item, everything else is cleaned."""
        for item in list(self.items.values()):
            if item.parent and item.parent not in self.items:
                self.problems.append(f'{item.id}: Der Eintrag {item.parent} fehlt')
                item.parent = None
            try:
                for name in ('title', 'summary', 'body', 'version'):
                    setattr(item, name, self.guard.text(getattr(item, name), item.id))
                item.data = self.guard.tree(item.data, item.id)
                item.tags = self.guard.tree(item.tags, item.id)
                if item.table:
                    text = ''.join(f.read_text(encoding='utf-8-sig', errors='replace') for f in item.table.files)
                    if self.guard.text(text, item.id) != text:
                        raise Refused('Pfad des PCs in der Tabelle')
            except Refused as e:
                self.problems.append(f'{item.id}: {e}, bleibt weg')
                self.left['privat'] += 1
                del self.items[item.id]
        for item in self.items.values():
            if item.parent and item.parent not in self.items:
                item.parent = None
        self.board = self.guard.tree(self.board, 'Startseite')
        for item in self.items.values():
            if COLLECTIONS.match(item.id):
                item.data['collection'] = True
        for n, q in enumerate(self.rules.get('entscheidungen', [])):
            if q['inhalt'] in self.items:
                self.items[q['inhalt']].data.update(decide=q['frage'], decide_sort=n)
            else:
                self.problems.append(f'freigabe.json, entscheidungen: Den Inhalt {q["inhalt"]} gibt es nicht')
        return self


def relink(body, base, path):
    """Links of a text that came from the folder `base` are made to fit the place `path`. Without a place, and for targets the portal does not have, only the words stay."""
    def one(m):
        bang, words, target = m.groups()
        if re.match(r'[a-z]+:|#', target):
            return m.group(0) if not bang else ''
        whole = posixpath.normpath(posixpath.join(base, target.split('#')[0]))
        if not path or not whole.lower().endswith(('.md', *PICTURES)):
            return '' if bang else words
        return f'{bang}[{words}]({posixpath.relpath(whole, posixpath.dirname(path))})'
    return re.sub(r'(!?)\[([^\]]*)\]\(([^)\s]+)\)', one, body)


def without_pictures(text):
    """Text without its pictures and their captions, they are shown as contents of their own."""
    text = re.sub(r'^!\[[^\]]*\]\([^)]*\)[ \t]*(?:\n\*[^\n]*\*[ \t]*(?=\n|$))?', '', text, flags=re.M)
    return re.sub(r'\n{3,}', '\n\n', text).strip()


def facts(*pairs):
    """[{name, value}] without empty values."""
    return [{'name': n, 'value': str(v)} for n, v in pairs if v not in (None, '')]


def bullet(lines):
    return '\n'.join(f'- {x}' for x in lines if x)


def build(settings, sources, rules, guard, say=print, now=None):
    """A test round deletes the files of a part before it plays it again. When that happens in the middle of reading, everything is read once more."""
    from .parts import ORDER
    for attempt in range(4):
        try:
            c = Catalog(settings, sources, rules, guard, say, now)
            for part in ORDER:
                part(c)
            c.pictures()
            c.count_rest()
            return c.finish()
        except FileNotFoundError as e:
            say(f'{Path(e.filename or "?").name} ist gerade verschwunden, vermutlich läuft eine Prüfrunde. Ich lese noch einmal.')
            time.sleep(attempt*5)
    raise Stop('Die Prüfrunde schreibt gerade zu viel um. Bitte später noch einmal starten.')


__all__ = ['Catalog', 'Item', 'Media', 'build', 'facts', 'bullet', 'relink', 'without_pictures', 'MISSING', 'json']
