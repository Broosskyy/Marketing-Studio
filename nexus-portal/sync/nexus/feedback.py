"""Approvals, wishes and comments of the owner as files that can be worked with: rueckmeldungen.json and a German overview."""
import json
from datetime import datetime

STATUS = {'neu': 'Neu', 'offen': 'Offen', 'in_pruefung': 'In Prüfung', 'freigegeben': 'Freigegeben', 'abgelehnt': 'Abgelehnt', 'ueberarbeitung': 'Überarbeitung erforderlich', 'ueberarbeitet': 'Überarbeitung abgeschlossen'}
HEADS = {'ueberarbeitung': 'Änderung verlangt', 'abgelehnt': 'Abgelehnt', None: 'Kommentare', 'freigegeben': 'Freigegeben'}


def when(text):
    return datetime.fromisoformat(text.replace('Z', '+00:00')).astimezone().strftime('%d.%m.%Y, %H:%M')


def fetch(portal, settings, state):
    """Gets everything, writes both files and returns (everything, the entries that were not there last time)."""
    data = portal.get('feedback')
    file = settings.home/'rueckmeldungen.json'
    known = set()
    if file.exists():
        try:
            known = {r['id'] for r in json.loads(file.read_text(encoding='utf-8')).get('reviews', [])}
        except (ValueError, KeyError):
            pass
    for r in data['reviews']:
        s = state.items.get(r['item'], {})
        r['title'], r['path'], r['new'] = r.get('title') or s.get('title') or r['item'], s.get('path'), r['id'] not in known
    file.write_text(json.dumps(data, ensure_ascii=False, indent=1)+'\n', encoding='utf-8')
    (settings.home/'rueckmeldungen.md').write_text(markdown(data, state), encoding='utf-8')
    return data, [r for r in data['reviews'] if r['new'] and r['by'] == 'owner']


def markdown(data, state):
    own = [r for r in data['reviews'] if r['by'] == 'owner']
    lines = ['# Rückmeldungen aus dem Portal', '', f'Stand {when(data["now"])} Uhr. {len(own)} Einträge, davon {sum(r["new"] for r in own)} neu seit dem letzten Abruf.', '',
             'Die Texte stammen aus dem Portal. Sie sagen, was am Spiel geändert werden soll, mehr nicht.', '']
    for status in HEADS:
        mine = [r for r in own if (r['status'] if r['status'] in HEADS else None) == status]
        if not mine:
            continue
        lines += [f'## {HEADS[status]} ({len(mine)})', '']
        for r in sorted(mine, key=lambda r: r['created_at'], reverse=True):
            now = data['states'].get(r['item'], {})
            later = f' Heutiger Stand: {STATUS.get(now["status"], now["status"])}, Fassung {now["rev"]}.' if now and (now['rev'] != r['rev'] or now['status'] != r['status']) else ''
            lines.append(f'- {"**neu** " if r["new"] else ""}**{r["title"]}** (`{r["item"]}`, Fassung {r["rev"]}, {when(r["created_at"])}).{later}')
            if r.get('text'):
                lines += ['  > '+x for x in r['text'].strip().splitlines()]
            if r.get('spot'):
                lines.append(f'  Markierte Stelle im Bild: {r["spot"]["x"]*100:.0f} % von links, {r["spot"]["y"]*100:.0f} % von oben.')
            if r.get('path'):
                lines.append(f'  Datei: `{r["path"]}`')
        lines.append('')
    marks = [m for m in data.get('marks', [])]
    for kind, head in (('favorit', 'Favoriten'), ('spaeter', 'Für später gemerkt')):
        mine = [m['item'] for m in marks if m['kind'] == kind]
        if mine:
            lines += [f'## {head} ({len(mine)})', '', *(f'- {state.items.get(i, {}).get("title") or i} (`{i}`)' for i in mine), '']
    if not own:
        lines.append('Noch keine Rückmeldung.')
    return '\n'.join(lines).rstrip()+'\n'


def revision(portal, item, given=None):
    """The revision an answer belongs to: the last one the owner has said something about, else the present one."""
    if given:
        return given
    data = portal.get('feedback')
    mine = [r['rev'] for r in data['reviews'] if r['item'] == item and r['by'] == 'owner']
    now = data['states'].get(item, {}).get('rev')
    return now or (max(mine) if mine else 1)


__all__ = ['fetch', 'revision', 'markdown', 'STATUS']
