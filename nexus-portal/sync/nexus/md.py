"""Small reader for the Markdown of the project documents: headings, tables, pictures, plain text."""
import re


def read(path):
    return path.read_text(encoding='utf-8-sig').replace('\r\n', '\n')


def clean(text):
    """Cell or line without marks: links become their words."""
    text = re.sub(r'!\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'(?<![\w*])\*([^*\n]+)\*(?![\w*])', r'\1', text)
    return re.sub(r'\s+', ' ', text.replace('`', '')).strip()


def split_row(line):
    line = line.strip()
    line = line[1:] if line.startswith('|') else line
    line = line[:-1] if line.endswith('|') and not line.endswith('\\|') else line
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line)]


def tables(text):
    """[(head, rows)] with raw cells. The first line of a table is its head, also when it is empty."""
    out, lines, i = [], text.split('\n'), 0
    while i < len(lines)-1:
        if lines[i].lstrip().startswith('|') and re.match(r'^\s*\|[\s:|\-]+\|\s*$', lines[i+1]):
            head, rows, i = split_row(lines[i]), [], i+2
            while i < len(lines) and lines[i].lstrip().startswith('|'):
                rows.append(split_row(lines[i])); i += 1
            out.append((head, rows))
        else:
            i += 1
    return out


def table(text, *heads):
    """First table whose head contains all the given words, as list of dictionaries."""
    for head, rows in tables(text):
        names = [clean(h) for h in head]
        if all(any(w.lower() in n.lower() for n in names) for w in heads):
            return [dict(zip(names, r+['']*(len(names)-len(r)))) for r in rows]
    return []


def pairs(text):
    """All rows of the two column tables as (name, value)."""
    return [(clean(r[0]), r[1]) for head, rows in tables(text) if len(head) == 2 for r in rows if r[0]]


def sections(text, level):
    """[(title, body)] of all headings of one level. A body ends at the next heading of the same or a higher level."""
    out, title, body, fence = [], None, [], False
    for line in text.split('\n'):
        if line.startswith('```'):
            fence = not fence
        m = None if fence else re.match(r'^(#{1,6})\s+(.*)$', line)
        if m and len(m.group(1)) <= level:
            if title is not None:
                out.append((title, '\n'.join(body).strip()))
            title, body = (m.group(2).strip(), []) if len(m.group(1)) == level else (None, [])
        elif title is not None:
            body.append(line)
    if title is not None:
        out.append((title, '\n'.join(body).strip()))
    return out


def section(text, start, level=2):
    """Body of the first heading of this level that begins with `start`, else ''."""
    for title, body in sections(text, level):
        if clean(title).lower().startswith(start.lower()):
            return body
    return ''


def headline(text):
    m = re.search(r'^#\s+(.*)$', text, re.M)
    return clean(m.group(1)) if m else ''


def intro(text):
    """First ordinary paragraph below the headline."""
    for block in re.split(r'\n\s*\n', re.sub(r'^#.*$', '', text, flags=re.M)):
        b = block.strip()
        if b and not re.match(r'[|!<>\-*`\d]', b) or b.startswith('**'):
            t = clean(b)
            if not re.match(r'(Stand|Status)\b[^.]{0,80}\.?$', t):
                return t
    return ''


def pictures(text):
    """[(description, path)]"""
    return re.findall(r'!\[([^\]]*)\]\(([^)\s]+)\)', text)


def short(text, size=240):
    """At most `size` characters, cut behind a sentence if possible."""
    text = clean(text)
    if len(text) <= size:
        return text
    cut = text[:size]
    end = max(cut.rfind('. '), cut.rfind('? '), cut.rfind('! '))
    return cut[:end+1] if end > size*.45 else cut[:cut.rfind(' ')].rstrip(',;:')+' …'


def labelled(text, *names):
    """Text behind a bold label such as **Grenzen:** up to the next bold label at the start of a line or a heading."""
    for n in names:
        m = re.search(r'^\*\*'+re.escape(n)+r'[^*\n]*\*\*(.*?)(?=^\*\*[^*\n]+[:.]\*\*|^\*\*[A-ZÄÖÜ][^*\n]*\*\*|^#|\Z)', text, re.M | re.S)
        if m:
            return m.group(1).strip()
    return ''


def number(text):
    """First number of a German text, None without one."""
    m = re.search(r'-?\d{1,3}(?:\.\d{3})+(?:,\d+)?|-?\d+(?:,\d+)?', text)
    return float(m.group(0).replace('.', '').replace(',', '.')) if m else None


def slug(text):
    text = clean(text).lower()
    for a, b in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        text = text.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', text).strip('-')[:80].strip('-')
