"""Before and after: movement, light, camera, controls, reloading, frame times, and pairs of pictures of the same places."""
import re

from .. import md, reports
from . import quality, weapons
from ..reports import value

BASE = 'Docs/OverhaulV2'
BODIES = {'juno': 'Juno', 'halcyon': 'HALCYON', 'basalt': 'BASALT'}
PAIRS = [('vergleich-orte', 'Orte draußen', ['ort-oldtown', 'ort-weighhouse', 'ort-station', 'ort-saltgate', 'ort-customs', 'ort-works', 'ort-tech', 'ort-schlucht-air', 'ort-schlucht-scar'], 'Dieselben Stellen der Stadt und der Schlucht, tagsüber.'),
         ('vergleich-raeume', 'Innenräume und Unterstadt', ['ort-raum-customs-office', 'ort-raum-station-inside', 'ort-raum-home-inside', 'ort-raum-lab-inside', 'ort-metro', 'ort-unterstadt-maschine'], 'Dieselben Räume, vor und nach dem eigenen Licht für jeden Innenraum.'),
         ('vergleich-tageszeiten', 'Concord Plaza zu verschiedenen Uhrzeiten', ['licht-uhrzeit-1230', 'licht-uhrzeit-1724', 'licht-uhrzeit-2100', 'licht-uhrzeit-0130', 'wetter-rain', 'wetter-fold'], 'Derselbe Platz mittags, am späten Nachmittag, nachts, bei Regen und im Fold.'),
         ('vergleich-eroeffnung', 'Eröffnung', ['eroeffnung-deck', 'eroeffnung-suit', 'eroeffnung-boss-fight'], 'Dieselben Augenblicke der heutigen Eröffnung.'),
         ('vergleich-bewegungsbilder', 'Bewegungen als Einzelbild', ['bewegung-slide', 'bewegung-vault', 'bewegung-ledge', 'bewegung-grapple'], 'Rutschen, Überspringen, an der Kante und am Greifhaken.')]


def pictures(c):
    """Pairs of the same place in both versions. A pair only counts when both pictures exist."""
    new = {m.match.id: rel for rel, m in c.files['runde'].items() if hasattr(m, 'match') and m.match.own}
    old = {m.match.id: rel for rel, m in c.files['alt024'].items() if hasattr(m, 'match') and m.match.own}
    for n, (id, title, ids, text) in enumerate(PAIRS):
        pairs = []
        for i in ids:
            if i in new and i in old:
                m = c.media('alt024', old[i])
                pairs.append({'before': i+'-0.2.4', 'after': i, 'label': m.match.title})
        if pairs:
            c.add(id, 'vergleiche', 'vergleich', f'{title}: 0.2.4 und {short(c.version)}', media=c.media('runde', new[pairs[0]['after']]), sort=30+n, summary=text, tags=['Bilder', '0.2.4', c.version], data={'pairs': pairs},
                  body='Zwei Aufnahmen aus verschiedenen Läufen: Wolken, Verkehr und Passanten stehen deshalb nicht gleich. Verglichen wird das Bild des Ortes, nicht der Augenblick.')


def news(c):
    """What a small version changed, old above new. The sheets hang below this entry, their names say which version they belong to."""
    sheets = sorted(rel for rel in c.files['dokumente'] if re.match(r'bilder/neu_[\d.]+_\w+\.jpg$', rel))
    versions = sorted({rel.split('_')[1] for rel in sheets}, key=lambda v: [int(x) for x in v.split('.')])
    for n, v in enumerate(reversed(versions)):
        first = next((rel for rel in sheets if rel == f'bilder/neu_{v}_kampf.jpg'), next(rel for rel in sheets if rel.split('_')[1] == v))
        c.add('neu-'+v, 'vergleiche', 'vergleich', f'Neu in {v}', media=c.media('dokumente', first), sort=n-9, version=v, tags=['Bilder', v], summary='Dieselben Augenblicke, oben die Version davor, unten die neue.',
              body='Aufnahmen aus zwei Läufen desselben Testspielers. Wolken, Verkehr und Gegner stehen deshalb nicht an derselben Stelle.')


def short(version):
    return '.'.join(version.split('.')[:2])        # 0.3 for every step of 0.3


def movement(c):
    old, new = c.media('messwerte', 'gait_vorher.csv'), c.media('runde', 'gait/gait.csv')
    text = c.document('MOVEMENT_AND_ANIMATION_OVERHAUL.md')
    metrics = []
    if old and new:
        a, b = reports.gait(old.path), reports.gait(new.path)
        for body, name in BODIES.items():
            for was, now, word in reports.GAIT:
                x, y = a.get((body, was)), b.get((body, now))
                if x is not None and y is not None:
                    metrics.append({'name': f'{name}, {word}: Fuß rutscht', 'before': x, 'after': y, 'unit': '%', 'better': 'low', 'source': f'{old.shown} und {new.shown}'})
    lines = ['„Fuß rutscht“ heißt: So schnell bewegt sich der aufgesetzte Fuß über den Boden, in Prozent des Tempos. Bei einem Menschen ist das nahe null.',
             'Gerechnet ist hier auf beiden Seiten mit der Formel von 0.2.3, damit die Zahlen vergleichbar sind. Die neue Prüfung misst genauer, ihre Werte stehen in der Tabelle von heute.',
             'In 0.2.4 wurde an der Bewegung nichts geändert, deshalb steht links 0.2.3.', '## Was vorher falsch aussah\n\n'+md.section(text, 'Was die Filmbilder zeigen'), 'Ob sich die Bewegung gut anfühlt, kann keine Messung sagen. Das beurteilst du.']
    if not metrics:
        lines.insert(0, 'Aus der letzten Prüfrunde liegt noch keine fertige Messung vor.')
    c.add('vergleich-bewegung', 'vergleiche', 'vergleich', f'Bewegung und Fußrutschen: 0.2.3 und {short(c.version)}', media=c.find('runde', r'moves/\d+_vault\.png'), origin='messung', sort=1, summary='Wie stark die Füße über den Boden rutschen, für drei Körper und neun Bewegungen. Dazu Filme, in denen beide Fassungen gleichzeitig laufen.',
          body='\n\n'.join(lines), base=BASE, tags=['Bewegung', '0.2.3', c.version], data={'metrics': metrics}, table=new)


def light(c):
    first, second, new = c.media('messwerte', 'light_vorher.csv'), c.media('messwerte', 'light_nachher_0.2.4.csv'), c.media('runde', 'light/light.csv')
    if not (first and second and new):
        c.problems.append('vergleich-licht: Eine der drei Lichttabellen fehlt, der Vergleich bleibt weg')
        return
    text = c.document('LIGHTING_AND_GRAPHICS_OVERHAUL.md')
    a, b, d = (reports.light(m.path) for m in (first, second, new))
    places = list(dict.fromkeys(p for p, _ in a))
    listed = md.table(text, 'Ort', '22 Uhr vorher')
    names = {}
    for place, row in zip(places, listed):
        # The document names the places in German, in the same order. The value of the night proves that it is the same place.
        said, measured = md.number(md.clean(row['22 Uhr vorher'])), a.get((place, 22.0))
        names[place] = md.clean(row['Ort']) if measured and said is not None and abs(said-measured[0]) < 1 else place
    counts = [reports.dark(t) for t in (a, b, d)]
    metrics = [{'name': 'Ansichten mit mittlerer Helligkeit unter 40', 'before': counts[0][0], 'after': counts[2][0], 'unit': f'von {counts[0][2]}', 'better': 'low', 'source': f'{first.shown} und {new.shown}'},
               {'name': 'Ansichten, die zu mehr als 30 % fast schwarz sind', 'before': counts[0][1], 'after': counts[2][1], 'unit': f'von {counts[0][2]}', 'better': 'low', 'source': f'{first.shown} und {new.shown}'}]
    for p in places:
        x, y = a.get((p, 22.0)), d.get((p, 22.0))
        if x and y:
            metrics.append({'name': f'{names.get(p, p)}, 22 Uhr: Helligkeit', 'before': round(x[0], 1), 'after': round(y[0], 1), 'unit': '', 'better': None, 'source': f'{first.shown} und {new.shown}'})
    hours = sorted({h for _, h in d})
    table = f'| Ort, 22 Uhr | 0.2.3 | 0.2.4 | {c.version} |\n|---|---:|---:|---:|\n'+'\n'.join(f'| {names.get(p, p)} | '+' | '.join(f'{t[(p, 22.0)][0]:.0f}' if (p, 22.0) in t else '–' for t in (a, b, d))+' |' for p in places)
    c.add('vergleich-licht', 'vergleiche', 'vergleich', f'Licht: 0.2.3, 0.2.4 und {short(c.version)}', media=c.media('dokumente', 'bilder/licht_undercroft_vergleich.jpg'), origin='messung', sort=2,
          summary=f'Zu dunkle Ansichten: {counts[0][0]} von {counts[0][2]} in 0.2.3, {counts[1][0]} in 0.2.4, {counts[2][0]} in {short(c.version)}. Gemessen an 29 Orten zu fünf Uhrzeiten.' if len(places) == 29 and len(hours) == 5 else f'Zu dunkle Ansichten: {counts[0][0]} von {counts[0][2]} in 0.2.3, {counts[1][0]} in 0.2.4, {counts[2][0]} in {short(c.version)}.',
          body=f'Helligkeit von 0 bis 255, gemeint ist die Mitte des Bildes nach Helligkeit sortiert. Unter 40 erkennt man Wege und Gegner nur noch schwer. Heller ist nicht immer besser, deshalb steht bei einzelnen Orten kein Urteil.\n\n{table}\n\nDateien: `{first.shown}`, `{second.shown}`, `{new.shown}`. Alle Werte von einem Rechner und einer Grafikstufe.', tags=['Licht', '0.2.3', '0.2.4', c.version], data={'metrics': metrics}, table=new)


def arrow(cell):
    """'4,8 % → 0,0 %' or '3,2 → 0,4 m' as (before, after, unit)."""
    if '→' not in cell:
        return None
    a, b = cell.split('→')
    x, y = md.number(a), md.number(b)
    unit = (re.search(r'[%a-zA-Z]+', b) or [''])[0]
    return (x, y, unit) if x is not None and y is not None else None


def camera(c):
    text = c.document('CORE_GAMEPLAY_QUALITY.md')
    part = md.section(text, 'Kamera')
    source, metrics = 'Docs/OverhaulV2/CORE_GAMEPLAY_QUALITY.md', []
    for r in md.table(part, 'Ort', 'Linse in Wand'):
        place = md.clean(r['Ort'])
        for column, better in (('Linse in Wand oder Figur', 'low'), ('Größter Sprung in einem Bild', 'low'), ('Sprünge über 0,5 m', 'low'), ('Spieler zu sehen', 'high')):
            v = arrow(r.get(column, ''))
            if v:
                metrics.append({'name': f'{place}: {column}', 'before': v[0], 'after': v[1], 'unit': v[2], 'better': better, 'source': source})
    whole = md.section(part, 'Vorher und nachher', 3)
    c.add('vergleich-kamera', 'vergleiche', 'vergleich', f'Kamera: 0.2.4 und {short(c.version)}', media=c.media('dokumente', 'bilder/kamera_vorher_nachher.jpg'), sort=3, summary=md.clean((re.search(r'\*\*Zusammen:\*\*.*', part) or ['Dieselben Strecken mit der alten und der neuen Kamera.'])[0]).replace('Zusammen: ', '', 1),
          body='\n\n'.join(x for x in (re.sub(r'(?ms)^\|.*?\n(?!\|)', '', whole), '## Noch offen\n\n'+md.section(part, 'Offen', 3)) if x), base=BASE, tags=['Kamera', '0.2.4', c.version], data={'metrics': metrics}, captured=c.changed(c.docs/'CORE_GAMEPLAY_QUALITY.md'))
    metrics = []
    part = md.section(text, 'Steuerung')
    for r in md.table(part, 'Messung', '0.2.4', 'jetzt'):
        a, b, name = r['0.2.4'], r['jetzt'], md.clean(r['Messung'])
        low = 'low' if re.search(r'Unterschied', name) else None
        unit = (re.findall(r'[%a-zA-Z]+$', b.strip()) or [''])[0]
        if '/' in b:
            head, _, who = name.partition(':')
            for w, x, y in zip(who.split('/'), a.split('/'), b.split('/')):
                metrics.append({'name': f'{head}, {w.strip()}', 'before': md.number(x), 'after': md.number(y), 'unit': unit, 'better': low, 'source': source})
        else:
            metrics.append({'name': name, 'before': md.number(a), 'after': md.number(b), 'unit': unit, 'better': low, 'source': source})
    c.add('vergleich-steuerung', 'vergleiche', 'vergleich', f'Steuerung: 0.2.4 und {short(c.version)}', origin='messung', stage='implementiert', version=c.version, sort=4, summary='Reaktion, Tempo und Bremsweg, gemessen bei vier Bildraten.', body=part, base=BASE, tags=['Steuerung', '0.2.4', c.version],
          data={'metrics': [m for m in metrics if m['before'] is not None and m['after'] is not None]}, captured=reports.iso(c.changed(c.docs/'CORE_GAMEPLAY_QUALITY.md')))


def reload(c):
    """Only what both tables measured in the same way: the right hand. The left hand leaves the weapon on purpose now, it fetches the magazine."""
    old, new, source, before = weapons.tables(c)
    test = lambda r: r['pose'].startswith('reload')
    metrics = []
    for name, unit, a, b, limit in reports.GRIP:
        if not name.startswith(('Rechte', 'Handgelenk')):
            continue
        x, y = reports.worst(old, a, test), reports.worst(new, b, test)
        if x is not None and y is not None:
            metrics.append({'name': f'{name}, beim Nachladen, schlechtester Wert', 'before': x, 'after': y, 'unit': unit, 'better': 'low', 'source': f'{before.shown} und {source.shown}'})
    good = [r for r in new if test(r)]
    if metrics:
        c.add('vergleich-nachladen', 'vergleiche', 'vergleich', f'Nachladen: 0.2.4 und {short(c.version)}', media=c.find('runde', r'strips/strip_reload.*\.jpg') or c.media('dokumente', 'bilder/waffen_vergleich_juno_1.jpg'), sort=12, summary=f'Heute wird das Magazin sichtbar gewechselt. {sum(r["verdict"] == "ok" for r in good)} von {len(good)} geprüften Augenblicken beim Nachladen halten die Grenzwerte ein.',
              body='In 0.2.4 wurden zwei Augenblicke des Nachladens gemessen, heute sind es sechs. Verglichen ist jeweils der schlechteste. Die linke Hand fehlt in diesem Vergleich: Sie verlässt die Waffe heute absichtlich, um das Magazin zu holen, ihr Abstand sagt deshalb nichts über einen Fehler aus.', tags=['Waffen', '0.2.4', c.version], data={'metrics': metrics})


UNLIKE = ('show',)      # these parts load other things in every version, their times say nothing about faster or slower


def frames(c):
    """Frame times of the versions that were measured alone. The new version only joins when it has been measured alone, too."""
    times, metrics = quality.frame_times(c), []
    a, b = times.get('0.2.3', {}), times.get('0.2.4', {})
    for part, name in quality.TIMED:
        for k, word in enumerate(('Mitte', '95 %', '99 %') if part in a and part in b else ()):
            metrics.append({'name': f'{name}: Bildzeit, {word}', 'before': a[part][k], 'after': b[part][k], 'unit': 'ms', 'better': 'low', 'source': f'Docs/OverhaulV2/{quality.AUDIT}'})
    judged = re.search(r'^Die Unterschiede liegen im Bereich normaler Schwankung[^\n]*', c.document(quality.AUDIT), re.M)
    if metrics:
        c.add('vergleich-bildzeiten', 'vergleiche', 'vergleich', 'Bildzeiten: 0.2.3 und 0.2.4', origin='messung', stage='implementiert', version='0.2.4', sort=5, captured=reports.iso(c.changed(c.docs/quality.AUDIT)), summary=judged[0] if judged else 'Drei Teile des Spiels, beide Versionen einzeln gemessen.', tags=['Leistung', '0.2.3', '0.2.4'],
              body=f'16,7 ms je Bild sind 60 Bilder je Sekunde. „95 %“ heißt: 95 von 100 Bildern waren schneller. Gemessen auf einem PC mit RTX 5060 in 1920 × 1080, Stufe Ultra.\n\n**{c.version}:** '+quality.timing_state(c), data={'metrics': metrics})
    now = quality.timed_groups(quality.alone(c)[0])
    before = quality.timed_groups(quality.alone(c, '0.2.4')[0]) if c.version != '0.2.4' else {}
    metrics, files = [], quality.alone(c)[1]
    for (part, level), runs in now.items():
        old = before.get((part, level))
        if not old or part in UNLIKE:
            continue
        for column, word in (('median ms', 'Mitte'), ('p95 ms', '95 %'), ('p99 ms', '99 %')):
            x, y = quality.middle(old, column), quality.middle(runs, column)
            if x is not None and y is not None:
                metrics.append({'name': f'{dict(quality.TIMED).get(part, quality.NAMES.get(part, part))}: Bildzeit, {word}', 'before': x, 'after': y, 'unit': 'ms', 'better': 'low', 'source': quality.origin(runs)+' je Version'})
    if metrics:
        c.add('vergleich-bildzeiten-neu', 'vergleiche', 'vergleich', f'Bildzeiten: 0.2.4 und {short(c.version)}', origin='messung', stage='implementiert', version=c.version, sort=4, captured=reports.iso(max(m.time for m in files)), summary='Beide Versionen abwechselnd auf demselben PC gemessen, sonst lief nichts.', tags=['Leistung', '0.2.4', c.version],
              body='16,7 ms je Bild sind 60 Bilder je Sekunde. „95 %“ heißt: 95 von 100 Bildern waren schneller. Gemessen auf einem PC mit RTX 5060 in 1920 × 1080, Stufe Ultra. Kämpfe verlaufen jedes Mal etwas anders. Das Atelier fehlt hier, weil der Prüfteil in beiden Versionen verschieden viele Modelle lädt.', data={'metrics': metrics})


def build(c):
    news(c)
    movement(c)
    light(c)
    camera(c)
    reload(c)
    frames(c)
    pictures(c)


__all__ = ['build']
