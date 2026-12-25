"""Tests per part, measured values of the versions, tables with raw values, open problems. A report from before a build is never called a result of that build."""
import re
import statistics

from .. import md, reports
from . import weapons

GROUPS = {'Orte und Welt': 'opening city districts zones look show', 'Kampagne': 'chapter2 chapter3 chapter4 chapter5 chapter6 sidequests replay campaign', 'Kampf und Kräfte': 'arms moves powers troops postmaster mortal blows edges signs faults',
          'Bewegung und Körper': 'gait stride strips bodies bursts reel', 'Waffenhaltung': 'grips_juno grips_halcyon grips_basalt holds hands', 'Licht und Bild': 'light views sight moods fields uhd', 'Kamera und Steuerung': 'camera camerarooms camerafights cameraviews controls pad',
          'Freies Spiel, Menüs, Texte, Ton': 'play modes menus person texts sound film', 'Bedienung am Handy, auf dem PC nachgestellt': 'touch touchmenu touchnet phones', 'Online auf einem Rechner': 'online', 'Piloten': 'pilota pilotb realms matter matterbench pilote pilotf pilotg farout'}
NAMES = {'opening': 'Eröffnung', 'city': 'Stadt', 'districts': 'Viertel und Räume', 'zones': 'Übergänge des Lichts an Türen', 'look': 'Himmel, Wetter, Effekte', 'show': 'Atelier', 'chapter2': 'Kapitel 2', 'chapter3': 'Kapitel 3', 'chapter4': 'Kapitel 4', 'chapter5': 'Kapitel 5', 'chapter6': 'Kapitel 6',
         'sidequests': 'Nebengeschichten', 'replay': 'Kapitel wiederholen', 'campaign': 'Kampagne am Stück', 'arms': 'Waffen, Anzüge, Fahrzeuge', 'moves': 'Klettern, Wandlauf, Greifhaken', 'powers': 'Kräfte', 'troops': 'Trupps', 'postmaster': 'Postmeister', 'mortal': 'Verwundbar spielen', 'blows': 'Trefferwirkung',
         'edges': 'Nahkampf trifft mit der Klinge', 'signs': 'Ankündigung von Angriffen', 'faults': 'Fehlersuche im Kampf', 'gait': 'Gang und Fußrutschen', 'stride': 'Schritte aller Körper', 'strips': 'Bildstreifen', 'bodies': 'Fremde Körper', 'bursts': 'Explosionen unterscheidbar', 'reel': 'Film der Bewegungen', 'film': 'Film mit Ton', 'grips': 'Griffe aller Körper', 'grips_juno': 'Griffe: Juno', 'grips_halcyon': 'Griffe: HALCYON', 'grips_basalt': 'Griffe: BASALT', 'holds': 'Griffe der Gegner',
         'hands': 'Hände online und beim Postmeister', 'light': 'Helligkeit', 'views': 'Weitere Blickpunkte', 'sight': 'Gegner sichtbar', 'moods': 'Lichtstimmungen', 'fields': 'Grafikstufen wirken', 'uhd': '4K-Aufnahmen', 'camera': 'Kamera an Wänden und Ecken', 'camerarooms': 'Kamera in Räumen', 'camerafights': 'Kamera im Kampf', 'cameraviews': 'Kamera je Lage und Größe',
         'controls': 'Steuerung', 'pad': 'Menüs mit Controller', 'play': 'Freies Spiel', 'modes': 'Spielarten', 'menus': 'Menüs', 'person': 'Charaktereditor', 'texts': 'Texte in beiden Sprachen', 'sound': 'Klang', 'touch': 'Bedienung mit den Fingern', 'touchmenu': 'Menüs mit den Fingern', 'touchnet': 'Online mit den Fingern', 'phones': 'Grafikstufen für Handys',
         'online': 'Online', 'pilota': 'Pilot A', 'pilotb': 'Pilot B', 'realms': 'Pilot C: Weltwechsel', 'matter': 'Pilot D: Materie', 'matterbench': 'Pilot D: Kosten', 'pilote': 'Pilot E', 'pilotf': 'Pilot F', 'pilotg': 'Pilot G', 'farout': 'Pilot G: weit vom Nullpunkt'}
MEASURING = ('gait', 'grips', 'reel', 'light')           # parts that measure and hardly check anything, the documents count them apart
TIMED = [('city', 'Stadt'), ('districts', 'Viertel'), ('opening', 'Eröffnung')]
TABLES = [('harmonie.csv', 'Pilot E: heben sich die Figuren vom Hintergrund ab?', 'e', 'Neun Figuren in drei Bildsprachen, je bei Mittag, Dämmerung und Nacht.'), ('weltwechsel.csv', 'Pilot C: Dauer der Weltwechsel', 'c', 'Zeit vom Betreten eines Tors bis zur anderen Welt, längste Bilder davor und danach.'),
          ('techniken.csv', 'Pilot D: Vergleich der Techniken für zerstörbare Dinge', 'd', 'Rechenzeit, Speicher und Datenmenge je Technik.'), ('viele_kloetze.csv', 'Pilot D: viele Klötze auf einmal', 'd', 'Rechenzeit bei bis zu 100.000 Klötzen.'), ('nachladen.csv', 'Pilot D: Gelände beim schnellen Flug nachladen', 'd', 'Wie schnell das Gelände bei verschiedenem Tempo fertig wird.'),
          ('simulation.csv', 'Pilot D: Kosten einer Simulation', 'd', 'Rechenzeit für Wärme und Einschläge in Zellen.'), ('abstand_nullpunkt.csv', 'Pilot G: Genauigkeit weit weg vom Nullpunkt', 'g', 'Was mit Bewegung, Stapeln und Bild passiert, je weiter man sich entfernt.'),
          ('leselast_eroeffnung_de.csv', 'Eröffnung: wie viel es zu lesen gibt', None, 'Wörter auf dem Bildschirm, Sekunde für Sekunde, in der heutigen Eröffnung.')]


def old_reports(c):
    return reports.collect(c.sources.folder('alt023'))


def number(x, digits=1):
    return f'{x:.{digits}f}'.replace('.', ',')


def row(part, r):
    return {'part': NAMES.get(part, part), 'passed': r.passed, 'failed': r.failed, 'errors': r.errors, 'result': r.result}


def wrong(found):
    """Failed checks in the words of the test robot."""
    lines = [f'- **{NAMES.get(p, p)}:** {x}' for p, r in found.items() for x in r.bad]
    return '## Was fehlgeschlagen ist\n\nIm Wortlaut des Prüfprogramms, das auf Englisch schreibt.\n\n'+'\n'.join(lines) if lines else ''


ORDER = [p for parts in GROUPS.values() for p in parts.split()]


def sorted_parts(found):
    return dict(sorted(found.items(), key=lambda x: (ORDER.index(x[0]) if x[0] in ORDER else 999, x[0])))


def archived(c, version, found, note, sort):
    found = sorted_parts({p: r for p, r in found.items() if r.done})
    if not found:
        return
    s = [sum(getattr(r, k) for r in found.values()) for k in ('passed', 'failed', 'errors')]
    c.add(f'pruefung-{version}', 'qualitaet', 'pruefung', f'Prüfungen der Version {version}', origin='messung', stage='implementiert', version=version, sort=sort, captured=reports.iso(max(r.time for r in found.values())), tags=['Prüfung', version],
          summary=f'{len(found)} Teile, {s[0]} Prüfungen bestanden, {s[1]} fehlgeschlagen, {s[2]} Fehler.', body='\n\n'.join(x for x in (note, 'Bestanden heißt: Die Technik hält. Ob es Spaß macht oder gut aussieht, sagt keine dieser Prüfungen.', wrong(found)) if x),
          data={'rows': [row(p, r) for p, r in found.items()], 'build': version})


def current(c):
    """Results of the last build, and apart from them what ran before it."""
    built = reports.built(c.sources.build)
    found = c.reports.get('runde', {})
    after = c.window('runde')[1] or 0
    fresh = sorted_parts({p: r for p, r in found.items() if r.done and built and r.time >= built})
    older = sorted_parts({p: r for p, r in found.items() if r.done and p not in fresh and r.time >= after})
    if not built:
        return None, fresh
    name = f'{c.version}, gebaut am {reports.clock(built)}'
    rows = [row(p, fresh[p]) if p in fresh else {'part': NAMES[p], 'passed': 0, 'failed': 0, 'errors': 0, 'result': 'nicht_getestet'} for p in ORDER]
    rows += [row(p, r) for p, r in fresh.items() if p not in ORDER]
    s = [sum(getattr(r, k) for r in fresh.values()) for k in ('passed', 'failed', 'errors')]
    c.add(f'pruefung-{c.version}', 'qualitaet', 'pruefung', f'Prüfungen der Version {c.version}, jüngster Build', origin='messung', stage='implementiert', version=c.version, sort=1, captured=reports.iso(max([r.time for r in fresh.values()] or [built])), tags=['Prüfung', c.version],
          summary=f'{len(fresh)} von {len(rows)} Teilen auf diesem Build gelaufen: {s[0]} Prüfungen bestanden, {s[1]} fehlgeschlagen, {s[2]} Fehler. Die übrigen Teile fehlen noch.' if len(fresh) < len(rows) else f'Alle {len(rows)} Teile gelaufen: {s[0]} Prüfungen bestanden, {s[1]} fehlgeschlagen, {s[2]} Fehler.',
          body='\n\n'.join(x for x in (f'Build vom {reports.clock(built)}. „Nicht getestet“ heißt: Dieser Teil ist seit diesem Build nicht gelaufen. Ergebnisse von früheren Builds stehen getrennt davon unter „Frühere Läufe“.', 'Bestanden heißt: Die Technik hält. Ob es Spaß macht oder gut aussieht, sagt keine dieser Prüfungen.', wrong(fresh)) if x),
          data={'rows': rows, 'build': name})
    if older:
        s = [sum(getattr(r, k) for r in older.values()) for k in ('passed', 'failed', 'errors')]
        c.add(f'pruefung-{c.version}-frueher', 'qualitaet', 'pruefung', f'Frühere Läufe auf dem Weg zu {c.version}', origin='messung', stage='implementiert', version=f'{c.version}, frühere Builds', maturity='zwischenstand', sort=2, captured=reports.iso(max(r.time for r in older.values())), tags=['Prüfung', c.version],
              summary=f'{len(older)} Teile auf verschiedenen älteren Builds: {s[0]} bestanden, {s[1]} fehlgeschlagen, {s[2]} Fehler. Kein Ergebnis des jüngsten Builds.',
              body='\n\n'.join(x for x in ('Jeder Teil lief zuletzt vor dem jüngsten Build, zum Teil auf Builds einzelner Arbeitsgebiete. Die Zahlen zeigen, was damals galt, und ersetzen keine Prüfung des heutigen Stands.', '| Teil | Gelaufen am |\n|---|---|\n'+'\n'.join(f'| {NAMES.get(p, p)} | {reports.clock(r.time)} |' for p, r in older.items()), wrong(older)) if x),
              data={'rows': [row(p, r) for p, r in older.items()], 'build': f'verschiedene vor dem {reports.clock(built)}'})
    return built, fresh


# ---- measured values

def alone(c, version=None):
    """Rows of the frame time tables that were measured with nothing else running, for the present version or another one."""
    out, files = [], []
    for rel, m in c.files.get('bildzeiten', {}).items():
        if hasattr(m, 'path'):
            mine = [dict(r, file=m.path.name) for r in reports.rows(m.path) if (version or c.version) in (r.get('build') or '')]
            if mine:
                out += mine
                files.append(m)
    return out, files


def timing_state(c):
    rows, _ = alone(c)
    return 'einzeln gemessen, siehe Messwerte.' if rows else 'noch nicht gemessen. Die Zeiten aus den Prüfläufen zählen nicht, weil nebenher andere Programme gerechnet haben.'


AUDIT = 'CURRENT_STATE_AUDIT.md'


def frame_times(c):
    """{version: {part: (middle, 95 %, 99 %)}} from the table of the audit. The reports in the archives are no source for this: some of those runs shared the PC with others."""
    out = {}
    for r in md.table(c.document(AUDIT), 'Teil', '0.2.3', '0.2.4'):
        for head, cell in r.items():
            m, v = re.match(r'\d+(?:\.\d+)+', head), re.findall(r'\d+(?:,\d+)?', cell)
            part = next((p for p, name in TIMED if name == md.clean(r['Teil'])), None)
            if m and part and len(v) == 3:
                out.setdefault(m[0], {})[part] = tuple(float(x.replace(',', '.')) for x in v)
    return out


def timing(c, version, found, sort):
    metrics, known = [], frame_times(c).get(version, {})
    for part, name in TIMED:
        if part not in known:
            continue
        r, source = found.get(part), f'Docs/OverhaulV2/{AUDIT}'
        for k, (word, limit) in enumerate((('Mitte', None), ('95 %', 16.7), ('99 %', 25))):
            metrics.append({'name': f'{name}: Bildzeit, {word}', 'value': known[part][k], 'unit': 'ms', 'better': 'low', 'limit': limit, 'source': source})
        if not r or tuple(r.frames or ()) != known[part]:       # another run than the one in the table
            continue
        source = f'Bericht des Teils {part}, Version {version}'
        if r.threads:
            metrics.append({'name': f'{name}: Hauptprozess', 'value': r.threads[0], 'unit': 'ms', 'better': 'low', 'limit': None, 'source': source})
            metrics.append({'name': f'{name}: Grafikkarte', 'value': r.threads[1], 'unit': 'ms', 'better': 'low', 'limit': None, 'source': source})
        if r.memory:
            metrics.append({'name': f'{name}: Arbeitsspeicher', 'value': r.memory, 'unit': 'MiB', 'better': 'low', 'limit': None, 'source': source})
    if metrics:
        c.add(f'messung-bildzeiten-{version}', 'qualitaet', 'messung', f'Bildzeiten der Version {version}', origin='messung', stage='implementiert', version=version, sort=sort, captured=reports.iso(c.changed(c.docs/AUDIT)), tags=['Leistung', version], data={'metrics': metrics, 'build': version},
              summary='16,7 ms je Bild sind 60 Bilder je Sekunde.', body='Gemessen auf einem PC mit RTX 5060 in 1920 × 1080, Stufe Ultra, einzeln gespielt. Das Ziel „95 % unter 16,7 ms, 99 % unter 25 ms“ aus der [Qualitätssicherung](QUALITY_GATES.md) gilt für die niedrigere Stufe High. Auf anderen PCs ist nichts gemessen.', base='Docs/OverhaulV2')


LEVELS = {'Very low': 'Sehr niedrig', 'Low': 'Niedrig', 'Medium': 'Mittel', 'High': 'Hoch', 'Ultra': 'Ultra', 'Extreme': 'Extrem', 'Cinematic': 'Kino'}
GOAL = 'High'                                            # the level the limits of QUALITY_GATES.md are meant for


def timed_groups(rows):
    """{(part, level): runs}. Measured in several rounds: the round with the most runs counts, they are never mixed."""
    rounds, groups = {}, {}
    for r in rows:
        rounds.setdefault((r['part'], r.get('quality') or r.get('level'), r['file']), []).append(r)
    for (part, level, _), runs in rounds.items():
        if len(runs) > len(groups.get((part, level), ())):
            groups[part, level] = runs
    return groups


def origin(runs):
    return f'{runs[0]["file"]}, {len(runs)} {"Lauf" if len(runs) == 1 else "Läufe"}'


def middle(runs, column):
    v = [x for x in (reports.value(r, column) for r in runs) if x is not None]
    return round(statistics.median(v), 1) if v else None


def timing_now(c):
    rows, files = alone(c)
    groups = timed_groups(rows)
    metrics, names = [], dict(TIMED)
    several = len({q for _, q in groups}) > 1
    for (part, level), runs in groups.items():
        name = names.get(part, NAMES.get(part, part))+(f', Stufe {LEVELS.get(level, level)}' if several else '')
        for column, word, unit, limit in (('median ms', 'Bildzeit, Mitte', 'ms', None), ('p95 ms', 'Bildzeit, 95 %', 'ms', 16.7), ('p99 ms', 'Bildzeit, 99 %', 'ms', 25), ('main thread ms', 'Hauptprozess', 'ms', None), ('graphics card ms', 'Grafikkarte', 'ms', None), ('memory MiB', 'Arbeitsspeicher', 'MiB', None)):
            v = middle(runs, column)
            if v is not None:
                metrics.append({'name': f'{name}: {word}', 'value': v, 'unit': unit, 'better': 'low', 'limit': limit if level == GOAL else None, 'source': origin(runs)})
    c.add(f'messung-bildzeiten-{c.version}', 'qualitaet', 'messung', f'Bildzeiten der Version {c.version}', origin='messung', stage='implementiert' if metrics else 'geplant', version=c.version, sort=10, captured=reports.iso(max(m.time for m in files)) if files else None, tags=['Leistung', c.version], table=files[0] if files else None,
          summary='Einzeln gemessen, bei mehreren Läufen ist der mittlere gezeigt.' if metrics else 'Noch nicht gemessen.', body='Gemessen, während nichts anderes lief, auf einem PC mit RTX 5060 in 1920 × 1080. Wie oft ein Teil lief, steht bei der Quelle. Das Ziel „95 % unter 16,7 ms, 99 % unter 25 ms“ gilt für die Stufe Hoch.' if metrics else f'Version {c.version}: '+timing_state(c), data={'metrics': metrics, 'build': c.version})


def values(c):
    """Few values that every version has, so that a line over the versions can be drawn."""
    def one(id, title, version, metrics, table, sort, text, stage='implementiert'):
        if metrics and table:
            c.add(id, 'qualitaet', 'messung', title, origin='messung', stage=stage, version=version, sort=sort, captured=c.changed(table.path) if table.source != 'runde' else table.time, table=table, tags=['Messwerte', version], summary=text, data={'metrics': metrics, 'build': version})

    for version, m, sort in (('0.2.3', c.media('messwerte', 'gait_vorher.csv'), 22), (c.version, c.media('runde', 'gait/gait.csv'), 11)):
        if m:
            g = reports.gait(m.path)
            shown = {now if version == c.version else was for was, now, _ in reports.GAIT}
            one(f'messung-fussrutschen-{version}', f'Fußrutschen der Version {version}', version, [{'name': f'Fuß rutscht, schlechteste Bewegung, {name}', 'value': max(v for (b, k), v in g.items() if b == body and k in shown and v is not None), 'unit': '% des Tempos', 'better': 'low', 'limit': 8, 'source': m.shown}
                for body, name in (('juno', 'Juno'), ('halcyon', 'HALCYON'), ('basalt', 'BASALT')) if any(b == body and k in shown for b, k in g)], m, sort, 'Schlechtester von neun Werten je Körper, mit derselben Formel gerechnet. Alle Bewegungen einzeln stehen im Vergleich.')
    old, new, source, before = weapons.tables(c)
    for version, table, m, column, sort in (('0.2.4', old, before, 2, 23), (c.version, new, source, 3, 12)):
        if table and m:
            one(f'messung-waffenhaltung-{version}', f'Waffenhaltung der Version {version}', version, [{'name': f'{g[0]}, beim Zielen, schlechtester Wert', 'value': reports.worst(table, g[column], weapons.aiming), 'unit': g[1], 'better': 'low', 'limit': g[4], 'source': m.shown} for g in reports.GRIP], m, sort,
                'Schlechtester Fall über alle Waffen und drei Körper beim Zielen.')
    for version, m, sort in (('0.2.3', c.media('messwerte', 'light_vorher.csv'), 25), ('0.2.4', c.media('messwerte', 'light_nachher_0.2.4.csv'), 24), (c.version, c.media('runde', 'light/light.csv'), 13)):
        if m:
            low, black, n = reports.dark(reports.light(m.path))
            one(f'messung-licht-{version}', f'Helligkeit der Version {version}', version, [{'name': 'Ansichten mit mittlerer Helligkeit unter 40', 'value': low, 'unit': f'von {n}', 'better': 'low', 'limit': None, 'source': m.shown}, {'name': 'Ansichten, die zu mehr als 30 % fast schwarz sind', 'value': black, 'unit': f'von {n}', 'better': 'low', 'limit': None, 'source': m.shown}], m, sort,
                f'{n} Ansichten: feste Orte zu fünf Uhrzeiten, dieselben Kameras in jeder Version.')


def tables(c):
    """Raw values of the pilots and of the opening as files, with the rows readable when there are few."""
    for n, (name, title, pilot, text) in enumerate(TABLES):
        m = c.media('messwerte', name)
        if not m:
            continue
        lines = m.path.read_text(encoding='utf-8-sig').splitlines()
        rows = reports.rows(m.path)
        remark = 'Gemessen, während nebenher andere Arbeit lief. In Ruhe wären die Zeiten kürzer.' if lines and 'under load' in lines[0] else ''
        body = [f'Datei: `{m.shown}`, {len(rows)} Zeilen. Die Spaltennamen sind englisch.', remark]
        if rows and len(rows) <= 16:
            head = [h for h in rows[0] if h]
            body.append('| '+' | '.join(head)+' |\n|'+'---|'*len(head)+'\n'+'\n'.join('| '+' | '.join((r.get(h) or '–').replace('|', '/') for h in head)+' |' for r in rows))
        c.add('tabelle-'+md.slug(name[:-4]), 'qualitaet', 'messung', title, origin='messung', stage='teilweise' if pilot else 'implementiert', version=c.version if pilot else '0.2.3', sort=60+n, captured=c.changed(m.path), parent=f'pilot-{pilot}' if pilot else 'einstieg-heute', summary=text, body='\n\n'.join(x for x in body if x), table=m, tags=['Messwerte'])


# ---- open problems

def problems(c):
    text = c.document('CORE_GAMEPLAY_QUALITY.md')
    when = reports.iso(c.changed(c.docs/'CORE_GAMEPLAY_QUALITY.md')) if text else None
    points = re.findall(r'^- \*\*(.+?):?\*\*:?\s*(.*)$', md.section(md.section(text, 'Kamera'), 'Offen', 3), re.M)
    for n, (title, what) in enumerate(points):
        c.add('problem-kamera-'+md.slug(title)[:60], 'qualitaet', 'problem', 'Kamera: '+md.clean(title).rstrip(':'), origin='text', stage='implementiert', version=c.version, sort=40+n, captured=when, summary=md.clean(what), parent='vergleich-kamera', tags=['Offen'], data={'state': 'offen'})
    m = re.search(r'^\*\*Offen:\*\*\s*(.*)$', md.section(text, 'Steuerung'), re.M)
    if m:
        c.add('problem-steuerung', 'qualitaet', 'problem', 'Steuerung: kleine Abweichung bei 30 Bildern je Sekunde', origin='text', stage='implementiert', version=c.version, sort=50, captured=when, summary=md.clean(m.group(1)), parent='vergleich-steuerung', tags=['Offen'], data={'state': 'offen'})
    table = md.section(text, 'Die wichtigsten Qualitätsprobleme')
    if table:
        c.add('qualitaet-ausgangslage', 'qualitaet', 'eintrag', 'Womit Phase 1 angefangen hat', origin='text', stage='implementiert', version='0.2.3', maturity='final', sort=70, captured=when, summary=f'Die {len(md.table(table, "Rang", "Problem"))} größten Qualitätsprobleme vor der Überarbeitung, nach Wirkung geordnet.', base='Docs/OverhaulV2', body=table+'\n\nDie Nachweise in dieser Tabelle stammen von vor der Überarbeitung. Was heute gemessen wird, steht unter „Vergleiche“ und bei den Messwerten.', tags=['Ausgangslage'])
    audit = c.document('CURRENT_STATE_AUDIT.md')
    seen = md.section(audit, 'Deine Beobachtungen')
    if seen:
        c.add('qualitaet-beobachtungen', 'qualitaet', 'eintrag', 'Deine Beobachtungen, nachgeprüft', origin='text', stage='implementiert', version='0.2.3', maturity='final', sort=71, captured=reports.iso(c.changed(c.docs/'CURRENT_STATE_AUDIT.md')), summary=f'{len(md.table(seen, "Deine Beobachtung"))} Beobachtungen aus deinem ersten Spielen und was die Messung dazu sagt.', base='Docs/OverhaulV2', body=seen, tags=['Ausgangslage'])


def build(c):
    current(c)
    note = 'Stand vom Tag der Version, gelaufen auf einem einzigen Build.'
    if c.sources.previous not in (None, '0.2.4', '0.2.3'):
        archived(c, c.sources.previous, c.older.get('runde', {}), note, 3)
    archived(c, '0.2.4', c.reports.get('alt024', {}), note+rerun(c), 4)
    archived(c, '0.2.3', old_reports(c), note, 5)
    timing_now(c)
    timing(c, '0.2.4', c.reports.get('alt024', {}), 20)
    timing(c, '0.2.3', old_reports(c), 21)
    values(c)
    tables(c)
    problems(c)


def rerun(c):
    """The folder of 0.2.4 is also used for later runs. Parts that were played again are missing here, and the document says how many there were."""
    text = c.document(AUDIT)
    m = re.search(r'\| (\d+) Spielteile \| (\d+) Prüfungen bestanden, (\d+) fehlgeschlagen', text)
    kept = {p: r for p, r in c.reports.get('alt024', {}).items() if r.done and p not in MEASURING}
    more = re.search(r'^`gait`, .*$', text, re.M)
    out = '' if not more else ' '+more[0]
    if m and int(m[1]) > len(kept):
        out += f'\n\nVollständig waren es {m[1]} Spielteile mit {m[2]} bestandenen und {m[3]} fehlgeschlagenen Prüfungen. {int(m[1])-len(kept)} davon wurden später noch einmal gespielt, ihre alten Berichte gibt es nicht mehr. In der Tabelle stehen die {len(kept)} erhaltenen und die Messteile.'
    return out


__all__ = ['build']
