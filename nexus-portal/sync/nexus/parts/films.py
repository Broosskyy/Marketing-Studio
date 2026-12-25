"""Groups of pictures from the running game, the chapters of the campaign, and all films cut into scenes."""
import re
import wave

from .. import md, reports
from ..catalog import MISSING, facts

FPS = 30
FIGHT = 'aufgehoben/shots_fight/video/'
MOTION = 'aufgehoben/shots_motion/'
# first scene of the cut list, scene behind the last one, id, title, text, part of the portal
SCENES = [('juno walks', 'suit up', 'juno', 'Juno zu Fuß', 'Gehen, Laufen, Sprinten, Rutschen, Springen und Schleichen ohne Anzug.', 'medien'),
          ('suit up', 'halcyon runs', 'anzug', 'Der Anzug legt sich an', 'Junos Verwandlung in HALCYON, mit Ton.', 'faehigkeiten'),
          ('halcyon runs', 'blade', 'halcyon', 'HALCYON läuft, weicht aus und schießt', 'Bewegung im Anzug und Schusswaffe gegen Gegner.', 'medien'),
          ('blade', 'flight', 'klinge', 'Nahkampf mit der Klinge', 'Schlagfolge gegen Gegner, mit Ton.', 'faehigkeiten'),
          ('flight', 'dive to the ground', 'flug', 'Flug', 'Abheben und Flug zwischen den Häusern, mit Ton.', 'faehigkeiten'),
          ('dive to the ground', 'boss', 'sturz', 'Sturz auf den Boden', 'Angriff aus der Luft, mit Ton.', 'faehigkeiten'),
          ('boss', None, 'boss', 'Kampf gegen den Postmeister', 'Der Boss des sechsten Kapitels, mit Ton.', 'medien')]
BODIES = [('juno idle', 'halcyon idle', 'juno', 'Juno'), ('halcyon idle', 'basalt idle', 'halcyon', 'HALCYON'), ('basalt idle', 'juno climb run up', 'basalt', 'BASALT')]
MORE = [('juno climb run up', 'halcyon climb run up', 'juno', 'Juno'), ('halcyon climb run up', 'basalt climb run up', 'halcyon', 'HALCYON'), ('basalt climb run up', None, 'basalt', 'BASALT')]


def cuts(media):
    """{scene: second}"""
    return {r['scene'].strip(): reports.value(r, 'first picture')/FPS for r in reports.rows(media.path)} if media else {}


def single(c, source, folder):
    """A film that lies there as single pictures, as (first picture, spec), else None."""
    numbers = sorted(int(m.group(1)) for m in (re.fullmatch(re.escape(folder)+r'/film_(\d{4})\.jpg', rel) for rel, x in c.files.get(source, {}).items() if hasattr(x, 'match')) if m)
    if len(numbers) < 300 or numbers[-1]-numbers[0] != len(numbers)-1:
        return None
    first = c.media(source, f'{folder}/film_{numbers[0]:04d}.jpg')
    # A longer recording that lay here before leaves its last pictures behind. They are older than the first one of this film.
    began = first.time-1
    numbers = numbers[:next((k for k, n in enumerate(numbers) if (first.path.parent/f'film_{n:04d}.jpg').stat().st_mtime < began), len(numbers))]
    return first, {'frames': first.path.parent/'film_%04d.jpg', 'number': numbers[0], 'count': len(numbers), 'fps': FPS}


def heard(files):
    """Seconds of sound in all files together."""
    total = 0
    for f in files:
        with wave.open(str(f), 'rb') as w:
            total += w.getnframes()/w.getframerate()
    return total


def groups(c):
    def one(id, title, picture, text, sort, **more):
        c.add(id, 'medien', 'eintrag', title, media=picture, stage=more.pop('stage', 'implementiert'), sort=sort, summary=text, data={'family': more.pop('family', 'Aufnahmen aus dem Spiel')}, **more)
    one('medien-bewegung', 'Bewegung', c.find('runde', r'moves/\d+_vault\.png'), 'Einzelbilder, Bildstreifen und Filme der Bewegungen im Spiel.', 1)
    one('medien-kamera', 'Kamera', c.find('runde', r'cameraviews/\d+_mode_explore\.png'), 'Jede Situation der Kamera als Bild: Erkunden, Sprint, Flug, Zielen, Kampf, Boss, Räume und verschiedene Körpergrößen.', 2)
    one('medien-vier-k', '4K-Aufnahmen', c.find('runde', r'uhd/uhd_plaza_center_13\.jpg'), 'Orte in 3840 × 2160 Bildpunkten. Zum Hineinzoomen das Original öffnen.', 3, tags=['4K'])
    one('medien-freies-spiel', 'Freies Spiel und zusammen spielen', c.find('runde', r'play/\d+_race\.png'), 'Rennen, Spielhalle und weitere Spielarten. Zusammen spielen ist nur mit mehreren Fenstern auf einem Rechner geprüft.', 4)
    one('medien-menues', 'Menüs und Anzeigen', c.find('runde', r'(menus|modes)/\d+_menu_title\.png'), 'Bildschirme aus dem laufenden Spiel.', 5)


def chapters(c):
    text = c.document('../Story.md')
    c.caption('Docs', text)
    people = md.table(text, 'Figur', 'Wer', 'Ton')
    effects = md.table(text, 'Entscheidung', 'Folge')
    for r in md.table(text, 'Kapitel', 'Was man tut'):
        number, _, name = md.clean(r['Kapitel']).partition(' ')
        media = c.find('runde', rf'chapter{number}/\d+_ch{number}_(?!summary).*\.png') if number != '1' else c.find('runde', r'opening/\d+_boss_intro\.png')
        body = f'**Was man tut:** {r["Was man tut"]}.\n\n**Bonusziel:** {r["Bonusziel"]}.\n\n**Entscheidung:** {r["Entscheidung"]}.'
        if number == '1':
            body += '\n\nDie Bilder dieses Kapitels stehen unter „Einstiege“, bei der heutigen Eröffnung.'
        report = c.report(f'chapter{number}')
        c.add(f'kapitel-{number}', 'medien', 'eintrag', f'Kapitel {number}: {name}', media=media, stage='implementiert', sort=10+int(number), summary=md.clean(r['Was man tut'])+'.', body=body, judge=[body], tags=['Kampagne'],
              data={'family': 'Kampagne', 'code': number, 'facts': facts(('Bonusziel', md.clean(r['Bonusziel'])), ('Entscheidung', md.clean(r['Entscheidung'])), ('Letzter Prüflauf', f'{report.passed} bestanden, {report.failed} fehlgeschlagen ({reports.day(report.time)})' if report and report.done else None))})
    side = md.section(text, 'Nebengeschichten', 3)
    c.add('nebengeschichten', 'medien', 'eintrag', 'Nebengeschichten und Folgen', media=c.find('runde', r'sidequests/\d+_sq1_nest\.png'), stage='implementiert', sort=20, summary='Vier kleine Geschichten neben der Kampagne und was deine Entscheidungen später ändern.', tags=['Kampagne'],
          body='\n\n'.join(x for x in (side, '## Ereignisse in der Stadt\n\n'+md.section(text, 'Ereignisse in der Stadt', 3), '## Folgen, die man sieht\n\n| Entscheidung | Folge |\n|---|---|\n'+'\n'.join(f'| {r["Entscheidung"]} | {r["Folge"]} |' for r in effects),
                                       '## Figuren\n\n| Figur | Wer | Ton |\n|---|---|---|\n'+'\n'.join(f'| {r["Figur"]} | {r["Wer"]} | {r["Ton"]} |' for r in people)) if x) or MISSING, data={'family': 'Kampagne'})


def fight(c):
    """The recording of the last round when it is complete, else the one that was saved earlier."""
    new = single(c, 'runde', 'film')
    if new:
        media, spec = new
        spec['sound'] = [m.path for m in (c.media('runde', 'film/film_a.wav'), c.media('runde', 'film/film.wav')) if m]
        at, when, where = cuts(c.media('runde', 'film/cuts.csv')), None, ('runde', media.relative)
        if abs(heard(spec['sound'])-spec['count']/FPS) > .5:
            c.problems.append(f'film-kampf: {spec["count"]/FPS:.0f} Sekunden Bild, aber {heard(spec["sound"]):.0f} Sekunden Ton')
    else:
        media = c.media('filme', FIGHT+'kampf_nachher_0.3.mp4')
        if not media:
            return
        spec, at, where = {'path': media.path}, cuts(c.media('filme', FIGHT+'cuts.csv')), ('filme', media.relative)
        # The saved film is a copy, the first one next to it carries the day of the recording.
        first = c.sources.folder('filme')/'fight_film.mp4'
        when = min(media.time, first.stat().st_mtime) if first.exists() else media.time
    note = ('Aufgenommen in der letzten Prüfrunde, mit Ton.' if new else f'Aufgenommen am {reports.day(when)}, während der Arbeit an 0.3, mit Ton. Bewegung, Griffe und Licht haben sich seitdem weiter geändert.')+' Text und Anzeigen sind auf Englisch gestellt. Von 0.2.4 gibt es keinen solchen Film, deshalb auch kein Vorher.'
    c.add('film-kampf', 'medien', 'video', 'Film: Bewegung, Anzug, Kampf und Boss', media=c.media(*where, {**spec, 'poster': .55}), captured=when, sort=30, summary='Knapp eine Minute aus dem laufenden Spiel, mit Ton.', body=note, tags=['Film', 'Mit Ton'])
    for n, (start, end, id, title, text, section) in enumerate(SCENES):
        if start not in at or (end and end not in at):
            c.problems.append(f'film-kampf: Die Szene {start} fehlt in der Schnittliste')
            continue
        cut = {**spec, 'start': at[start], 'end': at[end] if end else None, 'poster': .5}
        c.add(f'film-{id}', section, 'video', title, media=c.media(*where, cut), captured=when, sort=31+n, parent='film-kampf' if section == 'medien' else 'wirkungen', summary=text, body=note, tags=['Film', 'Mit Ton'], data={'group': 'szenen'})


def movement(c):
    """Old and new above each other in one film: both are the same camera run, so they stay in step."""
    old, new = single(c, 'filme', 'vorher_024/reel'), single(c, 'runde', 'reel')
    first, second = cuts(c.media('filme', 'vorher_024/reel/reel_scenes.csv')), cuts(c.media('runde', 'reel/reel_scenes.csv') if new else c.media('filme', MOTION+'reel/reel_scenes.csv'))
    if new:
        media, spec, where = *new, ('runde', new[0].relative)
    else:
        media = c.media('filme', MOTION+'video/bewegung_nachher_0.3.mp4')
        if not media:
            return
        spec, where = {'path': media.path}, ('filme', media.relative)
    order = list(first)
    for n, (start, end, id, name) in enumerate(BODIES):
        if not old or start not in first or start not in second:
            continue
        scenes = order[order.index(start):order.index(end)] if end in order else order[order.index(start):]
        stop = first[end] if end in first else old[1]['count']/FPS
        if any(abs((first[x]-first[start])-(second.get(x, -99)-second[start])) > .1 for x in scenes):
            c.problems.append(f'film-bewegung-{id}: Die Szenen beider Fassungen sind verschieden lang, der gemeinsame Film bleibt weg')
            continue
        both = {**old[1], 'start': first[start], 'end': stop, 'below': {**spec, 'start': second[start]}, 'words': ['0.2.4', c.version], 'poster': .16}
        c.add(f'film-bewegung-{id}', 'vergleiche', 'video', f'{name}: Bewegung vorher und nachher', media=c.media(*where, both), sort=21+n, parent='vergleich-bewegung', tags=['Film', 'Bewegung'], data={'group': 'szenen'},
              summary=f'Oben 0.2.4, unten {c.version}. Dieselbe Kamerafahrt, beide laufen gleichzeitig.', body='Reihenfolge: Stehen, Gehen, Laufen, Sprinten, Anhalten, Umdrehen, nach rechts, nach links, Zielen in alle Richtungen, Springen, Schleichen, Ausweichen, Nahkampf'+('' if id == 'juno' else ', Abheben, Flug, Bremsen')+'.\n\nOhne Ton aufgenommen.')
    for n, (start, end, id, name) in enumerate(MORE):
        if start in second and (not end or end in second):
            cut = {**spec, 'start': second[start], 'end': second[end] if end else None, 'poster': .3}
            c.add(f'film-klettern-{id}', 'medien', 'video', f'{name}: Klettern, Wandlauf, Greifhaken, Treffer', media=c.media(*where, cut), sort=40+n, parent='medien-bewegung', tags=['Film', 'Bewegung'], data={'group': 'szenen'},
                  summary='Szenen, die es von 0.2.4 nicht als Film gibt, deshalb ohne Vergleich.', body='Klettern, Überspringen, Wandlauf, Greifhaken und Treffer von vier Seiten'+(', am Ende die Niederlage' if id == 'juno' else '')+'. Ohne Ton aufgenommen.')


def early(c):
    m = c.media('filme_alt', 'nexus_gameplay.mp4')
    if m:
        c.add('film-0.2', 'medien', 'video', 'Spielfilm der Version 0.2', media=c.media('filme_alt', 'nexus_gameplay.mp4', {'path': m.path, 'poster': .3, 'height': 720, 'rate': 2_500_000}), sort=50, version='0.2', tags=['Film'], summary='Anderthalb Minuten aus der ersten Testversion vom 22.12.2026, ohne Ton.',
              body='Älterer Stand: Bewegung, Griffe, Licht und Kamera haben sich seitdem geändert. Hier nur, damit man den Weg sieht.')


def build(c):
    groups(c)
    chapters(c)
    fight(c)
    movement(c)
    early(c)


__all__ = ['build']
