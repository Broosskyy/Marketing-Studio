"""The seven pilots: the whole report as text, the answer so far, the last test round, what follows for the plan."""
import re

from .. import md, reports
from ..catalog import facts

PARTS = {'A': ['pilota'], 'B': ['pilotb'], 'C': ['realms'], 'D': ['matter', 'matterbench'], 'E': ['pilote'], 'F': ['pilotf'], 'G': ['pilotg']}
FIRST = {'A': r'pilota/\d+_lineup\.png', 'B': r'pilotb/\d+_together\.png', 'C': r'realms/\d+_pebble_round\.png', 'D': r'matter/\d+_bridge\.png', 'E': r'pilote/\d+_wide_A_midday\.png', 'F': r'pilotf/\d+_rootrise_2_act\.png', 'G': r'pilotg/\d+_sizes\.png'}


def last_round(c, parts):
    """One sentence per part of the last test round. A report from before the build is called that."""
    built = reports.built(c.sources.project/'Unity')
    out = []
    for p in parts:
        r = c.report(p)
        if not r or not r.done:
            out.append(f'{p}: in der letzten Runde kein fertiger Bericht')
            continue
        old = ', vor dem jüngsten Build gelaufen' if built and r.time < built else ''
        out.append(f'{p}: {r.passed} bestanden, {r.failed} fehlgeschlagen, {r.errors} Fehler ({reports.day(r.time)}{old})')
    return out


def build(c):
    overview = {md.clean(r['Pilot'])[0]: r for r in md.table(c.document('MULTIVERSE_PILOT_PROJECTS.md'), 'Pilot', 'Antwort bisher')}
    plan = {md.clean(r['Pilot'])[0]: r for r in md.table(c.document('IMPLEMENTATION_ROADMAP.md'), 'Pilot', 'Folge für den Plan')}
    missing = re.search(r'\*\*Was noch kein Pilot zeigt:\*\*.*', c.document('MULTIVERSE_PILOT_PROJECTS.md'))
    for n, letter in enumerate('ABCDEFG'):
        text = c.document(f'daten/pilot_{letter}.md')
        if not text:
            continue
        o, p = overview.get(letter, {}), plan.get(letter, {})
        name = md.clean(o.get('Pilot', letter))[2:].strip()
        not_proven = md.labelled(text, 'Was es nicht beweist') or md.labelled(text, 'Nicht geprüft')
        report = re.sub(r'^# .*\n+', '', text)
        lines = ['## Was geht und was nicht', '**Geht:** im Atelier ausprobieren, dort steht der Pilot zum Spielen bereit.', '**Geht nicht:** im normalen Spiel ist nichts davon erreichbar. Ein Pilot beantwortet eine technische Frage und ist kein fertiger Inhalt.']
        if p:
            lines.append(f'**Bestanden, wenn:** {p["Bestanden, wenn"]}. **Ergebnis:** {p["Ergebnis"]}.')
            lines.append(f'**Nächster Schritt:** {p["Folge für den Plan"]}.')
        lines.append('**Letzte Prüfrunde:** '+'. '.join(last_round(c, PARTS[letter]))+'.')
        lines += ['## Bericht', re.sub(r'^## ', '### ', report, flags=re.M).strip()]
        if missing:
            lines.append(missing.group(0))
        c.add(f'pilot-{letter.lower()}', 'piloten', 'eintrag', f'Pilot {letter}: {name}' if name else f'Pilot {letter}', media=c.find('runde', FIRST[letter]), origin='demonstrator', stage='teilweise', sort=1+n,
              summary=md.clean(o.get('Antwort bisher', '')) or md.headline(text), body='\n\n'.join(lines), judge=[md.clean(o.get('Antwort bisher', '')), report], tags=['Pilot', name], captured=reports.iso(c.changed(c.docs/f'daten/pilot_{letter}.md')),
              data={'path': f'Docs/OverhaulV2/daten/pilot_{letter}.md', 'code': letter, 'family': 'Piloten', 'facts': facts(('Frage', md.clean(md.labelled(text, 'Frage'))), ('Im Atelier', 'spielbar'), ('Im normalen Spiel', 'nicht erreichbar'),
                    ('Nicht bewiesen', md.short(not_proven, 220)), ('Nächster Schritt', md.clean(p.get('Folge für den Plan', ''))))})
        c.caption('Docs/OverhaulV2/daten', text)


__all__ = ['build', 'last_round']
