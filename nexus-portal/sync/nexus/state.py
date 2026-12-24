"""What the tool remembers between two runs: fingerprints of the originals, finished conversions, what the portal already has. Plus lock and log."""
import json
import msvcrt
import os
import time
from datetime import datetime
from pathlib import Path


class Busy(Exception):
    pass


class Lock:
    """Only one run at a time. The lock belongs to the process and vanishes with it, also after a crash."""

    def __init__(self, folder):
        self.path = Path(folder)/'lauf.sperre'

    def __enter__(self):
        self.f = open(self.path, 'a+b')
        try:
            self.f.seek(0)
            msvcrt.locking(self.f.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            self.f.close()
            raise Busy('Es läuft schon ein Abgleich. Dieser hier hört auf, es geht nichts verloren.') from None
        return self

    def __exit__(self, *_):
        self.f.seek(0)
        msvcrt.locking(self.f.fileno(), msvcrt.LK_UNLCK, 1)
        self.f.close()


class State:
    """zustand.json: `quellen` fingerprints by path, size and time; `umwandlungen` finished conversions; `portale` per address the items it has."""

    def __init__(self, folder, address=''):
        self.path = Path(folder)/'zustand.json'
        self.data = {'quellen': {}, 'umwandlungen': {}, 'portale': {}}
        if self.path.exists():
            try:
                self.data.update(json.loads(self.path.read_text(encoding='utf-8')))
            except ValueError:
                os.replace(self.path, self.path.with_suffix('.defekt'))
        self.items = self.data['portale'].setdefault(address, {}) if address else {}
        self.sources, self.done = self.data['quellen'], self.data['umwandlungen']

    def save(self):
        new = self.path.with_suffix('.neu')
        new.write_text(json.dumps(self.data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        for _ in range(20):
            try:
                os.replace(new, self.path)
                return
            except PermissionError:
                time.sleep(.2)
        os.replace(new, self.path)


class Log:
    def __init__(self, folder, quiet=False):
        self.quiet = quiet
        self.path = Path(folder)/'protokoll'/(datetime.now().strftime('%Y-%m-%d_%H%M%S')+'.txt') if folder else None
        self.lines = []

    def __call__(self, text='', screen=True):
        if screen and not self.quiet:
            print(text, flush=True)
        if self.path:
            with open(self.path, 'a', encoding='utf-8') as f:
                f.write(datetime.now().strftime('%H:%M:%S ')+str(text)+'\n')

    def only(self, text):
        self(text, screen=False)
