"""Stand-in of the portal for the tests: same questions and answers as in ARCHITEKTUR.md, everything in memory, with faults on request."""
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KEY = 'ein-schluessel-nur-fuer-die-tests'
ID, PATH = re.compile(r'^[a-z0-9][a-z0-9._-]{0,119}$'), re.compile(r'^[0-9a-f]{16}/[a-z]{1,16}\.[a-z0-9]{2,5}$')
SECTIONS = 'vorschau figuren welten piloten einstiege waffen ausruestung medien vergleiche faehigkeiten qualitaet dokumente builds'.split()
KINDS = 'eintrag bild video vergleich dokument messung pruefung build problem'.split()
ORIGINS = 'spielbild konzept rendering demonstrator messung text'.split()
STAGES = 'implementiert teilweise vorbereitet geplant'.split()


def check(i):
    """Problems of one content by the rules of the contract."""
    out = []
    def bad(field, message): out.append({'id': i.get('id'), 'field': field, 'message': message})
    if not ID.match(i.get('id') or ''): bad('id', 'Form')
    if not re.match(r'^[0-9a-f]{16,64}$', i.get('sha') or ''): bad('sha', 'Form')
    for name, allowed in (('section', SECTIONS), ('kind', KINDS), ('origin', ORIGINS), ('stage', STAGES), ('maturity', ['zwischenstand', 'final'])):
        if i.get(name) not in allowed: bad(name, f'{i.get(name)} gibt es nicht')
    if not i.get('title') or len(i['title']) > 300: bad('title', 'fehlt oder zu lang')
    if len(i.get('summary') or '') > 4000: bad('summary', 'zu lang')
    if len(i.get('body') or '') > 1_000_000: bad('body', 'zu lang')
    if len(i.get('tags') or []) > 40 or any(len(t) > 60 for t in i.get('tags') or []): bad('tags', 'zu viele oder zu lang')
    if len(i.get('version') or '') > 60: bad('version', 'zu lang')
    if len(json.dumps(i.get('data') or {}, ensure_ascii=False)) > 400_000: bad('data', 'zu groß')
    roles = [f['role'] for f in i.get('files') or []]
    if len(roles) != len(set(roles)) or len(roles) > 12: bad('files', 'jede Rolle nur einmal')
    for f in i.get('files') or []:
        if not PATH.match(f['path']) or not 0 < f['bytes'] <= 50*1024*1024: bad('files', f['path'])
        if not re.match(r'^[a-z]+/[a-z0-9.+-]+$', f['type']): bad('files', f'Art {f["type"]}')
    return out


class Portal:
    def __init__(self):
        self.files, self.items, self.revs, self.answers, self.reviews, self.runs, self.board = {}, {}, {}, [], [], [], None
        self.removed, self.requests, self.faults, self.extra, self.slims = set(), [], [], 0, []
        portal = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_): pass

            def answer(self, status, body):
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def handle_any(self):
                raw = self.rfile.read(int(self.headers.get('Content-Length') or 0))
                name = self.path.split('/')[-1].split('?')[0]
                portal.requests.append((self.command, self.path, self.headers.get('Authorization')))
                fault = next((f for f in portal.faults if f[0] in self.path), None)
                if fault:
                    portal.faults.remove(fault)
                    return self.answer(fault[1], {'error': 'gestoert', 'message': 'Absichtlicher Fehler'})
                if self.command == 'PUT':
                    portal.files['/'.join(self.path.split('/')[-2:])] = raw
                    return self.answer(200, {})
                if self.headers.get('Authorization') != 'Bearer '+KEY:
                    return self.answer(401, {'error': 'schluessel', 'message': 'Schlüssel fehlt oder ist falsch.'})
                body = json.loads(raw) if raw else {}
                f = getattr(portal, 'do_'+name, None)
                return self.answer(*f(body)) if f else self.answer(404, {'error': 'unbekannt'})
            do_GET = do_POST = do_PUT = handle_any

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.address = f'http://127.0.0.1:{self.server.server_port}'
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def missing(self, items):
        return sorted({f['path'] for i in items for f in i['files'] if len(self.files.get(f['path'], b'')) != f['bytes']})

    def do_plan(self, body):
        problems = [p for i in body['items'] for p in check(i)]
        if problems: return 400, {'error': 'inhalt', 'problems': problems}
        return 200, {'uploads': [{'path': p, 'url': f'{self.address}/ablage/{p}', 'method': 'PUT', 'headers': {}} for p in self.missing(body['items'])], 'known': [], 'changed': [], 'created': []}

    def do_commit(self, body):
        problems = [p for i in body['items'] for p in check(i)]
        if problems: return 400, {'error': 'inhalt', 'problems': problems}
        if self.missing(body['items']): return 409, {'error': 'dateien_fehlen', 'missing': self.missing(body['items'])}
        out = {'created': [], 'revised': [], 'updated': [], 'unchanged': []}
        for i in body['items']:
            old = self.items.get(i['id'])
            out['created' if not old else 'revised' if old['sha'] != i['sha'] else 'unchanged' if old == i and i['id'] not in self.removed else 'updated'].append(i['id'])
            if not old or old['sha'] != i['sha']: self.revs.setdefault(i['id'], []).append(i['sha'])
            self.items[i['id']] = i
            self.removed.discard(i['id'])
        return 200, out

    def do_board(self, body):
        self.board = body
        return 200, {'ok': True}

    def do_run(self, body):
        self.runs.append(body)
        return 200, {'ok': True}

    def do_usage(self, _):
        return 200, {'files': len(self.files), 'bytes': sum(map(len, self.files.values()))+self.extra, 'database': 0, 'budget': 800_000_000}

    def do_slim(self, body):
        """Gives up the full pictures of what is no longer the current revision."""
        now = {f['path'] for i in self.items.values() for f in i['files']}
        coming = {f['path'] for i in self.items.values() if i['id'] in body.get('coming', []) for f in i['files']}
        big = lambda paths: [p for p in self.files if '/full.' in p and p in paths]
        gone, freed = [], 0
        for p in big(set(self.files)-now):
            if freed >= body['need']: break
            gone.append(p); freed += len(self.files.pop(p))
        self.slims.append(body)
        return 200, {'freed': freed, 'revisions': len(gone), 'possible': sum(len(self.files[p]) for p in big((set(self.files)-now)|coming))}

    def do_remove(self, body):
        self.removed.update(body['ids'])
        return 200, {'removed': body['ids']}

    def do_feedback(self, _):
        states = {r['item']: {'rev': r['rev'], 'status': r['status']} for r in self.reviews if r['status']}
        return 200, {'now': '2026-12-25T10:00:00.000Z', 'reviews': [dict(r) for r in self.reviews], 'states': states, 'marks': []}

    def do_answer(self, body):
        new = body not in self.answers
        self.answers.append(body)
        return 200, {'id': 'c-1', 'created': new}

    def do_pair(self, body):
        return 200, {'url': self.address+'/k/abc', 'expires_at': '2026-12-26T10:00:00.000Z'}
