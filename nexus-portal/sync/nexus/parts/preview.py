"""The version that is still being built: pictures and films of the running game with their words, chosen by hand in .pipeline/vorschau/vorschau.json.

{"version": "0.4.0", "eintraege": [{"id": "harrenmark", "gruppe": "Welten", "titel": "...", "text": "...", "stand": "teilweise", "offen": ["..."],
  "aufnahmen": [{"datei": "harren_tal.jpg", "titel": "...", "text": "..."}]}]}
"""
import json

from ..catalog import bullet


def build(c):
    source = c.sources.named.get('entwicklung')
    plan = source and source['folder']/'vorschau.json'
    if not plan or not plan.is_file():
        return
    data = json.loads(plan.read_text(encoding='utf-8-sig'))
    v = data['version']
    for n, e in enumerate(data['eintraege']):
        id = f'vorschau-{e["id"]}'
        shots = []
        for a in e['aufnahmen']:
            m = c.media('entwicklung', a['datei'])
            if m and a['datei'].endswith('.mp4'):
                m = c.media('entwicklung', a['datei'], {'path': m.path})
            if m:
                shots.append((a, m))
            else:
                c.problems.append(f'vorschau.json: {a["datei"]} fehlt oder steht nicht auf der Freigabeliste')
        if not shots:
            continue
        cover = next((m for a, m in shots if not m.video), None)
        words = [e['text']] + (['## Noch nicht gut\n\n'+bullet(e['offen'])] if e.get('offen') else [])
        c.add(id, 'vorschau', 'eintrag', e['titel'], media=cover, stage=e.get('stand', 'teilweise'), origin='spielbild', version=v, maturity='zwischenstand', sort=n, summary=e['text'], body='\n\n'.join(words),
              tags=[v, 'Entwicklungsvorschau'], data={'family': e['gruppe']})
        for k, (a, m) in enumerate(shots):
            name = a['datei'].rsplit('.', 1)[0].lower().replace('_', '-')
            c.add(f'vorschau-{name}{"-film" if m.video else ""}', 'vorschau', 'video' if m.video else 'bild', a['titel'], media=m, stage=e.get('stand', 'teilweise'), version=v, maturity='zwischenstand', parent=id, sort=round(n+(k+1)/100, 2),
                  summary=a.get('text', ''), tags=[v, 'Entwicklungsvorschau', e['gruppe']], data={'group': 'ablauf' if m.video else 'ansichten'})
