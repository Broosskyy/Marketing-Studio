"""Suits, forms, vehicles, other equipment, and the powers and effects."""
import re

from .. import md
from ..catalog import MISSING, facts
from ..gamedata import PATHS, RARITY

SLOTS = [('Core', 'Kerne des Anzugs'), ('Shiny', 'Glänzende Lacke'), ('Paint', 'Farben des Anzugs'), ('Aura', 'Auren'), ('Trail', 'Spuren im Flug'), ('Impact', 'Treffer'), ('CarPaint', 'Farben für den Kestrel'), ('Material', 'Baustoffe'), ('Consumable', 'Vorräte'), ('Record', 'Andenken')]
VEHICLES = ['kestrel', 'kestrel_rally', 'sprinter', 'bastion', 'colossus', 'hoverboard', 'skyship', 'flyer_pod', 'flyer_barge', 'traffic_sedan', 'traffic_van', 'traffic_taxi', 'traffic_bus']


def num(x, unit=''):
    return f'{x:g}'.replace('.', ',')+unit


def suits(c):
    rooms, items = c.game.showroom(), {i['Id']: i for i in c.game.items()}
    for n, (id, picture) in enumerate((('halcyon', c.find('runde', r'city/\d+_showroom_halcyon\.png') or c.media('vorschau', 'v2/anzug_v1_v2_halcyon.jpg')), ('basalt', c.find('runde', r'arms/\d+_suit_basalt\.png') or c.media('vorschau', 'v2/anzug_v1_v2_basalt.jpg')))):
        _, name, text = rooms.get('heroes/'+id, (0, id.upper(), ''))
        i = items.get(id)
        c.add('ausruestung-'+id, 'ausruestung', 'eintrag', name, media=picture, stage='implementiert', sort=1+n, summary=text or (i and i['Text']) or MISSING, body='\n\n'.join(x for x in (i and i['Text'], text) if x), tags=['Anzug', 'Im Spiel'],
              data={'family': 'Anzüge', 'facts': facts(('Seltenheit', RARITY.get(i['Rarity'])), ('Preis im Spiel', num(i['Price']) if i['Price'] else 'von Anfang an dabei')) if i else None})
    text = c.document('TRANSFORMATION_ARCHITECTURE.md')
    c.add('ausruestung-formen', 'ausruestung', 'eintrag', 'Junos Formen', media=c.find('runde', r'show/\d+_showroom_form_overdrive\.png'), stage='implementiert', sort=3, summary='Kurierkleidung, Anzug, Überladung und die aufgestiegene Form, so wie sie heute im Spiel sind.', base='Docs/OverhaulV2',
          body='Die vier Formen gibt es im Spiel. Was darüber hinausgeht, ist ein Vorschlag und steht in [Verwandlungen](TRANSFORMATION_ARCHITECTURE.md).'+('\n\n## Der Vorschlag in Kürze\n\n'+md.intro(text) if text else ''), tags=['Anzug', 'Verwandlung', 'Im Spiel'], data={'family': 'Anzüge'})


def vehicles(c):
    rooms = c.game.showroom()
    n = 20
    for v in VEHICLES:
        n += 1
        media = c.media('vorschau', f'vehicle_{v}.png')
        name = rooms.get('vehicles/'+v, (0, v.replace('_', ' ').title(), ''))[1]
        mine = not v.startswith(('traffic', 'flyer', 'skyship'))
        c.add('fahrzeug-'+v.replace('_', '-'), 'ausruestung', 'eintrag', name, media=media, origin=None if media else 'text', stage='implementiert', sort=n, summary='Selbst zu fahren.' if mine else 'Verkehr in der Stadt, gehört zum Bild und lässt sich nicht fahren.' if v.startswith('traffic') else 'Luftverkehr über der Stadt.',
              tags=['Fahrzeug', 'Im Spiel'], data={'family': 'Fahrzeuge' if mine else 'Verkehr'})


def lists(c):
    items = c.game.items()
    n = 50
    for slot, title in SLOTS:
        mine = [i for i in items if i['Slot'] == slot]
        if not mine:
            continue
        n += 1
        c.add('ausruestung-'+md.slug(title), 'ausruestung', 'eintrag', title, origin='text', stage='implementiert', version=c.version, sort=n, summary=', '.join(i['Name'] for i in mine)+'.', tags=['Gegenstände', 'Im Spiel'],
              body='| Name | Seltenheit | Preis | Beschreibung |\n|---|---|---:|---|\n'+'\n'.join(f'| {i["Name"]} | {RARITY.get(i["Rarity"])} | {i["Price"] or "–"} | {i["Text"]} |' for i in mine)+'\n\nEinzelbilder dazu gibt es noch nicht.', data={'family': 'Gegenstände'})


def powers(c):
    c.add('kraefte', 'faehigkeiten', 'eintrag', 'Die Kräfte im Spiel', media=c.find('runde', r'powers/\d+_power_list\.png'), stage='implementiert', sort=1, summary=f'{len(c.game.powers())} Kräfte auf drei Pfaden: Technik, Innere Energie und Mystik.', tags=['Im Spiel'], data={'family': 'Übersicht'})
    ready = {}
    for r in md.table(c.document('UNIVERSAL_ABILITY_SYSTEM.md'), 'Kraft', 'vollständig beschreibbar'):
        for k in md.clean(r['Kraft']).split(', '):
            ready[k] = (md.clean(r['vollständig beschreibbar?']), md.clean(r['was fehlt']))
    for n, p in enumerate(c.game.powers()):
        path = PATHS.get(p.get('Path'), p.get('Path'))
        media = c.find('runde', rf'powers/\d+_power_{p["Id"]}\.png')
        r = ready.get(p['Id'])
        body = p['Text']+(f'\n\n## Umzug auf das neue System\n\n**Vollständig beschreibbar:** {r[0]}. **Was fehlt:** {r[1] if r[1] not in ("–", "-") else "nichts"}.' if r else '')
        c.add('kraft-'+p['Id'].replace('_', '-'), 'faehigkeiten', 'eintrag', p['Name'], media=media, origin=None if media else 'text', stage='implementiert', sort=10+n, parent='kraefte', summary=p['Text'], body=body, tags=['Kraft', path, 'Im Spiel'],
              data={'family': 'Kräfte: '+path, 'facts': facts(('Pfad', path), ('Kosten', num(p['Cost']) if p.get('Cost') else None), ('Wartezeit', num(p['Wait'], ' s') if p.get('Wait') else None), ('Schaden', num(p['Damage']) if p.get('Damage') else None))})
    c.add('wirkungen', 'faehigkeiten', 'eintrag', 'Wirkungen und Effekte', media=c.media('vorschau', 'shader_fx.png'), stage='implementiert', sort=60, summary='Strahlen, Blitze, Explosionen und Oberflächen, einzeln aufgenommen.', tags=['Effekte', 'Im Spiel'], data={'family': 'Wirkungen'})


def pilot_powers(c):
    known = {md.clean(r['Kennung']): r for r in md.table(c.document('UNIVERSAL_ABILITY_SYSTEM.md'), 'Kennung', 'Was bleibt liegen')}
    for n, r in enumerate(md.table(c.document('daten/pilot_F.md'), 'Fähigkeit', 'Familie')):
        name = md.clean(next(iter(r.values())))
        id = name.lower().replace(' ', '_')
        k = known.get(id, {})
        media = c.find('runde', rf'pilotf/\d+_{id}_2_act\.png')
        c.add('pilotkraft-'+id.replace('_', '-'), 'faehigkeiten', 'eintrag', name, media=media, origin='demonstrator', stage='teilweise', sort=40+n, parent='pilot-f', summary=md.clean(k.get('Wirkung', ''))[:1].upper()+md.clean(k.get('Wirkung', ''))[1:]+'.' if k else MISSING,
              body='\n\n'.join(f'**{a}:** {k[b]}' for a, b in (('Ansatz', 'Ansatz'), ('Wirkung', 'Wirkung'), ('Was bleibt', 'Was bleibt liegen')) if k.get(b))+'\n\nNur im Atelier zu sehen, im normalen Spiel nicht. Zahlen aus dem [Bericht zu Pilot F](daten/pilot_F.md), sie sind nicht ausgewogen.', base='Docs/OverhaulV2',
              tags=['Pilot', md.clean(r['Familie'])], data={'family': 'Fähigkeiten aus Pilot F', 'facts': facts(('Wesen', md.clean(r['Wesen'])), ('Art', md.clean(r['Familie'])), ('Bereit, wirkt, danach', md.clean(r['bereit / wirkt / danach'])), ('Schaden auf 3 Ziele', md.clean(r['Schaden auf 3 Ziele'])), ('Verschoben', md.clean(r['verschoben'])))})


def build(c):
    suits(c)
    vehicles(c)
    lists(c)
    powers(c)
    pilot_powers(c)


__all__ = ['build', 're']
