"""The ways into the game: today's opening, the six proposals, the recommendation. Every picture of a sequence is a content of its own."""
import re

from .. import md
from ..catalog import facts, without_pictures

DOC, BASE = 'NEW_PLAYER_EXPERIENCE.md', 'Docs/OverhaulV2'
STEP = re.compile(r'^\s*(\d+)\.\s*!\[([^\]]*)\]\(([^)]+)\)[^\n]*\((Entwurf|echtes Spielbild)\)', re.M)


def marks(text):
    """{first word group of the row: {criterion: mark}}"""
    return {md.clean(r['Einstieg']): {k: md.clean(v) for k, v in r.items() if k != 'Einstieg'} for r in md.table(md.section(text, 'Vergleich'), 'Einstieg', 'Verständlich', 'Summe')}


def proposals(text):
    """[(number, name, motif, body)]"""
    out = []
    for title, body in md.sections(text, 2):
        m = re.match(r'(\d)\.\s+„([^“]+)“:\s*(.*)', title)
        if m:
            out.append((int(m.group(1)), m.group(2), m.group(3), body))
    return out


def judged(m):
    """Strong and weak sides straight from the marks."""
    good = [f'{k} ({v})' for k, v in m.items() if k != 'Summe' and v in '45']
    bad = [f'{k} ({v})' for k, v in m.items() if k != 'Summe' and v in '12']
    return ', '.join(good) or 'keine Note über 3', ', '.join(bad) or 'keine Note unter 3'


def compare(m, answers, words):
    out = [{'name': k, 'value': f'{v} von 5' if k != 'Summe' else f'{v} von 35'} for k, v in m.items()]
    if words:
        out.append({'name': 'Neue Wörter in zehn Minuten', 'value': words})
    return out+[{'name': k, 'value': md.short(answers[k], 160)} for k in ('Aufwand', 'Erste Wahl', 'Erster Kampf', 'Erstes Staunen', 'Technik') if answers.get(k)]


def build(c):
    text = c.document(DOC)
    if not text:
        return
    note = marks(text)
    weak = re.findall(r'^- „([^“]+)“ (.*)$', md.section(text, 'Vergleich'), re.M)
    today = next((v for k, v in note.items() if k.startswith('Heutige')), {})
    good, bad = judged(today)
    steps = re.search(r'\*\*(\w+ Schritte in [\d:]+ Minuten)\.?\*\*', text)
    long = f' {steps[1][:1].upper()+steps[1][1:]}, von einem Testspieler ohne Pausen gespielt.' if steps else ''
    c.add('einstieg-heute', 'einstiege', 'eintrag', 'Heute: Eröffnung mit Flug und Mawgrid', media=c.find('runde', r'opening/\d+_flight\.png') or c.media('dokumente', 'bilder/eroeffnung.jpg'), stage='implementiert', sort=1, base=BASE,
          summary=f'So beginnt das Spiel heute.{long} Laut Untersuchung zu viel auf einmal.', body='**Stark:** '+good+'\n\n**Schwach:** '+bad+'\n\n## Warum er überfordert\n\n'+without_pictures(md.section(text, 'Warum er überfordert')),
          tags=['Im Spiel'], data={'compare': compare(today, {}, None), 'facts': facts(('Stand', 'im Spiel'), ('Summe der Noten', today.get('Summe')))})
    common = md.section(text, 'Was für alle sechs gilt')
    for n, name, motif, body in proposals(text):
        m = next((v for k, v in note.items() if k.startswith(f'{n} ')), {})
        answers = {k: v for k, v in md.pairs(body)}
        good, bad = judged(m)
        words = re.search(r'Neue Wörter zusammen: (\d+)', body)
        steps = STEP.findall(body)
        side = next((t for k, t in weak if k == name), '')
        plain = re.sub(r'\n\*\*Bilderfolge\*\*.*', '', body, flags=re.S)
        whole = f'**Stark:** {good}\n\n**Schwach:** {bad}'+(f'\n\n**Kurz gesagt:** {side[:1].upper()+side[1:]}' if side else '')+'\n\n## Handlung und Ablauf\n\n'+plain+'\n\n## Was für alle sechs gilt\n\n'+common
        first = next((s for s in steps if s[3] == 'Entwurf'), steps[0] if steps else None)
        c.add(f'einstieg-{n}', 'einstiege', 'eintrag', f'{n}. {name}', media=c.media('dokumente', first[2]) if first else None, origin='konzept', stage='geplant', sort=1+n, summary=f'{motif[:1].upper()+motif[1:]}. '+md.short(md.intro(body), 180), body=whole, base=BASE,
              tags=['Vorschlag'], data={'path': f'{BASE}/einstiege/einstieg-{n}', 'code': str(n), 'compare': compare(m, answers, words.group(1) if words else None),
              'facts': facts(('Stand', 'Vorschlag, nicht gebaut'), ('Aufwand', md.clean(answers.get('Aufwand', ''))), ('Risiken', md.clean(answers.get('Risiken', ''))), ('Muss neu entstehen', md.clean(answers.get('Muss neu entstehen', ''))))})
        for number, words, picture, kind in steps:
            media = c.media('dokumente', picture)
            real = kind != 'Entwurf'
            if media:
                c.add(f'einstieg-{n}-bild-{number}', 'einstiege', 'bild', f'{name}, Bild {number}', media=media, origin='spielbild' if real else 'konzept', stage='implementiert' if real else 'geplant', summary=md.clean(words), parent=f'einstieg-{n}', sort=int(number),
                      tags=['Bilderfolge', 'echtes Spielbild' if real else 'Entwurf'], data={'group': 'ablauf'})
    best = {k: v for k, v in note.items() if k.startswith('Empfehlung')}
    part = md.section(text, 'Empfehlung')
    last = list(best.values())[-1] if best else {}
    title = next((md.clean(t) for t, _ in md.sections(text, 2) if md.clean(t).startswith('Empfehlung')), 'Empfehlung')
    c.add('einstieg-empfehlung', 'einstiege', 'eintrag', title, media=c.media('dokumente', 'einstiege/e6_1_briefkasten.jpg'), origin='konzept', stage='geplant', sort=9, summary=md.short(md.intro(part), 230),
          body=part+'\n\n## Was du entscheiden musst\n\n'+md.section(text, 'Was du entscheiden musst'), base=BASE, tags=['Vorschlag', 'Empfehlung'], data={'compare': compare(last, {}, None), 'facts': facts(*((k, f'{v["Summe"]} von 35') for k, v in best.items()))})


__all__ = ['build', 'marks', 'proposals']
