"""The documents themselves, word for word."""
import re

from .. import md, reports
from ..catalog import MISSING

ORDER = ['Überblick', 'Welt und Geschichte', 'Spielsysteme', 'Kernspiel 0.3', 'Produktion und Plattformen', 'Handbuch', 'Archiv']


def build(c):
    words = c.rules['woerter']
    n = 0
    for source, prefix, group_words in (('dokumente', '', 'dokument'), ('handbuch', 'handbuch-', 'handbuch'), ('dokumente', 'archiv-', 'archiv')):
        for name, group in words[group_words].items():
            m = c.media(source, f'archiv/{name}.md' if prefix == 'archiv-' else f'{name}.md')
            if not m:
                continue
            n += 1
            one(c, m, prefix+name, group, words['dokument_stand'].get(name, 'geplant') if group_words == 'dokument' else 'implementiert' if source == 'handbuch' else 'geplant', ORDER.index(group)*100+n)
    m = c.media('dokumente', 'figuren/PRUEFTABELLE.md')
    if m:
        one(c, m, 'prueftabelle-figuren', 'Spielsysteme', 'geplant', ORDER.index('Spielsysteme')*100+99)


def one(c, m, id, group, stage, sort):
    text = md.read(m.path)
    old = group == 'Archiv'
    body = re.sub(r'\A\s*# .*\n+', '', text)
    if old:
        body = '> Ältere Fassung, nur zum Nachlesen. Sie gilt nicht mehr.\n\n'+body
    c.add('dokument-'+md.slug(id), 'dokumente', 'dokument', re.sub(r'\s*\(Archiv\)$', '', md.headline(text))+(' (Archiv)' if old else ''), origin='text', stage=stage, version=c.version, sort=sort, captured=reports.iso(c.changed(m.path)), maturity='zwischenstand', summary=md.short(md.intro(text), 260) or MISSING, body=body,
          base=m.shown.rsplit('/', 1)[0], tags=[group], data={'path': m.shown, 'family': group})


__all__ = ['build']
