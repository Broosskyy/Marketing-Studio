"""Client of the portal. Every request may be repeated, so lost connections are simply tried again after a while."""
import json
import socket
import time
import urllib.error
import urllib.request

from .config import Stop

WAITS = (2, 5, 15, 30)
AGENT = 'nexus-sync/1'


class Failed(Exception):
    def __init__(self, status, error, message, more=None):
        super().__init__(f'{message or error} ({status})')
        self.status, self.error, self.more = status, error, more or {}


class Portal:
    def __init__(self, address, key, waits=WAITS, say=print):
        if not address:
            raise Stop('In einstellungen.json fehlt die Adresse des Portals ("adresse").')
        if not key:
            raise Stop('Es fehlt der Schlüssel des Werkzeugs (schluessel.txt im Einstellungsordner).')
        local = address.split('//')[-1].split('/')[0].split(':')[0] in ('127.0.0.1', 'localhost')
        if not address.startswith('https://') and not local:
            raise Stop('Die Adresse des Portals muss mit https:// beginnen, sonst ginge der Schlüssel offen durchs Netz.')
        self.address, self.key, self.waits, self.say = address, key, waits, say

    def _send(self, method, url, body, headers, timeout):
        last = None
        for wait in (*self.waits, None):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers, method=method), timeout=timeout) as r:
                    return r.read()
            except urllib.error.HTTPError as e:
                text = e.read()
                try:
                    d = json.loads(text)
                except ValueError:
                    d = {}
                last = Failed(e.code, d.get('error', 'http'), d.get('message', ''), d)
                if e.code < 500 and e.code not in (408, 425, 429):
                    raise last from None
            except (urllib.error.URLError, socket.timeout, ConnectionError, TimeoutError) as e:
                last = Failed(0, 'verbindung', f'Portal nicht erreichbar: {getattr(e, "reason", e)}')
            if wait is not None:
                self.say(f'  Noch einmal in {wait} s: {last}')
                time.sleep(wait)
        raise last

    def call(self, method, path, body=None):
        data = None if body is None else json.dumps(body, ensure_ascii=False).encode('utf-8')
        if data and len(data) > 4_000_000:
            raise Stop('Ein Päckchen ist größer als 4 MB, das Portal nimmt es nicht an.')
        h = {'Authorization': 'Bearer '+self.key, 'Accept': 'application/json', 'User-Agent': AGENT}
        if data:
            h['Content-Type'] = 'application/json; charset=utf-8'
        return json.loads(self._send(method, self.address+path, data, h, 90) or b'{}')

    def post(self, name, body):
        return self.call('POST', '/api/sync/'+name, body)

    def get(self, name):
        return self.call('GET', '/api/sync/'+name)

    def upload(self, target, data):
        """Sends one file to the signed address with exactly the named headers. The key of the tool never goes along."""
        url = target['url'] if '://' in target['url'] else self.address+target['url']
        self._send(target.get('method', 'PUT'), url, data, {'User-Agent': AGENT, **target.get('headers', {})}, 600)
