"""Tests of the sync tool. Run from the folder `sync`: python -m unittest discover -s tests
The ones about the documents need the project folder and are skipped without it."""
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

from PIL import Image                                                         # noqa: E402

import fake                                                                   # noqa: E402
from nexus import api, catalog, config, feedback, media, qr, quiet, rules     # noqa: E402
from nexus.config import Stop                                                 # noqa: E402
from nexus.parts import films, preview                                                 # noqa: E402
from nexus.guard import Guard, Refused                                        # noqa: E402
from nexus.run import MB, Run, batches                                        # noqa: E402
from nexus.state import Busy, Lock, State                                     # noqa: E402

RULES = rules.load()


class NoWait:
    """Stands in for the brake: tests never wait for a game."""
    def wait(self): pass
    def run(self, cmd):
        r = quiet.subprocess.run(cmd, capture_output=True)
        return r.returncode, r.stdout, r.stderr.decode('utf-8', 'replace')


class Allowed(unittest.TestCase):
    def test_only_named_files_match(self):
        for source, path in (('runde', 'look/player.log'), ('runde', 'look/notizen.txt'), ('dokumente', 'geheim/x.jpg'), ('dokumente', 'figuren/quelle.psd'),
                             ('dokumente', 'PHASE_1_ERGEBNIS.entwurf.md'), ('dokumente', 'SPEICHER.md'), ('filme', 'auftrag_portal.txt'), ('filme', 'aufgehoben/irgendwas.png'), ('runde', '../look/a.png')):
            self.assertNotIsInstance(rules.match(RULES, source, path), rules.Match, path)

    def test_labels_come_from_the_rule(self):
        m = rules.match(RULES, 'dokumente', 'figuren/pilot_07_ansichten.jpg')
        self.assertIsInstance(m, rules.Match)
        self.assertEqual((m['abschnitt'], m['herkunft'], m['stand'], m.id, m.parent), ('figuren', 'konzept', 'geplant', 'figur-07-ansichten', 'figur-07'))

    def test_excluded_gives_a_reason(self):
        self.assertIsInstance(rules.match(RULES, 'runde', 'online/03_online_menu.png'), str)

    def test_every_rule_is_valid(self):
        self.assertGreater(len(RULES['regeln']), 50)       # load() refuses unknown values

    def test_star_stays_in_its_folder(self):
        self.assertIsNone(rules.pattern('a/*.png').match('a/b/c.png'))
        self.assertIsNone(rules.pattern('a/{n:zahl}.png').match('a/x.png'))


class Private(unittest.TestCase):
    def setUp(self):
        self.guard = Guard(names=['erikamuster', 'Erika Muster'])

    def test_names_of_files(self):
        for name in ('x/player.log', 'x/Player-prev.log', '.env', 'a/.env.local', 'server.key', 'schluessel.txt', 'credentials.json', 'a/erikamuster_1.png'):
            with self.assertRaises(Refused, msg=name):
                self.guard.name(name)
        self.guard.name('figuren/pilot_07.jpg')

    def test_secrets_in_texts(self):
        for text in ('Schreib an jemand@example.org.', 'api_key = abcdefgh12345678', 'Authorization: Bearer abcdefghijklmnop1234', 'eyJhbGciOiJIUzI1.eyJzdWIiOiIxMjM0NTY', '-----BEGIN PRIVATE KEY-----', 'von Erika Muster', 'Server 192.168.0.14'):
            with self.assertRaises(Refused, msg=text):
                self.guard.text(text, 'x')

    def test_paths_are_cut_out_and_noted(self):
        out = self.guard.text('Liegt in C:/Users/erikamuster/tmp/a.png und C:\\Arbeit\\project-nexus\\Docs\\X.md.', 'x')
        self.assertNotRegex(out, r'[A-Za-z]:[\\/]')
        self.assertIn('Docs/X.md', out)
        self.assertTrue(self.guard.notes)

    def test_ordinary_text_stays(self):
        text = 'Um 22:00 Uhr: 3 von 4 Teilen, Verhältnis 1:2, siehe Docs/OverhaulV2/PLAN.md.'
        self.assertEqual(self.guard.text(text, 'x'), text)

    def test_whole_values(self):
        with self.assertRaises(Refused):
            self.guard.tree({'facts': [{'name': 'a', 'value': 'b@example.org'}]}, 'x')


class Runs(unittest.TestCase):
    """The whole way against the stand-in of the portal, with a hand made catalogue."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='nxt-'))
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.portal = fake.Portal()
        self.addCleanup(self.portal.close)
        self.settings = config.Settings(self.dir/'home')
        for f in ('', 'protokoll', 'arbeit'):
            (self.dir/'home'/f).mkdir(exist_ok=True)
        self.settings.address, self.settings.key = self.portal.address, fake.KEY
        self.lines = []

    def picture(self, name, colour=(90, 30, 160), size=(1200, 700), spot=None):
        im = Image.effect_noise(size, 40).convert('RGB')
        im.paste(colour, (0, 0, size[0]//2, size[1]))
        if spot:
            im.paste(spot, (700, 100, 1100, 600))
        im.save(self.dir/name)
        return self.dir/name

    def catalogue(self, *items):
        c = catalog.Catalog.__new__(catalog.Catalog)
        c.items, c.left, c.unused, c.board, c.version = {i.id: i for i in items}, Counter(), Counter(), {'version': '0.3.0'}, '0.3.0'
        return c

    def item(self, id, path=None, kind='eintrag', always=False, **more):
        m = None
        if path:
            m = catalog.Media(path, {'immer': always}, 'runde', path.name, path.name)
        fields = dict(section='figuren', title=id, summary='Text', body=None, origin='text', stage='geplant', maturity='zwischenstand', version='0.3.0', sort=1, data={})
        fields.update(more)
        return catalog.Item(id=id, kind=kind, media=m, **fields)

    def go(self, *items, agreed=False, **more):
        run = Run(self.settings, self.catalogue(*items), api.Portal(self.portal.address, fake.KEY, waits=(0, 0), say=self.lines.append),
                  media.Converter(self.dir/'home'/'arbeit', NoWait(), ''), self.lines.append, **more)
        self.last = run
        return run.go(run.jobs(), agreed), dict(run.count)

    def test_same_content_twice(self):
        p = self.picture('a.png')
        self.assertEqual(self.go(self.item('a', p), self.item('b'))[1]['created'], 2)
        self.assertEqual({f.rsplit('/')[-1].split('.')[0] for f in self.portal.files}, {'thumb', 'view', 'full'})
        puts = sum(r[0] == 'PUT' for r in self.portal.requests)
        good, n = self.go(self.item('a', p), self.item('b'))
        self.assertEqual((n['unchanged'], n.get('created', 0), sum(r[0] == 'PUT' for r in self.portal.requests)), (2, 0, puts))

    def test_key_never_goes_to_the_storage(self):
        self.go(self.item('a', self.picture('a.png')))
        self.assertTrue(all(auth is None for verb, _, auth in self.portal.requests if verb == 'PUT'))

    def test_no_temporary_files_stay(self):
        self.go(self.item('a', self.picture('a.png')))
        work = self.dir/'home'/'arbeit'
        self.assertEqual([f for f in work.rglob('*') if f.is_file()] if work.exists() else [], [])

    def test_changed_picture_makes_a_revision(self):
        self.go(self.item('a', self.picture('a.png'), 'bild'))
        _, n = self.go(self.item('a', self.picture('a.png', (10, 200, 40)), 'bild'))
        self.assertEqual((n['revised'], len(self.portal.revs['a'])), (1, 2))

    def test_nearly_the_same_picture_stays(self):
        self.go(self.item('a', self.picture('a.png'), 'bild'))
        _, n = self.go(self.item('a', self.picture('a.png', (91, 30, 160)), 'bild'))
        self.assertEqual((n.get('revised', 0), len(self.last.kept), len(self.portal.revs['a'])), (0, 1, 1))
        _, n = self.go(self.item('a', self.picture('a.png', (92, 30, 160)), 'bild'), force=True)
        self.assertEqual(n['revised'], 1)

    def test_small_change_shows_where_the_owner_asked_for_one(self):
        self.go(self.item('a', self.picture('a.png'), 'bild'))
        self.portal.reviews.append({'id': 'r1', 'item': 'a', 'rev': 1, 'status': 'ueberarbeitung', 'text': 'heller', 'by': 'owner', 'spot': None, 'created_at': '2026-12-25T09:00:00.000Z'})
        _, n = self.go(self.item('a', self.picture('a.png', (91, 30, 160)), 'bild'))
        self.assertEqual(n['revised'], 1)

    def test_final_round_replaces_the_intermediate_picture(self):
        self.go(self.item('a', self.picture('a.png'), 'bild'))
        _, n = self.go(self.item('a', self.picture('a.png', (91, 30, 160)), 'bild', maturity='final'))
        self.assertEqual(n['revised'], 1)

    def test_small_new_detail_is_noticed(self):
        self.go(self.item('a', self.picture('a.png'), 'bild'))
        _, n = self.go(self.item('a', self.picture('a.png', spot=(255, 255, 255)), 'bild'))
        self.assertEqual(n['revised'], 1)

    def test_label_only_is_no_revision_but_text_is(self):
        self.go(self.item('a', body='eins'))
        _, n = self.go(self.item('a', body='eins', tags=['neu'], sort=5))
        self.assertEqual((n['updated'], n.get('revised', 0)), (1, 0))
        _, n = self.go(self.item('a', body='zwei', tags=['neu'], sort=5))
        self.assertEqual(n['revised'], 1)

    def test_interruption_goes_on_where_it_stopped(self):
        items = [self.item(f'i{n:02}', self.picture(f'{n}.png', (n*5, 90, 200-n*3))) for n in range(30)]
        self.settings.data['prozesse'] = 3
        commits = []
        real = self.portal.do_commit

        def once(body):
            commits.append(1)
            return real(body) if len(commits) == 1 else (400, {'error': 'kaputt', 'message': 'Absichtlich'})
        self.portal.do_commit = once
        with self.assertRaises(Stop):
            self.go(*items)
        first = len(self.portal.items)
        self.assertEqual(first, 24)
        self.portal.do_commit = real
        before = sum(r[0] == 'PUT' for r in self.portal.requests)
        _, n = self.go(*items)
        self.assertEqual((n['created'], n['unchanged'], len(self.portal.items)), (6, 24, 30))
        # The files of the interrupted batch had already arrived, they are not sent a second time.
        self.assertEqual(sum(r[0] == 'PUT' for r in self.portal.requests), before)

    def test_failed_upload_is_repeated(self):
        self.portal.faults += [('/ablage/', 503), ('/commit', 500), ('/plan', 502)]
        good, n = self.go(self.item('a', self.picture('a.png')))
        self.assertEqual((n['created'], len(self.portal.files)), (1, 3))
        self.assertTrue(any('Noch einmal' in x for x in self.lines))

    def test_refused_content_does_not_stop_the_others(self):
        good, n = self.go(self.item('a'), self.item('b', version='x'*99), self.item('c'))
        self.assertEqual((n['created'], sorted(self.portal.items)), (2, ['a', 'c']))
        self.assertIn('b:', self.last.errors[0])

    def test_broken_picture_is_named_and_left_out(self):
        bad = self.dir/'kaputt.png'
        bad.write_bytes(b'\x89PNG kein Bild')
        good, n = self.go(self.item('a', bad, 'bild'), self.item('b'))
        self.assertEqual((sorted(self.portal.items), len(self.last.bad)), (['b'], 1))

    def test_entry_gets_its_picture_later(self):
        """An entry whose picture cannot be read right now comes without it, and the next run adds it."""
        bad = self.dir/'a.png'
        bad.write_bytes(b'\x89PNG kein Bild')
        self.go(self.item('a', bad))
        self.assertEqual(self.portal.items['a']['files'], [])
        self.go(self.item('a', self.picture('a.png')))
        self.assertEqual(len(self.portal.items['a']['files']), 3)

    def test_entry_keeps_its_old_picture_when_the_new_one_is_broken(self):
        self.go(self.item('a', self.picture('a.png')))
        (self.dir/'a.png').write_bytes(b'\x89PNG kein Bild')
        self.go(self.item('a', self.dir/'a.png'))
        self.assertEqual((len(self.portal.items['a']['files']), len(self.portal.revs['a']), len(self.last.bad)), (3, 1, 1))

    def test_same_picture_after_a_failure_is_no_second_revision(self):
        p = self.picture('a.png')
        real, media.open_picture = media.open_picture, lambda path: (_ for _ in ()).throw(FileNotFoundError(path))
        try:
            self.go(self.item('a', p))
        finally:
            media.open_picture = real
        self.assertEqual(self.portal.items['a']['files'], [])
        _, n = self.go(self.item('a', p))
        self.assertEqual((n['updated'], len(self.portal.items['a']['files'])), (1, 3))

    def test_same_original_in_two_contents(self):
        p = self.picture('a.png')
        self.go(self.item('a', p), self.item('b', p))
        self.assertEqual((len(self.portal.items), len(self.portal.files)), (2, 3))

    def test_wrong_key(self):
        run = Run(self.settings, self.catalogue(self.item('a')), api.Portal(self.portal.address, 'falsch', waits=(), say=self.lines.append), None, self.lines.append)
        with self.assertRaises(api.Failed):
            run.go(run.jobs())
        self.assertFalse(self.portal.items)

    def test_no_open_connection(self):
        with self.assertRaises(Stop):
            api.Portal('http://example.org', 'x')

    def test_budget(self):
        p = self.picture('a.png')
        self.portal.extra = 650*MB
        self.assertFalse(self.go(self.item('a', p))[0])
        self.assertFalse(self.portal.files)
        self.assertTrue(self.go(self.item('a', p), agreed=True)[0])

    def test_hard_limit_holds_even_with_consent(self):
        self.portal.extra = 800*MB-1000
        with self.assertRaises(Stop):
            self.go(self.item('a', self.picture('a.png')), agreed=True)
        self.assertFalse(self.portal.files)
        self.assertFalse(self.portal.items)

    def test_replaced_revisions_make_room(self):
        self.go(self.item('a', self.picture('a.png')))
        first = {f['role']: f['path'] for f in self.portal.items['a']['files']}
        self.go(self.item('a', self.picture('a.png', colour=(10, 200, 30)), maturity='final'))
        self.assertEqual(len(self.portal.revs['a']), 2)
        self.portal.extra = 800*MB-sum(map(len, self.portal.files.values()))-1000
        done, _ = self.go(self.item('a', self.dir/'a.png', maturity='final'), self.item('b', self.picture('b.png', size=(500, 300))), agreed=True)
        self.assertTrue(done)
        self.assertNotIn(first['full'], self.portal.files)
        self.assertIn(first['view'], self.portal.files)
        self.assertTrue(all(f['path'] in self.portal.files for i in self.portal.items.values() for f in i['files']))
        self.assertEqual((self.last.slimmed, 'b' in self.portal.items), (1, True))
        self.assertTrue(any('Abgelöste Fassungen' in x for x in self.lines))

    def test_empty_portal_with_memory_is_noticed(self):
        self.go(self.item('a', self.picture('a.png')))
        self.portal.files.clear()
        with self.assertRaises(Stop):
            self.go(self.item('a', self.dir/'a.png'))

    def test_vanished_contents_are_hidden_only_on_request(self):
        self.go(self.item('a'), self.item('b'))
        self.go(self.item('a'))
        self.assertEqual((self.last.gone(), self.portal.removed), (['b'], set()))
        self.last.hide()
        self.assertEqual(self.portal.removed, {'b'})
        _, n = self.go(self.item('a'), self.item('b'))
        self.assertEqual((n['updated'], self.portal.removed), (1, set()))

    def test_original_is_not_changed(self):
        p = self.picture('a.png')
        before = (p.read_bytes(), p.stat().st_mtime_ns)
        self.go(self.item('a', p))
        self.assertEqual((p.read_bytes(), p.stat().st_mtime_ns), before)

    def test_packets_stay_small(self):
        items = [self.item(f'i{n}', body='x'*900_000) for n in range(7)]
        run = Run(self.settings, self.catalogue(*items), None)
        self.assertTrue(all(sum(len(j.item.body) for j in b) < 3_500_000 for b in batches(run.jobs())))

    def test_only_one_run(self):
        code = 'import sys; sys.path.insert(0, sys.argv[1])\nfrom nexus.state import Lock, Busy\ntry:\n    Lock(sys.argv[2]).__enter__(); print("frei")\nexcept Busy: print("besetzt")'
        ask = lambda: quiet.subprocess.run([sys.executable, '-c', code, str(HERE.parent), str(self.dir)], capture_output=True, text=True).stdout.strip()
        with Lock(self.dir):
            self.assertEqual(ask(), 'besetzt')
        self.assertEqual(ask(), 'frei')

    def test_feedback_files(self):
        self.portal.reviews += [{'id': 'r1', 'item': 'a', 'rev': 1, 'status': 'ueberarbeitung', 'text': 'Der Kopf ist zu groß.', 'by': 'owner', 'spot': {'x': .5, 'y': .25}, 'created_at': '2026-12-25T09:00:00.000Z'},
                                {'id': 'r2', 'item': 'b', 'rev': 1, 'status': None, 'text': 'Schön.', 'by': 'owner', 'spot': None, 'created_at': '2026-12-25T09:01:00.000Z'}]
        p, state = api.Portal(self.portal.address, fake.KEY), State(self.settings.home, 'x')
        _, new = feedback.fetch(p, self.settings, state)
        self.assertEqual(len(new), 2)
        text = (self.settings.home/'rueckmeldungen.md').read_text(encoding='utf-8')
        for part in ('Änderung verlangt (1)', 'Der Kopf ist zu groß.', '50 % von links, 25 % von oben', 'Kommentare (1)'):
            self.assertIn(part, text)
        self.assertEqual(len(json.loads((self.settings.home/'rueckmeldungen.json').read_text(encoding='utf-8'))['reviews']), 2)
        self.assertEqual(len(feedback.fetch(p, self.settings, state)[1]), 0)


class Pictures(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix='nxt-'))
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.converter = media.Converter(self.dir/'arbeit', NoWait(), '')

    def test_sizes(self):
        Image.effect_noise((3840, 2160), 60).convert('RGB').save(self.dir/'uhd.png')
        files, _ = self.converter.picture(self.dir/'uhd.png')
        by = {f['role']: f for f in files}
        self.assertEqual((by['full']['w'], by['full']['h']), (3840, 2160))
        self.assertLessEqual(by['full']['bytes'], 4*1000*1000*1.05)
        self.assertEqual((by['thumb']['w'], by['view']['w']), (480, 1600))

    def test_tables_are_joined(self):
        for n in (1, 2):
            (self.dir/f'{n}.csv').write_text(f'a;b\n{n};{n}\n', encoding='utf-8')
        files, _ = self.converter.table([self.dir/'1.csv', self.dir/'2.csv'])
        self.assertEqual((files[0]['role'], files[0]['type']), ('data', 'text/csv'))
        self.assertEqual((self.dir/'arbeit'/files[0]['path']).read_text(encoding='utf-8').split(), ['a;b', '1;1', '2;2'])

    def test_film(self):
        if not self.converter.ffmpeg:
            self.skipTest('ffmpeg fehlt')
        for n in range(30):
            Image.effect_noise((320, 180), 60).convert('RGB').save(self.dir/f'b_{n:04}.jpg')
        spec = {'frames': self.dir/'b_%04d.jpg', 'number': 0, 'count': 30, 'fps': 30}
        files, _ = self.converter.video({**spec, 'below': spec, 'words': ['alt', 'neu']})
        film = next(f for f in files if f['role'] == 'video')
        self.assertEqual((sorted(f['role'] for f in files), film['w'], film['h'], film['seconds'], film['audio']), (['poster', 'thumb', 'video'], 320, 360, 1.0, False))
        data = (self.dir/'arbeit'/film['path']).read_bytes()
        self.assertLess(data.index(b'moov'), data.index(b'mdat'))       # the index comes first, a phone can start at once

    def test_small_jpeg_is_passed_on_unchanged(self):
        Image.effect_noise((900, 500), 20).convert('RGB').save(self.dir/'a.jpg', quality=88)
        files, _ = self.converter.picture(self.dir/'a.jpg')
        full = next(f for f in files if f['role'] == 'full')
        self.assertEqual((self.dir/'arbeit'/full['path']).read_bytes(), (self.dir/'a.jpg').read_bytes())


class Measuring(unittest.TestCase):
    """The queue of the game locks a byte in every lane when somebody measures alone."""
    HOLD = """import msvcrt, sys
files = [open(sys.argv[1]+'/'+n, 'w+b') for n in sys.argv[2:]]
for f in files: msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
print('zu', flush=True); sys.stdin.readline()"""

    def hold(self, folder, names):
        p = quiet.subprocess.Popen([sys.executable, '-c', self.HOLD, folder, *names], stdin=-1, stdout=-1, text=True)
        self.assertEqual(p.stdout.readline().strip(), 'zu')
        return p

    def test_only_all_lanes_together_mean_a_measurement(self):
        with tempfile.TemporaryDirectory() as d:
            for names, expected in ((quiet.LANES[:4], False), (quiet.LANES, True)):
                p = self.hold(d, names)
                self.assertEqual(quiet.measuring(d), expected)
                p.communicate('\n')
            self.assertFalse(quiet.measuring(d))

    def test_a_conversion_stands_still_meanwhile(self):
        with tempfile.TemporaryDirectory() as d:
            p, ticks = self.hold(d, quiet.LANES), Path(d)/'takt.txt'
            work = 'import sys, time\nfor n in range(50):\n    open(sys.argv[1], "a").write("x"); time.sleep(.1)'
            done = []        # the python of an environment only starts another one, ffmpeg is a single process: so the real one is used here
            t = threading.Thread(target=lambda: done.append(quiet.Quiet(d, lambda *_: None).run([sys._base_executable, '-c', work, str(ticks)])))
            t.start()
            time.sleep(4)
            before = ticks.stat().st_size
            time.sleep(2)
            self.assertEqual(ticks.stat().st_size, before)
            self.assertLess(before, 50)
            p.communicate('\n')
            t.join(30)
            self.assertEqual((done[0][0], ticks.stat().st_size), (0, 50))


class Codes(unittest.TestCase):
    def test_qr(self):
        grid = qr.code('https://example.org/k/'+'a'*43)
        self.assertEqual(len(grid), len(grid[0]))
        self.assertEqual((len(grid)-17) % 4, 0)
        finder = [[1]*7, [1, 0, 0, 0, 0, 0, 1], [1, 0, 1, 1, 1, 0, 1], [1, 0, 1, 1, 1, 0, 1], [1, 0, 1, 1, 1, 0, 1], [1, 0, 0, 0, 0, 0, 1], [1]*7]
        n = len(grid)
        for y, x in ((0, 0), (0, n-7), (n-7, 0)):
            self.assertEqual([[int(bool(v)) for v in row[x:x+7]] for row in grid[y:y+7]], finder)


def project():
    """Settings of this PC when the project lies where it is expected."""
    folder = Path(tempfile.mkdtemp(prefix='nxt-'))
    s = config.Settings(folder)
    s.prepare()
    return s if any((r/'Docs').is_dir() for r in s.roots) else None


SETTINGS = project()


@unittest.skipUnless(SETTINGS, 'Projektordner fehlt')
class Versions(unittest.TestCase):
    """A new version is a few new pictures. Everything else keeps the picture and the number of the last finished one."""

    def test_unplayed_parts_keep_their_version(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)/'project-nexus'
            (root/'Docs').mkdir(parents=True)
            (root/'Unity/ProjectSettings').mkdir(parents=True)
            (root/'Unity/ProjectSettings/ProjectSettings.asset').write_text('  bundleVersion: 0.3.1\n', encoding='utf-8')
            long_ago = time.time()-600
            def play(base, part, picture, done=True):
                f = root/base/part
                f.mkdir(parents=True)
                Image.new('RGB', (8, 8)).save(f/picture)
                os.utime(f/picture, (long_ago, long_ago))
                if done:
                    (f/'report.txt').write_text('Project Nexus walkthrough\nUnity\n\n\n\npassed 1, failed 0, errors 0\n\nPASS  x   t=1,0\n', encoding='utf-8')
            for part, picture in (('opening', '07_flight.png'), ('modes', '02_menu_title.png'), ('look', '02_a.png')):
                play('Unity/Builds/Archiv-0.3.0/Shots', part, picture)
            play('Unity/Shots', 'opening', '08_flight.png')
            play('Unity/Shots', 'modes', '02_menu_title.png', done=False)
            settings = config.Settings(Path(t)/'portal')
            settings.roots = [root]
            c = catalog.Catalog(settings, config.Sources(settings, RULES), RULES, Guard(), lambda *_: None)
            have = {rel: c.edition(m) for rel, m in c.files['runde'].items() if isinstance(m, catalog.Media)}
            self.assertEqual(have.get('opening/08_flight.png'), '0.3.1')
            self.assertNotIn('opening/07_flight.png', have)
            self.assertEqual(have.get('modes/02_menu_title.png'), '0.3.0')
            self.assertEqual((c.report('modes').passed, sorted(c.reports['runde'])), (1, ['opening']))


class Preview(unittest.TestCase):
    def test_next_version_stands_apart_from_the_finished_one(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)/'project-nexus'
            (root/'Docs').mkdir(parents=True)
            (root/'Unity/ProjectSettings').mkdir(parents=True)
            (root/'Unity/ProjectSettings/ProjectSettings.asset').write_text('  bundleVersion: 0.4.0\n', encoding='utf-8')
            folder = root/'.pipeline/vorschau'
            folder.mkdir(parents=True)
            for name in ('tal.jpg', 'nicht_genannt.jpg', 'kampf.mp4'):
                Image.new('RGB', (8, 8)).save(folder/name, 'JPEG')
                os.utime(folder/name, (time.time()-600,)*2)
            (folder/'vorschau.json').write_text(json.dumps({'version': '0.4.0', 'eintraege': [{'id': 'harrenmark', 'gruppe': 'Welten', 'titel': 'Harrenmark', 'text': 'Zweite Welt.', 'offen': ['Wasserfall zu dünn'],
                'aufnahmen': [{'datei': 'tal.jpg', 'titel': 'Tal'}, {'datei': 'kampf.mp4', 'titel': 'Kampf'}, {'datei': 'weg.jpg', 'titel': 'Weg'}]}]}), encoding='utf-8')
            settings = config.Settings(Path(t)/'portal')
            settings.roots, settings.data['stand'] = [root], '0.3.2'
            c = catalog.Catalog(settings, config.Sources(settings, RULES), RULES, Guard(), lambda *_: None)
            self.assertEqual(c.version, '0.3.2')
            preview.build(c)
            self.assertEqual({i.id: (i.section, i.kind, i.version, i.maturity) for i in c.items.values()}, {
                'vorschau-harrenmark': ('vorschau', 'eintrag', '0.4.0', 'zwischenstand'), 'vorschau-tal': ('vorschau', 'bild', '0.4.0', 'zwischenstand'), 'vorschau-kampf-film': ('vorschau', 'video', '0.4.0', 'zwischenstand')})
            self.assertIn('Wasserfall', c.items['vorschau-harrenmark'].body)
            self.assertIn('weg.jpg', c.problems[0])


class Films(unittest.TestCase):
    def test_leftovers_of_a_longer_recording_stay_out(self):
        d = Path(tempfile.mkdtemp(prefix='nxt-'))
        self.addCleanup(shutil.rmtree, d, True)
        now = time.time()
        for n in range(340):
            (d/f'film_{n:04d}.jpg').write_bytes(b'x')
            os.utime(d/f'film_{n:04d}.jpg', (now+n/100, now+n/100) if n < 310 else (now-900, now-900))
        media = {f'film/film_{n:04d}.jpg': catalog.Media(d/f'film_{n:04d}.jpg', {'immer': False}, 'runde', f'film/film_{n:04d}.jpg', 'x') for n in range(340)}
        c = type('C', (), {'files': {'runde': media}, 'media': lambda self, s, rel: self.files[s][rel]})()
        self.assertEqual(films.single(c, 'runde', 'film')[1]['count'], 310)


class Content(unittest.TestCase):
    """The catalogue made from the real documents. The numbers are those that the documents name themselves."""

    @classmethod
    def setUpClass(cls):
        cls.c = catalog.build(SETTINGS, config.Sources(SETTINGS, RULES), RULES, Guard(), lambda *_: None)
        cls.items = cls.c.items

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SETTINGS.home, True)

    def ids(self, pattern):
        return [i for i in self.items if re.fullmatch(pattern, i) and self.items[i].kind == 'eintrag']

    def test_figures(self):
        """56 from the first round (families A to G), 32 new beings (H to P), as the catalogue says."""
        self.assertEqual((len(self.ids(r'figur-[a-g]\d+')), len(self.ids(r'figur-[h-p]\d+')), len(self.ids(r'familie-[a-p]'))), (56, 32, 14))
        text = self.c.document('CHARACTER_DIVERSITY_CATALOG.md')
        self.assertIn('Erste 56 Konzepte', text)
        self.assertIn('32 in 7 Familien', text)

    def test_every_figure_has_a_picture_and_facts(self):
        self.assertEqual([i for i in self.ids(r'figur-[a-p]\d+') if not self.items[i].media or not self.items[i].data.get('facts')], [])

    def test_pilots_and_entries(self):
        self.assertEqual(self.ids(r'pilot-[a-z]'), [f'pilot-{x}' for x in 'abcdefg'])
        self.assertEqual(len(self.ids(r'einstieg-\d')), 6)

    def test_worlds(self):
        """Eight worlds, twelve more universes, twelve regions of Valdrun, five common scenes."""
        self.assertEqual([len(self.ids(x+'-.*')) for x in ('welt', 'universum', 'region', 'szene')], [8, 12, 12, 5])
        self.assertIn('## Zwölf weitere Universen', self.c.document('WORLD_AND_REGION_CONCEPTS.md'))

    def test_contract(self):
        problems = []
        for i in self.items.values():
            problems += fake.check({**i.fields(), 'sha': '0'*16, 'files': []})
        self.assertEqual(problems, [])
        self.assertEqual(self.c.problems, [])

    def test_everything_says_something(self):
        self.assertEqual([i.id for i in self.items.values() if not (i.summary or '').strip()], [])

    def test_nothing_private(self):
        guard = Guard()
        for i in self.items.values():
            text = json.dumps(i.fields(), ensure_ascii=False)
            self.assertNotRegex(text, r'(?<![A-Za-z])[A-Z]:[\\/]{1,2}\w', i.id)
            self.assertEqual(guard.text(text.replace('\\n', '\n'), i.id), text.replace('\\n', '\n'), i.id)

    def test_labels_are_honest(self):
        for i in self.items.values():
            if i.version == self.c.version and (self.c.version not in self.c.settings['fertig'] or i.stage != 'implementiert'):
                self.assertEqual(i.maturity, 'zwischenstand', i.id)
            if i.origin == 'konzept':
                self.assertNotEqual((i.stage, i.maturity), ('implementiert', 'final'), i.id)
            if i.kind == 'build':
                self.assertIsNone(i.data.get('download'), i.id)

    def test_numbers_are_those_of_the_documents(self):
        """Frame times come from the runs that were alone on the PC, tests from the reports, and what is missing is said."""
        audit = self.c.document('CURRENT_STATE_AUDIT.md')
        first = self.items['vergleich-bildzeiten'].data['metrics'][0]
        self.assertIn(f'| Stadt | {first["before"]}'.replace('.', ',')+' /', audit)
        whole = re.search(r'(\d+) in 0\.2\.3, (\d+) in 0\.2\.4', audit)
        count = lambda id: sum(r['passed'] for r in self.items[id].data['rows'])
        self.assertEqual(count('pruefung-0.2.3'), int(whole[1]))
        self.assertTrue(count('pruefung-0.2.4') >= int(whole[2]) or f'{whole[2]} bestandenen' in self.items['pruefung-0.2.4'].body)

    def test_new_frame_times_compare_like_with_like(self):
        """Limits only at the level they are meant for, no comparison of parts that load other things in every version."""
        i = self.items.get('vergleich-bildzeiten-neu')
        if not i:
            self.skipTest('the present version has not been measured beside 0.2.4')
        self.assertFalse([m['name'] for m in i.data['metrics'] if m['name'].startswith('Atelier')])
        self.assertTrue(all(m['before'] and m['after'] for m in i.data['metrics']))
        for m in self.items[f'messung-bildzeiten-{self.c.version}'].data['metrics']:
            self.assertEqual(m['limit'] is not None, 'Stufe Hoch: Bildzeit, 9' in m['name'], m['name'])

    def test_no_android_build(self):
        self.assertFalse([i.id for i in self.items.values() if i.kind == 'build' and i.data.get('platform', '').lower() == 'android'])

    def test_other_games_stay_out(self):
        for i in self.items.values():
            self.assertNotRegex((i.title or '')+(i.summary or ''), r'(?i)loot launch|destroy all|abyssal', i.id)

    def test_parents_exist(self):
        self.assertEqual([i.id for i in self.items.values() if i.parent and i.parent not in self.items], [])

    def test_no_new_results_from_old_reports(self):
        for i in self.items.values():
            if i.kind == 'pruefung' and i.version == self.c.version:
                self.assertTrue(i.data.get('rows'))


if __name__ == '__main__':
    os.chdir(HERE.parent)
    unittest.main()
