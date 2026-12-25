"""Weapons: every one with its values, how it lies in the hands, what is still wrong, before and after."""
import re

from .. import md, reports
from ..catalog import MISSING, facts
from ..gamedata import FIRE, RARITY

DOC, BASE = 'WEAPON_GRIP_AUDIT.md', 'Docs/OverhaulV2'
FORMS = {'triad': ('triad', 'triad_2', 'triad_3')}
BODIES = {'juno': 'Juno', 'halcyon': 'HALCYON', 'basalt': 'BASALT'}
AIMING = ('aim', 'aim_up', 'aim_side', 'aim_down', 'hover_aim')
POSES = {'ready': 'bereit', 'walk': 'Gehen', 'run': 'Laufen', 'sprint': 'Sprint', 'crouch': 'Ducken', 'jump': 'Sprung', 'dodge': 'Ausweichen', 'aim': 'Zielen', 'aim_up': 'Zielen hoch', 'aim_down': 'Zielen tief', 'aim_side': 'Zielen seitwärts', 'shot': 'Schuss',
         'look_a': 'Betrachten 1', 'look_b': 'Betrachten 2', 'change': 'Waffenwechsel', 'hover': 'Schweben', 'hover_aim': 'Schweben und Zielen', 'fly': 'Flug'}


def tables(c):
    """(old rows, new rows, file of the new ones). The new ones come from the last round once it is complete, else from the audit."""
    old = c.media('messwerte', 'grips_vorher.csv')
    parts = [c.media('runde', f'grips_{b}/grips.csv') for b in BODIES]
    new = c.media('runde', 'grips/grips.csv') or c.media('messwerte', 'grips_nachher.csv')
    if all(parts) and (new is None or new.source != 'runde' or parts[0].time > new.time):
        new = parts[0].together(parts, 'Unity/Shots/grips_juno, grips_halcyon, grips_basalt: grips.csv')
    return reports.grips(old.path) if old else [], [r for f in new.files for r in reports.grips(f)] if new else [], new, old


def german(x, digits=1):
    return f'{x:.{digits}f}'.replace('.', ',') if x is not None else '–'


def where(row):
    v = row['verdict']
    out = []
    if 'in the body' in v:
        out.append(f'steckt {german(reports.value(row, "deepest in the body mm"))} mm im Körper')
    if 'left palm' in v:
        out.append(f'linke Handfläche {german(reports.value(row, "left palm mm"))} mm daneben')
    if 'wrist wrung' in v:
        out.append(f'Unterarm {german(reports.value(row, "wrist wrung deg"))}° verdreht')
    return ', '.join(out) or 'außerhalb der Grenzwerte'


def guns(c, old, new, source):
    doc = c.document(DOC)
    n = 10
    for g in c.game.guns():
        n += 1
        ids = FORMS.get(g['Id'], (g['Id'],))
        mine, before = [r for r in new if r['weapon'] in ids], [r for r in old if r['weapon'] in ids]
        good, bad = [r for r in mine if r['verdict'] == 'ok'], [r for r in mine if r['verdict'] != 'ok']
        lines = [g['Text']]
        if mine:
            lines += ['## Haltung', f'{len(good)} von {len(mine)} geprüften Haltungen halten alle Grenzwerte ein. Datei: `{source.shown}`.', '| Beim Zielen, schlechtester Wert | 0.2.4 | jetzt | Ziel |\n|---|---:|---:|---:|\n'+'\n'.join(
                f'| {name} | {german(reports.worst(before, a, aiming))} {unit} | {german(reports.worst(mine, b, aiming))} {unit} | höchstens {limit} {unit} |' for name, unit, a, b, limit in reports.GRIP)]
            if bad:
                lines += ['**Noch nicht in Ordnung:**', '\n'.join(f'- {BODIES.get(r["body"], r["body"])}{", Form "+r["weapon"][-1] if r["weapon"][-2:-1] == "_" and r["weapon"][-1].isdigit() else ""}, {POSES.get(r["pose"], r["pose"].replace("reload_", "Nachladen, "))}: {where(r)}' for r in bad)]
            lines.append('Gemessen hat ein Prüfprogramm. Freigegeben hat die Haltung noch kein Mensch.')
        else:
            lines += ['## Haltung', MISSING]
        lines += mentioned(doc, g['Name'])
        c.add('waffe-'+g['Id'].replace('_', '-'), 'waffen', 'eintrag', g['Name'], media=c.media('vorschau', f'weapon_{g["Id"]}.png'), stage='implementiert', sort=n, summary=g['Text'], body='\n\n'.join(lines), judge=[g['Text']], base=BASE, tags=['Schusswaffe'],
              data={'family': 'Schusswaffen', 'facts': facts(('Schaden je Treffer', num(g.get('Damage'))), ('Schüsse je Minute', num(g.get('Rpm'))), ('Magazin', num(g.get('Mag'))), ('Nachladen', num(g.get('Reload'), ' s')), ('Reichweite', num(g.get('Range'), ' m')),
                    ('Feuerart', FIRE.get(g.get('Mode'), g.get('Mode'))), ('Seltenheit', RARITY.get(g['Rarity'])), ('Preis im Spiel', num(g['Price'])), ('Haltungen im Grenzwert', f'{len(good)} von {len(mine)}' if mine else 'nicht gemessen'))})


def aiming(r):
    return r['pose'] in AIMING


def num(x, unit=''):
    return f'{x:g}'.replace('.', ',')+unit if x is not None else None


def mentioned(doc, name):
    """Open points of the audit that name this weapon."""
    rows = [r for r in md.table(md.section(doc, 'Offen'), 'Was', 'Wie schlimm') if re.search(rf'\b{re.escape(name)}\b', md.clean(r['Was']), re.I)]
    return ['## Offene Punkte aus der Prüfung', '\n'.join(f'- {md.clean(r["Was"])}: {md.clean(r["Wie schlimm"])}' for r in rows)] if rows else []


def blades(c):
    doc = c.document(DOC)
    seen = {md.clean(r['Waffe']).replace(' ', '').lower(): r for r in md.table(md.section(doc, 'Nahkampf'), 'Waffe', 'Sieht noch nicht gut aus')}
    source = c.media('runde', 'edges/edges.csv')
    hits = reports.rows(source.path) if source else []
    n = 30
    for i in c.game.items():
        if i['Slot'] != 'Melee':
            continue
        n += 1
        r = seen.get(i['Name'].replace(' ', '').lower(), {})
        mine = [h for h in hits if h.get('weapon') == i['Id'] and h.get('verdict')]
        good = [h for h in mine if h['verdict'] == 'ok']
        lines = [i['Text']]
        if r:
            lines += ['## Haltung', f'**In 0.2.4:** {r["0.2.4"]}\n\n**In 0.3:** {r["0.3"]}\n\n**Sieht noch nicht gut aus:** {r["Sieht noch nicht gut aus"] or "nichts notiert"}']
        if mine:
            lines.append(f'{len(good)} von {len(mine)} geprüften Schlägen in Ordnung. Datei: `{source.shown}`.')
        c.add(f'waffe-{i["Id"]}', 'waffen', 'eintrag', i['Name'], media=c.media('vorschau', f'weapon_{i["Id"]}.png'), stage='implementiert', sort=n, summary=i['Text'], body='\n\n'.join(lines), judge=[i['Text']], tags=['Nahkampf'],
              data={'family': 'Nahkampfwaffen', 'facts': facts(('Schaden', num(i['Values'][0]) if i['Values'] else None), ('Reichweite', num(i['Values'][1], ' m') if len(i['Values']) > 1 else None), ('Seltenheit', RARITY.get(i['Rarity'])), ('Preis im Spiel', num(i['Price'])),
                    ('Geprüfte Schläge', f'{len(good)} von {len(mine)} in Ordnung' if mine else None))})
    names = c.game.showroom()
    for k, text in (('missile', 'Geschoss der Fähigkeit Sucher.'), ('grenade', ''), ('drone_turret', '')):
        name = names.get('weapons/'+k, (0, k, ''))[1]
        n += 1
        c.add('waffe-'+k.replace('_', '-'), 'waffen', 'eintrag', name, media=c.media('vorschau', f'weapon_{k}.png'), stage='implementiert', sort=n, summary=text or MISSING, tags=['Zusatz'], data={'family': 'Geschosse und Geräte'})


def problems(c):
    doc = c.document(DOC)
    part = md.section(doc, 'Offen')
    game = {g['Name'].lower(): g['Id'] for g in c.game.guns()}
    rows = md.table(part, 'Was', 'Wie schlimm')
    for n, r in enumerate(rows):
        what, how = md.clean(r['Was']), md.clean(r['Wie schlimm'])
        about = next((i for name, i in game.items() if name in what.lower()), None)
        title = re.split(r'(?<=[^\d]):\s|, vor allem|, statt|, Daumen', what)[0]
        c.add(f'problem-waffe-{md.slug(title)[:60]}', 'waffen', 'problem', title[:1].upper()+title[1:], origin='text', stage='implementiert', version=c.version, sort=60+n, summary=f'{what}. {how[:1].upper()+how[1:]}.' if title != what else how[:1].upper()+how[1:]+'.',
              parent='waffe-'+about.replace('_', '-') if about else 'waffen-haltung', captured=reports.iso(c.changed(c.docs/DOC)), tags=['Offen'], data={'state': 'offen'})


def overall(c, old, new, source, before):
    doc = c.document(DOC)
    good = sum(r['verdict'] == 'ok' for r in new)
    bad = [r for r in new if r['verdict'] != 'ok']
    c.add('waffen-haltung', 'waffen', 'eintrag', 'Wie die Waffen in den Händen liegen', media=c.media('dokumente', 'bilder/waffen_matrix.png'), origin='messung', stage='implementiert', sort=1, base=BASE,
          summary=f'{good} von {len(new)} geprüften Haltungen halten alle Grenzwerte ein, {len(bad)} nicht. Von einem Menschen freigegeben ist davon nichts.' if new else MISSING,
          body='\n\n'.join(x for x in ('## Was falsch war und was heute gilt\n\n'+md.section(doc, 'Was falsch war'), '## Zahlen\n\n'+re.sub(r'!\[Matrix\]\([^)]*\)', '', md.section(doc, 'Zahlen')), '## Nahkampf\n\n'+md.section(doc, 'Nahkampf'),
                                       '## Gegner, Postmaster, Mitspieler\n\n'+md.section(doc, 'Gegner, Postmaster'), '## Offen\n\n'+md.section(doc, 'Offen'))), tags=['Prüfung'],
          data={'family': 'Prüfung', 'facts': facts(('Geprüfte Haltungen', len(new)), ('im Grenzwert', good), ('nicht im Grenzwert', len(bad)), ('Freigabe durch einen Menschen', 'fehlt'), ('Tabelle', source.shown if source else None))})
    if not (old and new):
        return
    metrics = []
    for name, unit, a, b, limit in reports.GRIP:
        x, y = reports.worst(old, a, aiming), reports.worst(new, b, aiming)
        if x is not None and y is not None:
            metrics.append({'name': f'{name}, beim Zielen, schlechtester Wert', 'before': x, 'after': y, 'unit': unit, 'better': 'low', 'source': f'{before.shown} und {source.shown}'})
    c.add('vergleich-waffenhaltung', 'vergleiche', 'vergleich', 'Waffenhaltung: 0.2.4 und 0.3', media=c.media('dokumente', 'bilder/waffen_vergleich_juno_1.jpg'), stage='implementiert', sort=10,
          summary='Drei Körper, elf Zustände der Waffen, fünf Haltungen beim Zielen. Je Messwert zählt der schlechteste Fall.',
          body='Verglichen sind nur Haltungen, die in beiden Fassungen gemessen wurden: Zielen geradeaus, hoch, tief, seitwärts und im Schweben. Die Grenzwerte der Prüfung sind '+', '.join(f'{n} {l} {u}' for n, u, _, _, l in reports.GRIP)+'. Mehr dazu unter [Waffen in der Hand](WEAPON_GRIP_AUDIT.md).', base=BASE,
          tags=['Waffen', '0.2.4', c.version], data={'metrics': metrics, 'pairs': [{'before': 'waffen-gegner-0.2.4', 'after': 'waffen-gegner-0.3', 'label': 'Gegner'}]}, table=source)
    c.add('vergleich-nahkampf', 'vergleiche', 'vergleich', 'Nahkampf: 0.2.4 und 0.3', media=c.media('dokumente', 'bilder/nahkampf_nachher.jpg'), stage='implementiert', sort=11, summary='Dieselben Schläge vor und nach der Überarbeitung, Bild für Bild.',
          body=md.section(doc, 'Nahkampf'), base=BASE, tags=['Waffen', 'Nahkampf', '0.2.4', c.version], data={'pairs': [{'before': 'bogen-nahkampf-0.2.4', 'after': 'bogen-nahkampf-0.3', 'label': 'Alle Schläge'}]})


def build(c):
    old, new, source, before = tables(c)
    overall(c, old, new, source, before)
    guns(c, old, new, source)
    blades(c)
    problems(c)


__all__ = ['build']
