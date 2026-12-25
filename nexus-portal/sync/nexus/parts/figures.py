"""Figures: the 88 concepts with their families, everybody who is in the game, the beings of the pilots."""
import re

from .. import md, reports
from ..catalog import MISSING, bullet, facts

VERDICT = {'behalten': 'behalten', 'ändern': 'ändern', 'zusammenlegen': 'zusammenlegen', 'ruhen': 'ruht'}
HUMAN = {'3': 'Mensch', '2': 'Menschenbau, stark verändert', '1': 'nur Andeutung eines Menschen', '0': 'keine Menschenform'}
CARRY = ('Hand', 'Mount', 'Orbit', 'Absorb', 'Manifest')


def new_ones(text):
    """{code: dict} of the 32 later beings."""
    out = {}
    part = md.section(text, 'Die 32 neuen Wesen')
    for title, body in md.sections(part, 3):
        letter, family = title.split(None, 1)
        for m in re.finditer(r'^\*\*([A-Z]\d+) (.+?)\*\*(.*)\n((?:- .*(?:\n|$))+)', body, re.M):
            head = [x.strip() for x in m.group(3).split('·') if x.strip()]
            d = {'code': m.group(1), 'name': m.group(2), 'letter': letter, 'family': family, 'kind': head[0], 'size': next((x for x in head if re.fullmatch(r'[\d,.]+ m', x)), ''),
                 'effort': next((x[8:] for x in head if x.startswith('Aufwand ')), ''), 'unknown': 'kein Vorbild bekannt' in m.group(3), 'words': {}}
            for line in m.group(4).strip().split('\n'):
                for name, value in re.findall(r'(?:^- |(?<=[.;!?)] ))([A-ZÄÖÜ][\wäöüß]*(?: [A-Za-zäöüß]+){0,3}(?: \([\w, ]+\))?): (.*?)(?=(?<=[.;!?)] )(?:Bewegung|Treffer|Ohne Kampf|Nähe zu Bekanntem): |$)', line):
                    d['words'][name] = value.strip()
            out[d['code']] = d
    return out


def first_ones(catalog, archive, check):
    """{code: dict} of the first 56: the original table, the changes after drawing, the check and the verdict."""
    out = {}
    skeleton = {md.clean(r['Kürzel']): r['Familie'] for r in md.table(md.section(archive, 'Skelettfamilien'), 'Kürzel', 'Familie')}
    for title, body in md.sections(md.section(archive, 'Katalog'), 3):
        m = re.match(r'([A-G])\.\s+(.*)', title)
        if not m:
            continue
        for r in md.table(body, 'Nr', 'Name', 'Spielidee'):
            code = md.clean(r['Nr.']).replace('★', '').strip()
            out[code] = {'code': code, 'name': md.clean(r['Name']), 'letter': m.group(1), 'family': md.clean(m.group(2)), 'outline': r['Umriss und Material'], 'walk': r['Gang'], 'idea': r['Spielidee'],
                         'skeleton': ' und '.join(skeleton.get(x, x) for x in md.clean(r['F']).split('/')), 'change': r['Verwandlung']}
    for r in md.table(md.section(md.section(archive, 'Katalog'), 'Geschärft', 3), 'Nr', 'Verwandlung jetzt'):
        if md.clean(r['Nr.']) in out:
            out[md.clean(r['Nr.'])].update(change=r['Verwandlung jetzt'], sharpened=r['Änderung und Grund'])
    for head, rows in md.tables(check):
        names = [md.clean(h) for h in head]
        if 'kann nicht' in names:
            for r in (dict(zip(names, x)) for x in rows):
                if md.clean(r['Nr.']) in out:
                    out[md.clean(r['Nr.'])].update(cannot=r['kann nicht'], effort=md.clean(r['Aufwand']), yes=md.clean(r['Ja']), change=r['Verwandlung'], near=md.clean(r['nächster Umriss']))
    for r in md.table(md.section(catalog, 'Urteil über die ersten 56'), 'Name', 'Urteil'):
        code = md.clean(r[''])
        if code in out:
            out[code].update(verdict=md.clean(r['Urteil']), human=md.clean(r['menschlich']), differs=r['spielt anders'], reason=r['Grund'])
    return out


def pilots(catalog):
    part = md.section(catalog, 'Empfehlung: acht Piloten')
    return {md.clean(r['']): r for r in md.table(part, 'Pilot', 'Warum dieses Wesen')}


def concepts(c):
    text = c.document('CHARACTER_DIVERSITY_CATALOG.md')
    archive, check = c.document('archiv/CHARACTER_AND_TRANSFORMATION_CONCEPTS.md'), c.document('figuren/PRUEFTABELLE.md')
    if not text:
        return
    new, old, chosen = new_ones(text), first_ones(text, archive, check), pilots(text)
    effort = dict(re.findall(r'\*\*(\d)\*\* ([^·\n]+)', check))
    picture = {r.split('/')[1].split('_')[0]: r for r in c.files['dokumente'] if re.fullmatch(r'figuren/[A-Z]\d+_[^/]+\.jpg', r)}
    limits = md.section(text, 'Grenzen')
    c.add('figuren-konzepte', 'figuren', 'eintrag', 'Alle Entwürfe für neue Figuren', media=c.media('dokumente', 'figuren/uebersicht_1.jpg'), origin='konzept', stage='geplant', sort=1, base='Docs/OverhaulV2',
          summary=f'{len(old)+len(new)} Entwürfe: die ersten {len(old)} und {len(new)} spätere. Keiner davon ist im Spiel. Welche gebaut werden, entscheidest du.',
          body='\n\n'.join(x for x in (md.section(text, 'Das Wichtigste'), '## Empfehlung\n\n'+md.section(text, 'Empfehlung: acht Piloten'), '## Was die neuen Wesen vom Bau verlangen\n\n'+md.section(text, 'Was die neuen Wesen'), '## Grenzen\n\n'+limits) if x),
          data={'path': 'Docs/OverhaulV2/figuren/uebersicht_1.jpg', 'facts': facts(('Entwürfe', len(old)+len(new)), ('Erste Runde', len(old)), ('Spätere', len(new)), ('Im Spiel', '0'))}, tags=['Entwürfe'])
    families = {}
    for d in [*old.values(), *new.values()]:
        families.setdefault(d['letter'], (d['family'], []))[1].append(d['code'])
    for n, (letter, (family, codes)) in enumerate(families.items()):
        c.add(f'familie-{letter.lower()}', 'figuren', 'eintrag', f'Familie {letter}: {family}', media=c.media('dokumente', f'figuren/familie_{letter}.jpg'), origin='konzept', stage='geplant', sort=10+n,
              summary=f'{len(codes)} Entwürfe auf einem Blatt, aus der {"zweiten Runde" if letter in "HJKLMNP" else "ersten Runde"}.', parent='figuren-konzepte',
              data={'family': family, 'code': letter, 'group': 'ansichten'}, tags=['Entwürfe', family])
    n = 100
    for code, d in old.items():
        n += 1
        w = [('Umriss und Material', d['outline']), ('Gang', d['walk']), ('Spielidee', d['idea']), ('Spielt anders, weil', d.get('differs')), ('Verwandlung', d.get('change')), ('Kann nicht', d.get('cannot')),
             ('Beim Zeichnen geändert', d.get('sharpened'))]
        body = '\n\n'.join(f'**{k}:** {v}' for k, v in w if v and md.clean(v) not in ('', '-', '–'))
        body += f'\n\n## Urteil\n\n**{VERDICT.get(d.get("verdict"), d.get("verdict") or "offen")}.** {d.get("reason", "")}'
        body += extra(code, chosen)
        body += '\n\n**Größe:** Für die ersten 56 Entwürfe steht in den Unterlagen keine Größe in Metern. Einen Eindruck geben der [Größenvergleich](groessenvergleich.jpg) und die [Größentafel](groessentafel.jpg).'
        add(c, d, n, body, picture, [('Runde', 'eine der ersten 56'), ('Urteil', VERDICT.get(d.get('verdict'), d.get('verdict'))), ('Körper', HUMAN.get(d.get('human'))), ('Skelett', d['skeleton']),
            ('Aufwand', f'{d.get("effort")} von 4: {md.clean(effort.get(d.get("effort"), "")).split(":")[0]}' if d.get('effort') else None), ('Prüffragen mit Ja', f'{d["yes"]} von 6' if d.get('yes') else None), ('Nächster Umriss', d.get('near'))],
            md.short(d['idea'], 200), ['Erste 56', VERDICT.get(d.get('verdict'))], code in chosen)
    for code, d in new.items():
        n += 1
        w = d['words']
        carry = next((k for k in w if k.startswith('Tragen')), None)
        body = '\n\n'.join(f'**{k}:** {v}' for k, v in w.items())+extra(code, chosen)
        ways = re.findall(r'\w+', carry[7:]) if carry else []
        add(c, d, n, body, picture, [('Runde', 'eines der 32 späteren Wesen'), ('Art', d['kind']), ('Größe', d['size']), ('Aufwand', f'{d["effort"]} von 4' if d['effort'] else None), ('Trägt Ausrüstung als', ', '.join(ways)),
            ('Vorbild', 'keines bekannt' if d['unknown'] else w.get('Nähe zu Bekanntem'))], md.short(w.get('Fähigkeiten') or w.get('Umriss') or MISSING, 200), ['Neue Wesen', d['kind']], code in chosen)


def extra(code, chosen):
    if code not in chosen:
        return ''
    r = chosen[code]
    return f'\n\n## Vorschlag für den Anfang\n\n**Warum dieses Wesen:** {r["Warum dieses Wesen"]}\n\n**Prüft im Spiel:** {r["Prüft im Spiel"]}\n\n[Ansichten](pilot_{code}_ansichten.jpg) · [Verwandlung](pilot_{code}_verwandlung.jpg) · [Im Maßstab](piloten_massstab.jpg)'


def add(c, d, n, body, picture, values, summary, tags, first):
    media = c.media('dokumente', picture.get(d['code'], ''))
    size = md.number(d.get('size') or '')
    c.add(f'figur-{d["code"].lower()}', 'figuren', 'eintrag', d['name'], media=media, origin='konzept', stage='geplant', summary=summary, body=body, base='Docs/OverhaulV2/figuren', sort=n, parent=f'familie-{d["letter"].lower()}',
          tags=['Entwürfe', d['family'], *tags, *(['Empfohlen'] if first else [])], data={'family': d['family'], 'code': d['code'], 'size_m': size, 'facts': facts(*values)})


GAME = [  # id, model in the Atelier, picture of the model, words in the story table, group
    ('spiel-juno', 'heroes/juno', None, 'Juno Varr', 'Menschen im Spiel'), ('spiel-halcyon', None, None, 'Halcyon', 'Menschen im Spiel'), ('spiel-ondra', 'heroes/ondra', None, 'Ondra', 'Menschen im Spiel'),
    ('spiel-teo', 'heroes/teo', None, 'Teo Marsh', 'Menschen im Spiel'), ('spiel-rook', 'heroes/rook', None, 'Rook', 'Menschen im Spiel'), ('gegner-postmeister', 'heroes/cindermail', None, 'Aurel Vane', 'Gegner im Spiel'),
    ('gegner-trooper', 'heroes/trooper_a', None, None, 'Gegner im Spiel'), ('gegner-breacher', 'heroes/trooper_b', None, None, 'Gegner im Spiel'), ('gegner-marksman', 'heroes/trooper_c', None, None, 'Gegner im Spiel'),
    ('gegner-engineer', None, None, None, 'Gegner im Spiel'), ('gegner-messinghund', 'creatures/brass_hound', 'brass_hound', None, 'Gegner im Spiel'), ('gegner-fold-geist', 'creatures/fold_wraith', 'fold_wraith', None, 'Gegner im Spiel'),
    ('gegner-huscher', 'creatures/px_skitter', 'px_skitter', None, 'Gegner im Spiel'), ('gegner-lanzer', 'creatures/px_lancer', 'px_lancer', None, 'Gegner im Spiel'), ('gegner-drachen', 'creatures/px_kite', 'px_kite', None, 'Gegner im Spiel'),
    ('gegner-huene', 'creatures/px_brute', 'px_brute', None, 'Gegner im Spiel'), ('gegner-cinder-waechter', 'creatures/cinder_warden', 'cinder_warden', None, 'Gegner im Spiel'),
    ('gegner-cinder-hornisse', 'creatures/cinder_hornet', 'cinder_hornet', None, 'Gegner im Spiel'), ('gegner-mawgrid', 'creatures/mawgrid', 'mawgrid', None, 'Gegner im Spiel'),
    ('spiel-motte', 'creatures/motte', 'motte', None, 'Begleiter im Spiel'), ('spiel-motte-8-bit', 'creatures/motte_pixel', 'motte_pixel', None, 'Begleiter im Spiel'),
]
NAMES = {'spiel-juno': 'Juno Varr', 'spiel-halcyon': 'Halcyon, die Stimme im Anzug', 'spiel-ondra': 'Ondra', 'spiel-teo': 'Teo Marsh', 'spiel-rook': 'Captain Ilse Rook', 'gegner-postmeister': 'Der Postmeister, Aurel Vane',
         'gegner-trooper': 'Schütze des Syndikats', 'gegner-breacher': 'Brecher des Syndikats', 'gegner-marksman': 'Scharfschütze des Syndikats', 'gegner-engineer': 'Techniker des Syndikats',
         'gegner-messinghund': 'Messinghund', 'gegner-fold-geist': 'Fold-Geist', 'gegner-huscher': 'Huscher', 'gegner-lanzer': 'Lanzer', 'gegner-drachen': 'Drachen', 'gegner-huene': 'Hüne', 'gegner-cinder-waechter': 'Cinder-Wächter',
         'gegner-cinder-hornisse': 'Cinder-Hornisse', 'gegner-mawgrid': 'Mawgrid', 'spiel-motte': 'Motte', 'spiel-motte-8-bit': 'Motte, 8 Bit'}
FIRST = {  # picture of the entry when there is no single model picture
    'spiel-juno': ('runde', r'show/\d+_showroom_form_civilian\.png'), 'spiel-halcyon': ('runde', r'city/\d+_showroom_halcyon\.png'), 'gegner-postmeister': ('runde', r'postmaster/\d+_post_enter\.png'),
    **{'gegner-'+x: ('vorschau', r'v2/figuren_v2_syndikat\.jpg') for x in ('trooper', 'breacher', 'marksman')},
    'gegner-engineer': ('runde', r'holds/hold_enemy_Engineer\.jpg'), 'spiel-teo': ('runde', r'campaign/\d+_ch2_teo\.png'),
}


ATTACKER = {'gegner-huscher': 'skitter', 'gegner-lanzer': 'lancer', 'gegner-drachen': 'kite', 'gegner-huene': 'brute', 'gegner-cinder-waechter': 'warden', 'gegner-cinder-hornisse': 'hornet', 'gegner-trooper': 'trooper', 'gegner-breacher': 'breacher',
            'gegner-marksman': 'marksman', 'gegner-engineer': 'engineer', 'gegner-messinghund': 'hound', 'gegner-fold-geist': 'wraith', 'gegner-postmeister': 'postmaster', 'gegner-mawgrid': 'mawgrid'}
ATTACK = {'leap': 'Sprung', 'charge': 'Ansturm', 'volley': 'Salve', 'dive': 'Sturzflug', 'slam': 'Bodenschlag', 'throw': 'Wurf', 'burst': 'Feuerstoß', 'missile': 'Rakete', 'blast': 'Schrotschuss', 'bash': 'Stoß', 'shot': 'gezielter Schuss', 'grenade': 'Granate',
          'pistol': 'Pistole', 'pounce': 'Anspringen', 'breath': 'Feueratem', 'cut': 'Schnitt', 'marks': 'Zeichen am Boden', 'stamp': 'Stempel', 'sweep': 'Rundschlag', 'lunge': 'Ausfallschritt', 'cards': 'Karten', 'beam': 'Strahl', 'post': 'Postsendung',
          'vent': 'Dampfstoß', 'bite': 'Biss', 'stomp': 'Stampfen', 'tail': 'Schwanzschlag', 'rain': 'Regen'}
SORT = {'Melee': 'Nahkampf', 'Ranged': 'Fernkampf', 'Area': 'Fläche', 'Heavy': 'schwer', 'Grab': 'Griff'}


def attacks(c):
    """{who: [row]} as the test robot measured them in the last round."""
    m = c.media('runde', 'signs/attacks.csv')
    out = {}
    for r in reports.rows(m.path) if m else ():
        who, what = r['attack'].split('.')
        out.setdefault(who, []).append((ATTACK.get(what, what), r))
    return out, m


def measured(text):
    return text.replace('.', ',')+' s' if re.fullmatch(r'[\d.]+', text or '') else 'nicht gemessen'


def attack_table(rows, shown):
    lines = ['## Angriffe', '', '| Angriff | Art | angekündigt vorher | Schaden | abwehrbar | blockbar |', '|---|---|---|---|---|---|']
    for name, r in rows:
        lines.append(f'| {name} | {SORT.get(r["kind"], r["kind"])} | {measured(r["mean s"])} | {r["damage"]} | {"ja" if r["can be parried"] == "yes" else "nein"} | {"ja" if r["can be blocked"] == "yes" else "nein"} |')
    return '\n'.join(lines)+f'\n\nGemessen vom Prüfprogramm, Datei `{shown}`. „Angekündigt vorher“ ist der Mittelwert der gemessenen Zeit zwischen Ansage und Treffer.'


def in_game(c):
    story = (c.sources.folder('handbuch')/'Story.md')
    people = {md.clean(r['Figur']): r for r in md.table(md.read(story), 'Figur', 'Wer', 'Ton')} if story.is_file() else {}
    rooms = c.game.showroom()
    fights, table = attacks(c)
    c.add('figuren-spiel', 'figuren', 'eintrag', 'Figuren, Gegner und Wesen im Spiel', media=c.media('vorschau', 'v2/figuren_v2_besetzung.jpg'), stage='implementiert', sort=2,
          summary='Wer heute im Spiel vorkommt. Bilder aus dem Spiel und gerenderte Modelle sind einzeln gekennzeichnet.', tags=['Im Spiel'], data={'family': 'Im Spiel'})
    for n, (id, model, picture, person, family) in enumerate(GAME):
        media = c.media('vorschau', f'creature_{picture}.png') if picture else c.find(*FIRST[id]) if id in FIRST else None
        name, text = (rooms[model][1:] if model in rooms else ('', ''))
        r = people.get(person)
        body = '\n\n'.join(x for x in (f'**Wer:** {r["Wer"]}\n\n**Ton:** {r["Ton"]}' if r else '', f'**Im Atelier:** {name}. {text}' if name else '', attack_table(fights[ATTACKER[id]], table.shown) if ATTACKER.get(id) in fights else '') if x)
        c.add(id, 'figuren', 'eintrag', NAMES[id], media=media, origin=None if media else 'text', stage='implementiert', sort=20+n, parent='figuren-spiel', summary=(md.clean(r['Wer']) if r else text) or MISSING,
              body=body or MISSING, version=c.version if not picture else None, tags=['Im Spiel', family], data={'family': family, 'facts': facts(('Figur in der Geschichte', 'ja' if r else None), ('Einzelbild', None if media else 'fehlt noch'))})
    c.add('spiel-eigene-figur', 'figuren', 'eintrag', 'Eigene Figur aus dem Editor', media=c.find('runde', r'person/\d+_person_base_f1\.png'), stage='implementiert', sort=45, parent='figuren-spiel',
          summary='Statt Juno kann man eine eigene Person spielen. Vier Grundfiguren, dazu Gesicht, Haare und Kleidung.' if c.files['runde'] else MISSING, tags=['Im Spiel'], data={'family': 'Menschen im Spiel'})


def up(text):
    return text[:1].upper()+text[1:]


def beings(c):
    """The bodies of the pilots. They stand in the Atelier only, not in the ordinary game."""
    table = md.table(c.document('daten/pilot_A.md'), 'Wesen', 'Bewegung', 'Antwort')
    rows = {md.clean(r['Wesen']): r for r in table}
    fight = {md.clean(r['Wesen']): r for r in md.table(c.document('daten/pilot_B.md'), 'Wesen', 'benutzt')}
    used = md.table(c.document('daten/pilot_F.md'), 'Fähigkeit', 'Wesen')
    n = 60
    c.add('figuren-pilotwesen', 'figuren', 'eintrag', 'Wesen aus den Piloten', media=c.find('runde', r'pilota/\d+_lineup\.png'), stage='teilweise', sort=3,
          summary='Erste Körper ohne Menschenform, im Atelier spielbar. Im normalen Spiel kommen sie nicht vor.', tags=['Pilot'], data={'family': 'Wesen aus den Piloten'})
    for b in c.game.bodies():
        n += 1
        name = b['Name']
        r, f = rows.get(name), fight.get(name)
        media = c.find('runde', rf'pilota/\d+_portrait_{name}\.png') or {'Gimbal': c.find('runde', r'pilotb/\d+_Gimbal_stitchline\.png'), 'Tor': c.find('runde', r'pilotg/\d+_sizes\.png')}.get(name)
        abilities = [md.clean(next(iter(x.values()))) for x in used if md.clean(x['Wesen']).startswith(name)]
        lines = [f'**{k}:** {r[k]}' for k in ('Art', 'Größe, Masse', 'Tempo', 'Bewegung', 'Antwort auf einen Treffer') if r and r.get(k)]
        if f:
            lines.append(f'**Im Kampf (Pilot B):** benutzt {f["benutzt"]}, Schaden allein in 20 s: {f["Schaden allein in 20 s"]}')
        height, mass = f'{b["Height"]:g}'.replace('.', ','), f'{b["Mass"]:,.0f}'.replace(',', '.') if b['Mass'] >= 1 else f'{b["Mass"]:g}'.replace('.', ',')
        c.add(f'wesen-{b["Id"]}', 'figuren', 'eintrag', name, media=media, origin=None if media else 'text', stage='teilweise', sort=n, parent='figuren-pilotwesen',
              summary=(f'{up(md.clean(r["Art"]))}. {up(md.clean(r["Bewegung"]))}.' if r else f'{md.clean(f["Art"])}, aus Pilot B.' if f else 'Steinriese, aus den Piloten B, F und G.' if b['Id'] == 'tor' else MISSING),
              body='\n\n'.join(lines) or f'**Größe:** {height} m, {mass} kg', tags=['Pilot', 'Wesen aus den Piloten'], data={'family': 'Wesen aus den Piloten', 'size_m': b['Height'],
              'facts': facts(('Größe', f'{height} m'), ('Masse', f'{mass} kg'), ('Fähigkeiten', ', '.join(abilities)), ('Stand', 'nur im Atelier, nicht im normalen Spiel'))})


def build(c):
    concepts(c)
    in_game(c)
    beings(c)


__all__ = ['build', 'new_ones', 'first_ones', 'bullet']
