"""The allow list (freigabe.json). A file is only ever uploaded when a rule names it. {name} in a pattern catches a part of the path, {name:zahl} only digits, * anything inside of one folder."""
import json
import re

from . import md
from .config import CODE, KINDS, MATURITY, ORIGINS, PARTS, STAGES


def load(path=None):
    rules = json.loads((path or CODE/'freigabe.json').read_text(encoding='utf-8'))
    for n, r in enumerate(rules['regeln']):
        r['_nummer'], r['_muster'] = n, pattern(r['muster'])
        r['_quellen'] = r['quelle'] if isinstance(r['quelle'], list) else [r['quelle']]
        for key, allowed in (('abschnitt', PARTS), ('art', KINDS), ('herkunft', ORIGINS), ('stand', STAGES)):
            if r.get(key) not in allowed:
                raise ValueError(f'freigabe.json, Regel {n+1} ({r["muster"]}): {key} = {r.get(key)!r} gibt es nicht')
        if r.get('reife', '@') not in MATURITY+('@',):
            raise ValueError(f'freigabe.json, Regel {n+1}: reife = {r["reife"]!r} gibt es nicht')
        for q in r['_quellen']:
            if q not in rules['quellen']:
                raise ValueError(f'freigabe.json, Regel {n+1}: Quelle {q} fehlt')
    for r in rules['ausgeschlossen']:
        r['_muster'] = pattern(r['muster'])
    return rules


def pattern(text):
    out, i = '', 0
    for m in re.finditer(r'\{(\w+)(?::(\w+))?\}|\*', text):
        out += re.escape(text[i:m.start()])
        out += '[^/]*' if m.group(0) == '*' else f'(?P<{m.group(1)}>'+(r'\d+' if m.group(2) == 'zahl' else r'[^/]+?')+')'
        i = m.end()
    return re.compile(out+re.escape(text[i:])+r'\Z')


class Unknown(Exception):
    """A word that must stand in a word list is missing there."""


def fill(template, found, words):
    """{name} the caught text, {name|liste} its word from a list. {name|liste!} demands that it stands there."""
    def one(m):
        key, book, must = m.group(1), m.group(2), m.group(3)
        v = found[key]
        if not book:
            return v
        if v in words.get(book, {}):
            return words[book][v]
        if must:
            raise Unknown(v)
        return v.replace('_', ' ')
    return re.sub(r'\{(\w+)(?:\|(\w+)(!)?)?\}', one, template)


class Match:
    def __init__(self, rule, source, relative, found, words):
        self.rule, self.source, self.relative, self.found = rule, source, relative, found
        get = lambda k, d='': fill(rule[k], found, words) if rule.get(k) else d
        self.title = get('titel')
        self.id = md_id(get('kennung')) if rule.get('kennung') else ''
        self.parent = md_id(get('zu')) or None
        self.summary = get('text')
        self.own = rule.get('eigen', True)

    def __getitem__(self, key):
        return self.rule.get(key)


def md_id(text):
    """Letters, digits, dot and dash only, see the contract."""
    text = text.lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        text = text.replace(a, b)
    return re.sub(r'[^a-z0-9.]+', '-', text).strip('-.')[:120]


def match(rules, source, relative):
    """The rule for a file, or a reason (text) why it is left out, or None when nothing is said about it."""
    for r in rules['ausgeschlossen']:
        if source in (r['quelle'] if isinstance(r['quelle'], list) else [r['quelle']]) and r['_muster'].match(relative):
            return r['grund']
    for r in rules['regeln']:
        if source in r['_quellen']:
            m = r['_muster'].match(relative)
            if m:
                try:
                    return Match(r, source, relative, m.groupdict(), rules['woerter'])
                except Unknown:
                    continue
    return None


def folders(rules, source):
    """Folders below a source that a rule speaks about, as fixed beginnings. Only these are read file by file."""
    out = set()
    for r in rules['regeln']:
        if source in r['_quellen']:
            fixed = re.split(r'[{*]', r['muster'])[0]
            out.add(fixed.rsplit('/', 1)[0] if '/' in fixed else '')
    return out


__all__ = ['load', 'match', 'Match', 'folders', 'md_id', 'pattern', 'fill', 'md']
