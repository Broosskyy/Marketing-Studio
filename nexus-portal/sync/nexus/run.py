"""One run: find out what is new, convert it in small batches, upload, register, forget the temporary files. Every batch is finished before the next one starts, so an interruption costs one batch at most."""
import hashlib
import json
import shutil
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from . import media as conv
from .api import Failed
from .catalog import RUNNING
from .config import PARTS, Stop
from .state import State

BATCH, BATCH_TEXT = 24, 2_500_000
MB = 1_000_000                 # the portal shows its budget the same way
SPARE = 10*MB                  # made free on top, so that not every batch has to ask
FIELDS = ('section', 'kind', 'title', 'summary', 'body', 'tags', 'origin', 'stage', 'maturity', 'version', 'parent', 'sort', 'data', 'captured_at')
NAMES = {'vorschau': 'Entwicklungsvorschau', 'figuren': 'Figuren', 'welten': 'Welten', 'piloten': 'Piloten', 'einstiege': 'Einstiege', 'waffen': 'Waffen', 'ausruestung': 'Ausrüstung', 'medien': 'Medien', 'vergleiche': 'Vergleiche', 'faehigkeiten': 'Fähigkeiten', 'qualitaet': 'Qualität', 'dokumente': 'Dokumente', 'builds': 'Builds'}


def sha(*values):
    return hashlib.sha256(json.dumps(values, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()


def stamp():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def size(n):
    return f'{n/MB:.1f} MB'.replace('.', ',') if n < 100*MB else f'{n/MB:.0f} MB'


class Job:
    """One content that has to be sent. `convert`: its files have to be made first."""

    def __init__(self, item, source, mark, meta):
        self.item, self.source, self.sha, self.meta = item, source, mark, meta
        self.files, self.face, self.convert, self.state, self.bytes, self.failed = [], None, False, 'neu', 0, False


class Run:
    def __init__(self, settings, catalog, portal=None, converter=None, log=print, only=None, force=False, state=None):
        self.settings, self.catalog, self.portal, self.converter, self.log = settings, catalog, portal, converter, log
        self.only, self.force = only, force
        self.state = state or State(settings.home, settings.address)
        self.lock = threading.Lock()
        self.errors, self.bad, self.kept, self.count = list(), [], [], Counter()
        self.uploads = self.sent = self.freed = self.slimmed = 0
        self.room = float('inf')
        self.making, self.wanted, self.waits = {}, set(), []

    # ---- what is new

    def digest(self, path):
        """Fingerprint of an original. It is read again only when size or time have changed."""
        s = path.stat()
        key, now = str(path), [s.st_size, s.st_mtime_ns]
        old = self.state.sources.get(key)
        if old and old[:2] == now:
            return old[2]
        value = conv.digest(path)
        with self.lock:
            self.state.sources[key] = [*now, value]
        return value

    def original(self, m):
        """Fingerprint of everything a set of files is made from, with the version of the conversion."""
        if not m.video:
            return sha(conv.EDITION, [self.digest(f) for f in m.files])
        return sha(conv.EDITION, 'film', self._film(m.video))

    def _film(self, spec):
        out = {k: v for k, v in spec.items() if k not in ('path', 'frames', 'below', 'sound')}
        out['of'] = conv.fingerprint(spec) if spec.get('frames') else self.digest(spec['path'])
        if spec.get('below'):
            out['below'] = self._film(spec['below'])
        return out

    def jobs(self):
        """Compares the catalogue with what the portal has. Nothing is converted here."""
        out, counted = [], set()
        running = self.catalog.left[RUNNING]
        for item in self.catalog.items.values():
            if self.only and item.section != self.only:
                continue
            old = self.state.items.get(item.id)
            try:
                source = [self.original(m) for m in (item.media, item.table) if m]
            except FileNotFoundError:           # a test round is just replacing it, the next run brings it
                self.waits.append(item.id)
                continue
            judged = item.judge if item.judge is not None else [item.body, None if item.kind in ('bild', 'video') else item.summary, {k: v for k, v in item.data.items() if k not in ('path', 'group', 'decide', 'decide_sort', 'collection')} if item.kind not in ('bild', 'video') else None]
            meta = sha({k: getattr(item, k) for k in FIELDS})
            job = Job(item, source, sha(source, judged), meta)
            done = [self.state.done.get(s) for s in source]
            if old and old['sha'] == job.sha:
                job.files, job.face = old['files'], old.get('face')
                job.state = 'gleich' if old['meta'] == meta else 'beschriftung'
            elif old and old.get('text') == sha(judged) and old.get('source') == source:
                job.sha, job.files, job.face, job.state = old['sha'], old['files'], old.get('face'), 'gleich' if old['meta'] == meta else 'beschriftung'
            else:
                job.state = 'fassung' if old else 'neu'
                if source and old and old.get('source') == source:
                    job.files, job.face = old['files'], old.get('face')
                elif source and all(done):
                    job.files, job.face = [f for d in done for f in d['files']], done[0].get('face')
                elif source:
                    job.convert = True
                    job.bytes = sum(guess(m) for m, mark in zip([m for m in (item.media, item.table) if m], source) if mark not in counted)
                    counted.update(source)
            if old and running and old.get('path') and not item.media:
                # Its part of the test round is just being played again. The portal keeps the old picture until the new one is there.
                job.state, job.convert = 'gleich', False
                self.waits.append(item.id)
            if old and old.get('weg') and job.state == 'gleich':
                job.state = 'beschriftung'
            job.judged = sha(judged)
            out.append(job)
        return out

    def gone(self):
        """Contents the portal shows although the catalogue no longer has them."""
        return [i for i, s in self.state.items.items() if i not in self.catalog.items and not s.get('weg') and (not self.only or s.get('section') == self.only)]

    # ---- sending

    def _make(self, m, mark):
        """Files of one original. Two contents may show the same picture: it is converted once, the second one waits for it."""
        with self.lock:
            event = self.making.get(mark)
            mine = event is None
            if mine:
                event = self.making[mark] = threading.Event()
        if not mine:
            event.wait()
            d = self.state.done.get(mark)
            if not d:
                raise conv.Bad('schon einmal als unbrauchbar erkannt')
            return d['files'], d['face']
        try:
            made, face = self.converter.video(m.video) if m.video else self.converter.table(m.files) if m.kind == 'table' else self.converter.picture(m.path)
            with self.lock:
                self.state.done[mark] = {'files': made, 'face': face}
            return made, face
        finally:
            event.set()

    def convert(self, job, again=False):
        """Makes the files. A useless picture never stops the run: the content then goes without it, or stays away if it is nothing but the picture."""
        item, files = job.item, []
        old = self.state.items.get(item.id)
        for m, mark in zip([m for m in (item.media, item.table) if m], job.source):
            try:
                made, face = self._make(m, mark)
            except (conv.Bad, FileNotFoundError) as e:
                e = 'ist gerade verschwunden, der nächste Lauf holt es nach' if isinstance(e, FileNotFoundError) else e
                with self.lock:
                    self.bad.append(f'{m.shown}: {e}')
                job.failed = True
                if item.kind in ('bild', 'video') or old and old['files']:        # better the last picture than none
                    return False
                continue
            files += made
            job.face = job.face or face
        same_picture = not again and old and item.id not in self.wanted and job.item.kind == 'bild' and not self.force and not (item.media and item.media.always) and item.maturity == old.get('maturity') == 'zwischenstand' and conv.alike(old.get('face'), job.face)
        if same_picture:
            job.files, job.face, job.sha, job.state = old['files'], old['face'], old['sha'], 'gleich' if old['meta'] == job.meta else 'beschriftung'
            with self.lock:
                self.kept.append(item.id)
            return True
        job.files, job.bytes = files, sum(f['bytes'] for f in files)
        return True

    def body(self, job):
        return {'id': job.item.id, 'sha': job.sha, 'files': job.files, 'note': job.item.note, **{k: getattr(job.item, k) for k in FIELDS}}

    def send(self, jobs):
        """One batch: convert, ask what is missing, upload, register, remember."""
        todo = [j for j in jobs if j.convert]
        fine = set(jobs)
        if todo:
            with ThreadPoolExecutor(max(1, min(3, self.settings['prozesse']))) as pool:
                for job, good in zip(todo, pool.map(self.convert, todo)):
                    if not good:
                        fine.discard(job)
        jobs = [j for j in jobs if j in fine]
        lost = 0
        try:
            while jobs:
                try:
                    self._put(jobs)
                    result = self.portal.post('commit', {'items': [self.body(j) for j in jobs], 'run': self.id})
                    break
                except Failed as e:
                    if e.status == 409 and e.more.get('missing') and lost < 2:
                        lost += 1
                    else:
                        jobs = self._repair(jobs, e)
            else:
                return
            for name in ('created', 'revised', 'updated', 'unchanged'):
                self.count[name] += len(result[name])
            for j in jobs:
                # Without its picture a content is not done: the next run tries again.
                self.state.items[j.item.id] = {'sha': '' if j.failed else j.sha, 'meta': j.meta, 'files': j.files, 'face': j.face, 'source': None if j.failed else j.source, 'text': j.judged, 'section': j.item.section, 'title': j.item.title, 'maturity': j.item.maturity, 'path': j.item.media.shown if j.item.media else None}
            self.state.save()
        finally:
            shutil.rmtree(self.converter.work, ignore_errors=True)

    def _make_room(self, need):
        """Replaced revisions give up their big files, oldest first. What is approved or in a valid pack stays whole, the portal sees to that."""
        while need > self.room:
            d = self.portal.post('slim', {'need': need-self.room+SPARE})
            self.room += d['freed']
            self.freed += d['freed']
            self.slimmed += d['revisions']
            if not d['freed']:
                raise Stop(f'Der Speicher des Portals ist voll: {size(need)} werden gebraucht, frei sind {size(max(0, self.room))}. Der Lauf hört hier auf, alles bis hierher ist gesichert.')

    def _put(self, jobs):
        """Uploads what the portal lacks. A file that is only remembered but gone on both sides is made again."""
        plan = self.portal.post('plan', {'items': [self.body(j) for j in jobs]})
        work, again = self.converter.work, {}
        for u in plan['uploads']:
            if not (work/u['path']).is_file():
                job = next(j for j in jobs if any(f['path'] == u['path'] for f in j.files))
                again[job.item.id] = job
        if again:
            for job in again.values():
                for mark in job.source:
                    self.state.done.pop(mark, None)
                    self.making.pop(mark, None)
            for job in again.values():
                job.face = None
                self.convert(job, again=True)
            plan = self.portal.post('plan', {'items': [self.body(j) for j in jobs]})
        sizes = {f['path']: f['bytes'] for j in jobs for f in j.files}
        need = sum(sizes[u['path']] for u in plan['uploads'])
        self._make_room(need)

        def one(u):
            self.portal.upload(u, (work/u['path']).read_bytes())
            return sizes[u['path']]
        with ThreadPoolExecutor(3) as pool:
            done = sum(pool.map(one, plan['uploads']))
        self.uploads += len(plan['uploads'])
        self.sent += done
        self.room -= done

    def _repair(self, jobs, e):
        """Takes out the contents that the portal refuses and names them, everything else is tried again."""
        wrong = {p['id']: f'{p["field"]}: {p["message"]}' for p in e.more.get('problems') or [] if p.get('id')}
        if not wrong:
            raise e
        for id, why in wrong.items():
            self.errors.append(f'{id}: Das Portal nimmt es nicht an ({why})')
        left = [j for j in jobs if j.item.id not in wrong]
        if len(left) == len(jobs):
            raise e
        return left

    def go(self, jobs, agreed=False):
        """Sends everything that changed. Returns False when the owner has to agree to the size first."""
        self.id = datetime.now().strftime('lauf-%Y%m%d-%H%M%S')
        started = stamp()
        usage = self.portal.get('usage')
        if not usage['files'] and any(i['files'] for i in self.state.items.values()):
            raise Stop('Das Portal ist leer, dieses Werkzeug hat sich aber gemerkt, was dort schon liegt. Stimmt die Adresse? Wenn ja: nexus-sync neu-aufbauen, dann wird alles noch einmal hochgeladen.')
        # Where the owner wants a change, even a small one is shown as a new revision.
        self.wanted = {i for i, v in self.portal.get('feedback')['states'].items() if v['status'] == 'ueberarbeitung'}
        most, warn = self.settings['grenze_mb']*MB, self.settings['warnung_mb']*MB
        new = [j for j in jobs if j.state != 'gleich']
        guessed = sum(j.bytes for j in new)
        after = usage['bytes']+guessed
        can = 0
        if after > most:
            can = min(after-most, self.portal.post('slim', {'need': 0, 'coming': [j.item.id for j in new if j.state == 'fassung']})['possible'])
        self.log(f'Speicher des Portals: {size(usage["bytes"])} belegt, dieser Lauf braucht etwa {size(guessed)}, danach etwa {size(after)} von {size(most)}.')
        if can:
            self.log(f'Abgelöste Fassungen geben dafür ihre großen Dateien ab, etwa {size(can)}. Vorschaubilder, freigegebene Fassungen und gültige Pakete bleiben, die Originale liegen am PC.')
            after -= can
        if after > most and not agreed or after > most*1.15:
            self.log('Das passt nicht in den Speicher. Es wurde nichts hochgeladen. Kleiner geht es mit: nexus-sync --nur <bereich>')
            return False
        if after > warn and not agreed:
            self.log(f'Das geht über {self.settings["warnung_mb"]} MB. Es wurde nichts hochgeladen. Mit „nexus-sync --ja“ läuft es trotzdem.')
            for part, n in Counter({p: sum(j.bytes for j in new if j.item.section == p) for p in PARTS}).most_common():
                if n:
                    self.log(f'  {NAMES[part]}: {size(n)}')
            return False
        self.room, done, number = most-usage['bytes'], 0, 0
        stopped = None
        try:
            for batch in batches(new):
                self.send(batch)
                done += len(batch)
                number += 1
                self.log(f'  {done} von {len(new)}, {size(self.sent)} hochgeladen')
        except (Stop, Failed) as e:
            stopped = e
            self.errors.append(str(e))
        self.count['unchanged'] += len(jobs)-len(new)
        try:
            if not stopped and not self.only:
                self.portal.post('board', self.catalog.board)
            self.portal.post('run', {'id': self.id, 'started_at': started, 'finished_at': stamp(), **{k: self.count[k] for k in ('created', 'revised', 'updated', 'unchanged')}, 'uploads': self.uploads, 'bytes': self.sent, 'errors': (self.errors+self.bad)[:50]})
        except Failed as e:
            self.errors.append(str(e))
        self.tidy()
        self.state.save()
        if stopped:
            raise Stop(str(stopped))
        return True

    def tidy(self):
        """Forgets originals and conversions that nobody uses any more, so that the state does not grow for ever."""
        if self.only:
            return
        used = {s for i in self.state.data['portale'].values() for x in i.values() for s in x.get('source') or []}
        for k in [k for k in self.state.done if k not in used]:
            del self.state.done[k]
        shutil.rmtree(self.converter.work, ignore_errors=True)

    def hide(self):
        gone = self.gone()
        for n in range(0, len(gone), 100):
            self.portal.post('remove', {'ids': gone[n:n+100]})
            for i in gone[n:n+100]:
                self.state.items[i]['weg'] = True
        self.state.save()
        return gone


def guess(m):
    """Bytes a set of files will need, from the sizes of earlier sets. Only for the question whether everything fits."""
    if m.kind == 'table':
        return sum(f.stat().st_size for f in m.files)
    if m.video:
        spec = m.video
        if spec.get('frames'):
            seconds = (spec.get('end') or spec['count']/spec['fps'])-(spec.get('start') or 0)
        else:
            whole = m.path.stat().st_size*8/7_500_000
            seconds = (spec.get('end') or whole)-(spec.get('start') or 0)
        return int(max(1, seconds)*min(spec.get('rate') or 4_200_000, 4_200_000)/8)
    n = m.path.stat().st_size
    return int(min(n, conv.FULL_MAX)*1.25) if m.path.suffix.lower() in ('.jpg', '.jpeg') else int(min(n*.14, conv.FULL_MAX)+40_000)


def batches(jobs):
    """Parents first: the catalogue already has that order. Films go alone, they are big."""
    out, text = [], 0
    for j in jobs:
        n = len(json.dumps([j.item.body, j.item.data], ensure_ascii=False).encode())
        if out and (len(out) >= BATCH or text+n > BATCH_TEXT or (j.item.media and j.item.media.video)):
            yield out
            out, text = [], 0
        out.append(j)
        text += n
        if j.item.media and j.item.media.video:
            yield out
            out, text = [], 0
    if out:
        yield out


__all__ = ['Run', 'Job', 'size', 'NAMES', 'batches', 'guess', 'MB']
