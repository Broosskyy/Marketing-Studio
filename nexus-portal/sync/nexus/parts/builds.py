"""The versions as they lie on the PC, and the state of the start page."""
import json
import re
from pathlib import Path

from .. import md, media, reports
from ..catalog import facts
from . import quality


def umlauts(c, text):
    """The text file for testers is written without umlauts. A word gets them back when the documents know it, all others stay as they are."""
    known = dict(c.rules['woerter']['umlaute'])
    for f in sorted(c.docs.glob('*.md')):
        for w in re.findall(r'[A-Za-zÄÖÜäöüß]*[ÄÖÜäöüß][A-Za-zÄÖÜäöüß]*', md.read(f)):
            plain = w
            for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss'), ('Ä', 'Ae'), ('Ö', 'Oe'), ('Ü', 'Ue')):
                plain = plain.replace(a, b)
            known.setdefault(plain, w)
            known.setdefault(plain[:1].upper()+plain[1:], w[:1].upper()+w[1:])
    return re.sub(r'[A-Za-z]+', lambda m: known.get(m.group(0), m.group(0)), text)


def bullets(text, head):
    m = re.search(rf'^{head}[^\n]*\n((?:- .*\n?|  .*\n?)+)', text, re.M)
    return [re.sub(r'\s+', ' ', x).strip() for x in re.split(r'^- ', m.group(1), flags=re.M) if x.strip()] if m else []


def checksum(c, path):
    """SHA-256 of a big file, remembered next to the settings as long as the file stays the same."""
    beside = Path(str(path)+'.sha256')
    if beside.exists():
        m = re.match(r'\s*([0-9a-fA-F]{64})', beside.read_text(encoding='utf-8-sig', errors='replace'))
        if m:
            return m.group(1).lower()
    store = c.settings.home/'pruefsummen.json'
    known = json.loads(store.read_text(encoding='utf-8')) if store.exists() else {}
    s = path.stat()
    key = f'{path.name}|{s.st_size}|{int(s.st_mtime)}'
    if key not in known:
        known[key] = media.digest(path)
        if store.parent.is_dir():
            store.write_text(json.dumps(known, indent=1), encoding='utf-8')
    return known[key]


def size(folder):
    return sum(f.stat().st_size for f in folder.rglob('*') if f.is_file() and 'DoNotShip' not in str(f))


def tested(found):
    done = [r for r in found.values() if r.done]
    return f'{len(done)} Teile, {sum(r.passed for r in done)} bestanden, {sum(r.failed for r in done)} fehlgeschlagen, {sum(r.errors for r in done)} Fehler' if done else 'nicht geprüft'


def add(c, id, version, title, sort, summary, body, data, **more):
    c.add('build-'+id, 'builds', 'build', title, origin='text', version=version, sort=sort, summary=summary, body=body, tags=['Build', version], data={'version': version, 'download': None, **data}, **more)


def versions(c):
    home = c.sources.main/'Unity'/'Builds'
    audit = c.document('CURRENT_STATE_AUDIT.md')
    # ---- the present one, and the last finished one while the present one is still in progress
    kept = c.sources.previous if c.sources.previous not in ('0.2.4', '0.2.3') else None
    # everything finished before that and still in the archive, newest first
    more = [v for v in reversed(c.settings['fertig']) if v not in ('0.2', '0.2.3', '0.2.4', c.version, kept) and (home/f'Archiv-{v}'/'Windows').is_dir()]
    earlier = [(1.6+k/100, v, home/f'Archiv-{v}'/'Windows', reports.collect(home/f'Archiv-{v}'/'Shots', None, None)) for k, v in enumerate(more)]
    best = False                                    # one version is the recommended one, the newest finished with a ZIP
    for sort, version, folder, found in ((1, c.version, c.sources.build, c.reports.get('runde', {})), (1.5, kept, home/f'Archiv-{kept}'/'Windows', c.older.get('runde', {})), *earlier):
        if version is None:
            continue
        built = reports.built(folder)
        lies = c.media('filme', f'liesmich_{version}.txt')
        text = umlauts(c, lies.path.read_text(encoding='utf-8-sig')) if lies else ''
        ready = version in c.settings['fertig']
        zipped = home/f'NexusAscension-Test-{version}.zip'
        fresh = {p: r for p, r in found.items() if r.done and built and r.time >= built}
        if built:
            z = zipped if zipped.exists() else None
            add(c, version, version, f'Version {version}'+('' if ready else ' (Zwischenstand)'), sort, ('Fertige Testversion.' if ready else 'Noch in Arbeit, kein fertiges Paket zum Weitergeben.')+f' Jüngster Build vom {reports.clock(built)}.',
                '\n\n'.join(x for x in (f'**Geprüft auf diesem Build:** {tested(fresh)}. Teile, die seitdem nicht gelaufen sind, stehen in der Prüfung als „nicht getestet“.', 'Zum Herunterladen gibt es hier nichts: Das Spiel ist rund ein Gigabyte groß und passt nicht in den Speicher des Portals.', None if z else 'Ein ZIP für Tester gibt es von dieser Version noch nicht.', None if text else 'Eine Liste der Änderungen liegt nicht vor.') if x),
                {'platform': 'Windows', 'built_at': reports.iso(z.stat().st_mtime if z else built), 'bytes': z.stat().st_size if z else size(folder), 'sha256': checksum(c, z) if z else None, 'recommended': ready and bool(z) and not best, 'changes': bullets(text, 'NEU IN'), 'problems': bullets(text, 'SCHON BEKANNT')}, stage='implementiert', captured=reports.iso(built))
        best = best or ready and zipped.exists()
    # ---- 0.2.4
    z = home/'NexusAscension-Test-0.2.4.zip'
    if z.exists() and c.version != '0.2.4':
        s = z.stat()
        rows = md.table(md.section(audit, 'Korrekturpaket 0.2.4'), 'Änderung', 'Prüfung')
        open_ones = [f'{md.clean(r["Fund"])} ({md.clean(r["Folge"])})' for r in md.table(audit, 'Fund', 'Folge', 'Stand') if md.clean(r['Stand']).startswith('offen')]
        seen = [f'{md.clean(r["Deine Beobachtung"])}: {md.clean(r["Ergebnis"])}' for r in md.table(audit, 'Deine Beobachtung', 'Ergebnis')]
        add(c, '0.2.4', '0.2.4', 'Version 0.2.4 (Testversion)', 2, 'Die letzte vollständig geprüfte Testversion. Das ZIP liegt nur auf dem PC.', '\n\n'.join(x for x in (re.sub(r'^\s*##.*\n', '', md.section(audit, 'Ergebnis der Prüfungen auf 0.2.4')), 'Die Probleme dieser Version sind der Grund für die Überarbeitung in 0.3. Was davon heute besser ist, steht unter „Vergleiche“.') if x),
            {'platform': 'Windows', 'built_at': reports.iso(s.st_mtime), 'bytes': s.st_size, 'sha256': checksum(c, z), 'recommended': not best, 'changes': [md.clean(r['Änderung']) for r in rows], 'problems': seen+open_ones}, stage='implementiert', base='Docs/OverhaulV2', captured=reports.iso(s.st_mtime))
    # ---- 0.2.3
    old = home/'Archiv-0.2.3'/'Windows'
    if old.is_dir():
        when = (old/'NexusAscension.exe').stat().st_mtime
        manifest = home/'Windows-0.2.3.sha256'
        files = len([x for x in manifest.read_text(encoding='utf-8-sig', errors='replace').splitlines() if x.strip()]) if manifest.exists() else None
        add(c, '0.2.3', '0.2.3', 'Version 0.2.3 (Archiv)', 3, 'Aufgehobener Vergleichsstand. Als Ordner auf dem PC, ein ZIP gibt es davon nicht.', f'**Geprüft:** {tested(quality.old_reports(c))}.\n\nVon jeder der {files} Dateien gibt es eine Prüfsumme, für den Ordner im Ganzen keine.' if files else f'**Geprüft:** {tested(quality.old_reports(c))}.',
            {'platform': 'Windows', 'built_at': reports.iso(when), 'bytes': size(old), 'sha256': None, 'recommended': False}, stage='implementiert', captured=reports.iso(when))
    z = home/'NexusAscension-Test-0.2.zip'
    if z.exists():
        s = z.stat()
        add(c, '0.2', '0.2', 'Version 0.2 (erste Testversion)', 4, 'Das erste ZIP für Tester, nur auf dem PC.', 'Prüfberichte dieser Version sind nicht aufgehoben.', {'platform': 'Windows', 'built_at': reports.iso(s.st_mtime), 'bytes': s.st_size, 'sha256': checksum(c, z), 'recommended': False}, stage='implementiert', captured=reports.iso(s.st_mtime))


def android(c):
    text = c.document('ANDROID_BUILD_AND_MOBILE.md')
    apk = c.sources.project/'Unity'/'Builds'/'Android'/'NexusAscension.apk'
    if not text:
        return
    exists = apk.exists()
    c.add('build-android', 'builds', 'eintrag' if not exists else 'build', 'Android: noch keine APK' if not exists else 'Android: APK auf dem PC', media=c.find('runde', r'touch/\d+_foot_suit\.png'), origin='text', stage='vorbereitet', version=c.version, sort=9, tags=['Android'],
          summary='Es gibt keine APK, und nichts lief bisher auf einem Handy. Vorbereitet sind Einstellungen, Bedienung mit den Fingern und der Bauweg.' if not exists else 'Eine APK liegt auf dem PC. Ob sie auf einem Handy läuft, ist hier nicht belegt.',
          body='\n\n'.join(x for x in ('Die Bilder unten zeigen das Spiel auf dem PC im Format eines Handys, mit simulierten Fingern.', '## Stand\n\n'+md.section(text, 'Stand'), '## Was du tun musst\n\n'+md.section(text, 'Was der Besitzer tun muss').split('Danach baut dieser Befehl')[0]) if x), base='Docs/OverhaulV2',
          captured=reports.iso(c.changed(c.docs/'ANDROID_BUILD_AND_MOBILE.md')), data={'facts': facts(('APK', 'vorhanden' if exists else 'gibt es nicht'), ('Auf einem Handy getestet', 'nein')), 'family': 'Android'})


ITEMS = {'Bewegung': 'vergleich-bewegung', 'Griffe': 'waffen-haltung', 'Licht': 'vergleich-licht', 'Kamera': 'vergleich-kamera', 'Texte': None, 'Abschluss': None}
CHOICES = {2: 'dokument-multiverse-lore-and-cosmology', 3: 'dokument-nexus-art-direction', 4: 'dokument-world-and-dimension-architecture', 5: 'figuren-konzepte', 6: 'welten-konzepte', 7: 'einstieg-empfehlung', 1: 'build-android'}


def board(c):
    """What the start page says. Everything is read from the plan, the decisions and the last test round."""
    road, master = c.document('IMPLEMENTATION_ROADMAP.md'), c.document('MASTERPLAN.md')
    built = reports.built(c.sources.build)
    found = {p: r for p, r in c.reports.get('runde', {}).items() if r.done and built and r.time >= built}
    start = next((s for s in (f'Version {c.version}', 'Phase 1') if md.section(road, s)), 'Phase 1')
    head = next((md.clean(t) for t, _ in md.sections(road, 2) if md.clean(t).startswith(start)), start)
    good = [p for p in quality.ORDER if p in found and found[p].result == 'bestanden']
    bad = [p for p in quality.ORDER if p in found and found[p].result == 'fehlgeschlagen']
    ready = c.version in c.settings['fertig']
    c.board.update(version=c.version, phase={'name': head, 'text': f'Prüfteile auf dem jüngsten Build: {len(good)} bestanden, {len(bad)} mit Fehlern, {len(quality.ORDER)-len(good)-len(bad)} noch nicht gelaufen.'})
    c.board['summary'] = (f'Version {c.version} ist die aktuelle Testversion.' if ready else f'Version {c.version} ist ein Zwischenstand und noch nicht freigegeben.')+' '+c.board['phase']['text']
    c.board['running'] = [] if ready else [{'title': md.clean(r['Paket']), 'text': 'Fertig, wenn: '+md.clean(r['Fertig, wenn'])+'.', 'item': ITEMS.get(re.split(r'[, ]', md.clean(r['Paket']))[0])} for r in md.table(md.section(road, start), 'Paket', 'Fertig, wenn')]
    done = [{'title': 'Pilot '+md.clean(r['Pilot']), 'text': 'Ergebnis: '+md.clean(r['Ergebnis']).rstrip('.')+'.', 'item': 'pilot-'+md.clean(r['Pilot'])[0].lower()} for r in md.table(road, 'Pilot', 'Folge für den Plan')]
    for v in (c.sources.previous, c.version if ready else None):
        if v and v != '0.2.4':
            done.insert(0, {'title': f'Version {v}', 'text': 'Testversion gebaut und geprüft.', 'item': f'build-{v}'})
    c.board['done'] = done+[{'title': 'Version 0.2.4', 'text': 'Testversion gebaut und geprüft.', 'item': 'build-0.2.4'}]
    c.board['open'] = [{'title': 'Deine Entscheidung: '+re.sub(r'\s*\[.*', '', md.clean(r['Entscheidung'])), 'text': f'Empfehlung: {md.clean(r["Meine Empfehlung"])}. Wann: {md.clean(r["Wann"])}.', 'item': CHOICES.get(int(md.number(r['Nr.']) or 0))} for r in md.table(master, 'Nr.', 'Entscheidung', 'Meine Empfehlung')]
    c.board['problems'] = [{'title': f'{quality.NAMES[p]}: {found[p].failed+found[p].errors} von {found[p].passed+found[p].failed+found[p].errors} Prüfungen fehlgeschlagen', 'text': 'Auf dem jüngsten Build.', 'item': f'pruefung-{c.version}'} for p in bad]


def build(c):
    versions(c)
    android(c)
    board(c)
    for part in ('running', 'done', 'open', 'problems'):
        for x in c.board[part]:
            if x.get('item') not in c.items:
                x['item'] = None


__all__ = ['build']
