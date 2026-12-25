"""Worlds: what exists, the eight worlds, twelve universes, twelve regions, five scenes, the worlds of the pilots."""
import re

from .. import md
from ..catalog import MISSING, bullet, facts, without_pictures

DOC = 'WORLD_AND_REGION_CONCEPTS.md'
BASE = 'Docs/OverhaulV2'
FIRST = {'Meridian': ('runde', r'districts/\d+_district_saltgate\.png'), 'Umland': ('runde', r'districts/\d+_gorge_bridge\.png'), 'Unter der Stadt': ('runde', r'districts/\d+_metro\.png'), 'Eigene Räume': ('runde', r'city/\d+_terraces\.png')}
VARIANTS = {'s_riese': 'riese', 's_markt': 'markt', 's_flut': 'meer', 's_bruecke': 'bruecke', 's_vorlesen': 'huegel'}


def words(rows, leave=()):
    return '\n\n'.join(f'**{k}:** {v}' for k, v in rows if k and k not in leave)


def numbered(text, section):
    """{number: (name, motif, body)} of the headings `### 3. Name: motif` below one chapter."""
    out = {}
    for title, body in md.sections(md.section(text, section), 3):
        m = re.match(r'(\d+)\.\s+([^:]+):\s*(.*)', md.clean(title))
        if m:
            out[int(m.group(1))] = (m.group(2).strip(), m.group(3), body)
    return out


def existing(c, text):
    part = md.section(text, 'Heute vorhanden')
    counted = re.search(r'^Gezählt.*$', part, re.M)
    for n, r in enumerate(md.table(part, 'Gebiet', 'Inhalt')):
        name = md.clean(r['Gebiet'])
        media = c.find(*FIRST[name]) if name in FIRST else None
        c.add('gebiet-'+md.slug(name), 'welten', 'eintrag', name, media=media, origin=None if media else 'text', stage='implementiert', sort=1+n, summary=md.clean(r['Inhalt'])+'.',
              body=f'**Inhalt:** {r["Inhalt"]}\n\n{counted.group(0) if counted else ""}\n\nAlles liegt in einer Szene, getrennt durch große Abstände.', base=BASE,
              tags=['Im Spiel'], data={'family': 'Heute im Spiel', 'facts': facts(('Stand', 'im Spiel'))})


def planned(c, text):
    regions = md.table(md.section(text, 'Die zwölf Regionen'), 'Nr', 'Region', 'Welt')
    c.add('welten-konzepte', 'welten', 'eintrag', 'Das Multiversum: Vorschläge auf einen Blick', media=c.media('dokumente', 'welten/bogen_universen.jpg'), origin='konzept', stage='geplant', sort=10,
          summary='Acht Welten, zwölf weitere Universen, zwölf Regionen und fünf gemeinsame Szenen. Nichts davon ist gebaut, nur Meridian ist im Spiel.', base=BASE,
          body='\n\n'.join(('## Urteil über die zwölf Regionen\n\n'+md.section(text, 'Urteil über die zwölf Regionen'), '## Gesetze\n\n'+md.section(text, 'Gesetze'), '## Womit man beginnt\n\n'+md.section(text, 'Vorschlag, womit man beginnt'),
                            '## Was du entscheiden musst\n\n'+md.section(text, 'Was du entscheiden musst'))), tags=['Entwürfe'], data={'family': 'Vorschläge'})
    for n, r in enumerate(md.table(md.section(text, 'Die Welten'), 'Welt', 'Gesetz', 'Gelände')):
        name = md.clean(r['Welt'])
        built, name = '(gebaut)' in name, re.sub(r'\s*\(.*\)', '', name)
        inside = [x for x in regions if md.clean(x['Welt']).startswith(name)]
        first = file_of(numbered(text, 'Die zwölf Regionen').get(int(md.number(inside[0]['Nr.'])), ('', '', ''))[2], '_weit') if inside else None
        media = c.media('dokumente', first) if first and not built else c.find(*FIRST['Meridian']) if built else None
        body = words([(k, v) for k, v in r.items() if k != 'Welt'])
        body += '\n\n## Regionen in dieser Welt\n\n'+(bullet(f'{md.clean(x["Region"])}: {md.clean(x["Motiv"])}' for x in inside) or 'Dafür ist noch keine Region ausgearbeitet.')
        c.add('welt-'+md.slug(name), 'welten', 'eintrag', name, media=media, origin=None if media else 'text', stage='implementiert' if built else 'geplant', sort=11+n, summary=f'{md.clean(r["Gesetz"])}. {md.clean(r["Stimmung und Licht"])}.',
              body=body, base=BASE, tags=['Welt', 'Im Spiel' if built else 'Entwürfe'], parent=None if built else 'welten-konzepte',
              data={'family': 'Die acht Welten', 'facts': facts(('Gesetz', md.clean(r['Gesetz'])), ('Gelände', md.clean(r['Gelände'])), ('Fortbewegung', md.clean(r['Besondere Fortbewegung'])), ('Bild', None if media else 'fehlt noch'),
                                                              ('Stand', 'Stadt im Spiel' if built else 'Vorschlag, nicht gebaut'))})


def file_of(body, ending=''):
    return next((p for _, p in md.pictures(body) if ending in p), None)


def universes(c, text):
    part = md.section(text, 'Zwölf weitere Universen')
    overview = {int(md.number(r['Nr.'])): r for r in md.table(part, 'Nr', 'Universum', 'Gesetz')}
    axes = {md.clean(r['Universum']): r for r in md.table(part, 'Universum', 'Boden', 'Zeit')}
    for n, (name, kind, body) in numbered(text, 'Zwölf weitere Universen').items():
        o, rows, a = overview.get(n, {}), md.pairs(body), axes.get(name, {})
        picture = file_of(body)
        c.caption(BASE, body)
        c.add('universum-'+md.slug(name), 'welten', 'eintrag', name, media=c.media('dokumente', picture or ''), origin='konzept', stage='geplant', sort=100+n, parent='welten-konzepte',
              summary=f'{kind[:1].upper()+kind[1:]}. {md.clean(o.get("Gesetz", ""))}', body=md.intro(without_pictures(body))+'\n\n'+words(rows), base=BASE, tags=['Universum', 'Entwürfe'],
              data={'family': 'Zwölf weitere Universen', 'code': str(n), 'facts': facts(('Gesetz', md.clean(o.get('Gesetz', ''))), ('Boden', a.get('Boden')), ('Maß', a.get('Maß')), ('Stoff', a.get('Stoff')), ('Zeit', a.get('Zeit')),
                    ('Bewohner', a.get('Bewohner')), ('Aufwand', md.clean(o.get('Aufwand', ''))), ('Stand', 'Vorschlag, nicht gebaut'))})


def regions(c, text):
    part = md.section(text, 'Die zwölf Regionen')
    overview = {int(md.number(r['Nr.'])): r for r in md.table(part, 'Nr', 'Region', 'Welt')}
    verdict = {md.clean(r['Region']): r for r in md.table(md.section(text, 'Urteil über die zwölf Regionen'), 'Region', 'Folgerung')}
    law = {re.sub(r'\s*\(.*\)', '', md.clean(r['Welt'])): md.clean(r['Gesetz']) for r in md.table(md.section(text, 'Die Welten'), 'Welt', 'Gesetz')}
    for n, (name, motif, body) in numbered(text, 'Die zwölf Regionen').items():
        o, v = overview.get(n, {}), verdict.get(name.split()[0], {})
        world = md.clean(o.get('Welt', '')).split(',')[0]
        c.caption(BASE, body)
        far = file_of(body, '_weit')
        said = without_pictures(body)
        judged = f'\n\n## Urteil\n\n**Einordnung:** {v.get("Einordnung")}\n\n**Was dort grundsätzlich anders ist:** {v.get("Was dort grundsätzlich anders ist")}\n\n**Folgerung:** {v.get("Folgerung")}' if v else ''
        c.add('region-'+md.slug(name.split()[0]), 'welten', 'eintrag', name, media=c.media('dokumente', far or ''), origin='konzept', stage='geplant', sort=200+n, parent='welt-'+md.slug(world), summary=f'{motif}. {md.short(md.intro(said), 170)}',
              body=md.intro(said)+'\n\n'+words(md.pairs(body))+judged, base=BASE, tags=['Region', world, 'Entwürfe'],
              data={'family': 'Zwölf Regionen', 'code': str(n), 'facts': facts(('Welt', md.clean(o.get('Welt', ''))), ('Naturgesetz', law.get(world)), ('Technik', f'{md.clean(o["Technik (0 bis 5)"])} von 5' if o.get('Technik (0 bis 5)') else None),
                    ('Stufen', md.clean(o.get('Stufen', ''))), ('Aufwand', md.clean(o.get('Aufwand', ''))), ('Stand', 'Vorschlag, nicht gebaut'))})


def scenes(c, text):
    part = md.section(text, 'Gemeinsame Szenen')
    n = 300
    for title, body in md.sections(part, 3):
        picture = file_of(body)
        if not picture or ':' not in title:
            continue
        n += 1
        name, _, motif = md.clean(title).partition(':')
        stem = re.sub(r'^.*/|\.jpg$', '', picture)
        id = 'szene-'+VARIANTS.get(stem, md.slug(name))
        c.add(id, 'welten', 'eintrag', name, media=c.media('dokumente', picture), origin='konzept', stage='geplant', sort=n, parent='welten-konzepte', summary=motif.strip()[:1].upper()+motif.strip()[1:]+'.',
              body=md.intro(without_pictures(body))+'\n\n'+words(md.pairs(body)), base=BASE, tags=['Gemeinsame Szene', 'Entwürfe'], data={'family': 'Gemeinsame Szenen', 'group': 'szenen', 'facts': facts(('Ort', next((md.clean(v) for k, v in md.pairs(body) if k == 'Ort'), None)))})
        for letter in 'bcd':
            media = c.media('dokumente', f'welten/{stem}_{letter}.jpg')
            if media:
                c.add(f'{id}-{letter}', 'welten', 'bild', f'{name}, Fassung {letter.upper()}', media=media, summary='Andere Fassung derselben Szene.', parent=id, sort=n, tags=['Gemeinsame Szene'], data={'group': 'szenen'})


def tried(c):
    """The worlds of pilot C and D. They can be entered from the Atelier."""
    text = c.document('daten/pilot_C.md')
    for n, r in enumerate(md.table(text, 'Schwere', 'Zeit', 'Besonderheit')):
        name = md.clean(next(iter(r.values())))
        if name == 'Meridian':
            continue
        media = {'Terrassen': c.find('runde', r'realms/\d+_terraces\.png'), 'Kiesel': c.find('runde', r'realms/\d+_pebble\.png'), 'Werkhof': c.find('runde', r'matter/\d+_ruin\.png')}.get(name)
        c.add('probewelt-'+md.slug(name), 'welten', 'eintrag', name+' (Probewelt)', media=media, origin='demonstrator', stage='teilweise', sort=400+n, summary=md.clean(r['Besonderheit'])[:1].upper()+md.clean(r['Besonderheit'])[1:]+'.',
              body=words([(k, v) for k, v in list(r.items())[1:]])+'\n\nAus dem Atelier erreichbar, im normalen Spiel noch nicht. Mehr dazu im [Bericht zu Pilot C](pilot_C.md).', base='Docs/OverhaulV2/daten',
              tags=['Pilot', 'Probewelt'], data={'family': 'Probewelten aus den Piloten', 'facts': facts(('Schwere', md.clean(r['Schwere'])), ('Zeit', md.clean(r['Zeit'])), ('Stand', 'nur aus dem Atelier erreichbar'))})


def build(c):
    text = c.document(DOC)
    if text:
        existing(c, text)
        planned(c, text)
        universes(c, text)
        regions(c, text)
        scenes(c, text)
    tried(c)


__all__ = ['build', 'numbered', 'MISSING']
