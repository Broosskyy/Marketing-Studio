"""Checks the translations without Unity (any Python 3, no packages, 2 seconds):
  python Tools/loc_check.py                  all languages, exit code 1 when something is missing or broken
  python Tools/loc_check.py --files a.cs b.cs    only texts of these files, for a quick look at your own work
  python Tools/loc_check.py --long 1.6       also list translations that are much longer than the English text
  python Tools/loc_check.py --new fr         write empty tables for a new language, sorted by area
  python Tools/loc_check.py --where "Craft"  where a text comes from
How it works: every string literal of the game (Core and Runtime, not the test bots in Runtime/Dev) has to be explained. It is either in the table
of the language, or a rule in Tools/loc_rules.json says why no player ever reads it. A new text without a translation therefore shows up by itself.
English is the key: the rows are { "en": ..., "de": ... } in Unity/Assets/Nexus/Resources/Data/loc/<language>_<area>.json (languages after German write "to")."""
import re, sys, glob, json, os, fnmatch, collections
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'Unity', 'Assets', 'Nexus').replace('\\', '/')+'/'; LOC = SRC+'Resources/Data/loc/'

# ---- a small C# reader: only what is needed to know every string and the call it stands in
ESC = {'n': '\n', 't': '\t', 'r': '\r', '0': '\0'}; STR = re.compile(r'(\$@|@\$|\$|@)?"'); WORD = re.compile(r'[A-Za-z_]\w*'); NUM = re.compile(r'\.?\d[\w.]*'); OPS = ('=>', '==', '!=', '<=', '>=', '&&', '||', '??', '?.', '+=', '-=', '::', '++', '--')
class Tok:
    __slots__ = ('k', 'v', 'line', 'holes')
    def __init__(s, k, v, line, holes=None): s.k = k; s.v = v; s.line = line; s.holes = holes
def lex(t):
    i = 0; n = len(t); line = 1; out = []
    while i < n:
        c = t[i]
        if c == '\n': line += 1; i += 1; continue
        if c.isspace(): i += 1; continue
        if t.startswith('//', i): j = t.find('\n', i); i = n if j < 0 else j; continue
        if t.startswith('/*', i): j = t.find('*/', i)+2; line += t.count('\n', i, j); i = j; continue
        if c == '#' and t[t.rfind('\n', 0, i)+1:i].strip() == '': j = t.find('\n', i); i = n if j < 0 else j; continue
        m = STR.match(t, i)
        if m:
            pre = m.group(1) or ''; l0 = line; i = m.end(); verb = '@' in pre; inter = '$' in pre; s = ''; holes = []
            while True:
                c = t[i]
                if verb and c == '"':
                    if t[i+1] == '"': s += '"'; i += 2; continue
                    i += 1; break
                if not verb:
                    if c == '"': i += 1; break
                    if c == '\\':
                        e = t[i+1]
                        if e == 'u': s += chr(int(t[i+2:i+6], 16)); i += 6; continue
                        if e == 'x': h = re.compile('[0-9a-fA-F]{1,4}').match(t, i+2); s += chr(int(h.group(), 16)); i = h.end(); continue
                        s += ESC.get(e, e); i += 2; continue
                if inter and c == '{':
                    if t[i+1] == '{': s += '{'; i += 2; continue
                    d = 0; j = i
                    while True:
                        if t[j] in '([{': d += 1
                        elif t[j] in ')]}':
                            d -= 1
                            if d == 0: break
                        elif t[j] == '"':
                            k = j+1
                            while t[k] != '"' or t[k-1] == '\\': k += 1
                            j = k
                        j += 1
                    holes.append(t[i+1:j]); s += '{%d}' % (len(holes)-1); i = j+1; continue
                if inter and c == '}': s += '}'; i += 2; continue
                if c == '\n': line += 1
                s += c; i += 1
            out.append(Tok('istr' if inter else 'str', s, l0, holes)); continue
        if c == "'":
            j = i+1
            while t[j] != "'": j += 2 if t[j] == '\\' else 1
            out.append(Tok('chr', t[i:j+1], line)); i = j+1; continue
        m = WORD.match(t, i)
        if m: out.append(Tok('id', m.group(), line)); i = m.end(); continue
        m = NUM.match(t, i)
        if m: out.append(Tok('num', m.group(), line)); i = m.end(); continue
        for o in OPS:
            if t.startswith(o, i): out.append(Tok('op', o, line)); i += len(o); break
        else: out.append(Tok('op', c, line)); i += 1
    return out
STOP = {',', ';', '?', ':', '=', '=>', '==', '!=', '&&', '||', '??', '+=', 'return', 'in', '<', '>', '<=', '>='}
class Text:
    """One string of the source: v its text with {n} for everything that is filled in, call the call around it, arg the position in it, args how many it has, joined whether it is glued to other parts."""
def strings(path, name): return scan(lex(open(path, encoding='utf-8-sig').read()), name)
def scan(toks, name):
    stack = []; res = []; close = {}
    for k, x in enumerate(toks):   # partner of every bracket
        if x.k == 'op' and x.v in '([{' : stack.append(k)
        elif x.k == 'op' and x.v in ')]}' and stack: o = stack.pop(); close[o] = k; close[k] = o
    stack = []
    for k, x in enumerate(toks):
        if x.k == 'op' and x.v in '([{':
            call = ''; j = k-1
            if x.v != '{' and j >= 0:
                if toks[j].v == '>':
                    d = 0
                    while j >= 0:
                        d += (toks[j].v == '>')-(toks[j].v == '<')
                        if d == 0: break
                        j -= 1
                    j -= 1
                if toks[j].k == 'id':
                    call = toks[j].v; j -= 1
                    while j >= 1 and toks[j].v in ('.', '?.') and toks[j-1].k == 'id': call = toks[j-1].v+'.'+call; j -= 2
                    if j >= 0 and toks[j].v in ('.', '?.'): call = '.'+call
                    if j >= 0 and toks[j].v == 'new': call = 'new '+call
            elif x.v == '{' and j > 0 and toks[j].k == 'id' and toks[j-1].v == 'new': call = 'new '+toks[j].v
            stack.append([x.v, call, 0, k]); continue
        if x.k == 'op' and x.v in ')]}':
            if stack: stack.pop()
            continue
        if x.k == 'op' and x.v == ',' and stack: stack[-1][2] += 1
        if x.k not in ('str', 'istr'): continue
        for h in x.holes or ():   # $"{Loc.T("Memory")} ...": texts inside the braces
            if '"' in h:
                for n in scan(lex(h), name): n.line += x.line-1; res.append(n)
        s = Text(); s.file = name; s.line = x.line; s.raw = x.v; s.inter = x.k == 'istr' and bool(x.holes)
        top = next((b for b in reversed(stack) if b[1]), None); s.call = top[1] if top else ''; s.arg = top[2] if top else 0; s.calls = [(b[1], b[2]) for b in stack if b[1]]
        s.args = 0
        if top:
            e = close.get(top[3], k); d = 0; s.args = 0 if e == top[3]+1 else 1
            for y in toks[top[3]+1:e]:
                if y.k == 'op': d += (y.v in '([{')-(y.v in ')]}'); s.args += y.v == ',' and d == 0
        # the sum this string is part of: "+"+n+" credits" becomes +{0} credits
        a = k
        while a > 0:
            p = toks[a-1]
            if p.k == 'op' and p.v in ')]}' and (a-1) in close: a = close[a-1]; continue
            if p.k in ('op', 'id') and (p.v in STOP or p.v in '([{'): break
            a -= 1
        b = k; terms = [[]]
        j = a
        while j < len(toks):
            p = toks[j]
            if p.k == 'op' and p.v in '([{' and j in close: terms[-1] += toks[j:close[j]+1]; j = close[j]+1; continue
            if p.k in ('op', 'id') and (p.v in STOP or p.v in ')]}'): break
            if p.k == 'op' and p.v == '+' and terms[-1]: terms.append([])
            else: terms[-1].append(p)
            j += 1
        s.joined = len(terms) > 1 and any(len(t) == 1 and t[0] is x for t in terms); s.v = x.v
        if s.joined:
            v = ''; n = 0
            for t in terms:
                if len(t) == 1 and t[0].k == 'str': v += t[0].v
                elif len(t) == 1 and t[0].k == 'istr': v += re.sub(r'\{(\d+)\}', lambda m: '{%d}' % (int(m.group(1))+n), t[0].v); n += len(t[0].holes)
                elif len(t) == 1 and t[0].k == 'chr': v += t[0].v[1:-1].replace('\\n', '\n')
                else: v += '{%d}' % n; n += 1
            s.whole = v
        else: s.whole = x.v
        res.append(s)
    return res
def source():
    for d in ('Core', 'Runtime'):
        for p in sorted(glob.glob(SRC+d+'/**/*.cs', recursive=True)):
            p = p.replace('\\', '/')
            if '/Runtime/Dev/Walkthrough' not in p: yield p

# ---- rules
RULES = json.load(open(os.path.join(HERE, 'loc_rules.json'), encoding='utf8'))
def globs(pattern): return re.compile('|'.join(fnmatch.translate(p) for p in pattern.split('|')))
class Rule:
    def __init__(s, r): s.file = globs(r.get('file', '*')); s.call = globs(r.get('call', '*')); s.arg = r.get('arg'); s.text = re.compile(r['text']) if 'text' in r else None; s.why = r['why']; s.hits = 0; s.r = r
    def fits(s, t):
        if not s.file.match(t.file): return False
        if 'call' in s.r and not any(s.call.match(c) and (s.arg is None or a in (s.arg if isinstance(s.arg, list) else [s.arg])) for c, a in (t.calls[-1:] or [('', 0)])): return False
        return not s.text or bool(s.text.search(t.raw))
SEEN = [Rule(r) for r in RULES['visible']]; HIDDEN = [Rule(r) for r in RULES['technical']]; LINES = RULES['filled_lines']
def tokens(s): return sorted(re.findall(r'\[([a-z]+\d?)\]', s))   # [jump] is drawn as the key or button of this action
def numbers(s):
    """The way Loc.Line looks a finished HUD line up: "Wave 3" and "Wave {0}" are the same entry."""
    n = [-1]
    def f(m): n[0] += 1; return '{%d}' % n[0]
    return re.sub(r'\{\d+(?::[^}]*)?\}|[0-9]+(?:[.:,][0-9]+)*', f, s)
def letters(s): return re.search(r'[A-Za-zÄÖÜäöüß]', re.sub(r'\{\d+(?:[:,][^}]*)?\}|<[^>]*>', '', s))
def capital(s): return s[:1].upper()+s[1:]
def holes(s): return sorted(set(int(x) for x in re.findall(r'\{(\d+)', s)))
KEYS = {'Space': ['Leertaste'], 'Shift': ['Umschalt'], 'Ctrl': ['Strg'], 'LMB': ['LMT'], 'RMB': ['RMT'], 'Esc': ['Esc'], 'Tab': ['Tab'], 'Alt': ['Alt']}

def load(lang):
    rows = {}; bad = []; ident = set()
    for f in sorted(glob.glob(LOC+lang+'_*.json')):
        n = os.path.basename(f)
        for r in json.load(open(f, encoding='utf-8-sig'))['rows']:
            en = r['en']; to = r.get('to') or r.get(lang) or ''
            if en in rows: bad.append(('twice', f'{en!r} in {rows[en][1]} and {n}'+('' if rows[en][0] == to else f': {rows[en][0]!r} and {to!r}')))
            rows[en] = (to, n)
            if n.endswith('_names.json'): ident.add(en)
    return rows, bad, ident

def main():
    a = sys.argv[1:]; only = None; long = 0.
    texts = [t for p in source() for t in strings(p, p[len(SRC):])]
    for name, why in RULES['enums'].items():   # names of enum values that are shown
        found = False
        for p in source():
            for m in re.finditer(r'\benum '+name+r'\b[^{]*\{([^}]*)\}', re.sub(r'//[^\n]*', '', open(p, encoding='utf-8-sig').read())):
                found = True
                for v in re.findall(r'\b([A-Z]\w*)', m.group(1)): t = Text(); t.file = p[len(SRC):]; t.line = 0; t.raw = t.whole = v; t.inter = t.joined = False; t.call = 'Loc.T'; t.arg = 0; t.args = 1; t.calls = [('Loc.T', 0)]; texts.append(t)
        if not found: print('FAIL enum', name, 'of loc_rules.json is not in the source')
    if '--where' in a:
        w = a[a.index('--where')+1].lower()
        for t in texts:
            if w in t.whole.lower(): print(f'{t.file}:{t.line}  {t.call}[{t.arg}]  {t.whole!r}')
        return 0
    if '--files' in a: only = [x for x in a[a.index('--files')+1:] if not x.startswith('--')]
    if '--long' in a: long = float(a[a.index('--long')+1])
    # every text a player can read, with the place it comes from
    keys = collections.OrderedDict(); composed = []; formats = []
    for t in texts:
        if not letters(t.raw) and not letters(t.whole): continue
        if not letters(t.raw): continue
        seen = next((r for r in SEEN if r.fits(t)), None)
        if not seen:
            h = next((r for r in HIDDEN if r.fits(t)), None)
            if h: h.hits += 1; continue
        else: seen.hits += 1
        line = seen is not None and seen.r.get('line')
        if t.joined or t.inter:
            if line and numbers(t.whole) in LINES: keys.setdefault(numbers(t.whole), []).append(t)
            else: composed.append(t)
            continue
        keys.setdefault(numbers(t.raw) if line and numbers(t.raw) in LINES else t.raw, []).append(t)
        if t.call in ('Loc.F', 'Loc.Count') and t.arg == 0: formats.append(t)
    langs = sorted({os.path.basename(f).split('_')[0] for f in glob.glob(LOC+'*_*.json')})
    if '--new' in a:
        lang = a[a.index('--new')+1]; de, _, _ = load('de'); by = collections.OrderedDict()
        for en, (to, f) in de.items(): by.setdefault(f.replace('de_', lang+'_', 1), []).append({'en': en, 'to': ''})
        for f, rows in by.items():
            if os.path.exists(LOC+f): print('exists', f); continue
            open(LOC+f, 'w', encoding='utf8', newline='\n').write('{ "rows": [\n'+',\n'.join('  '+json.dumps(r, ensure_ascii=False) for r in rows)+'\n] }\n'); print('new', f, len(rows))
        print('Add the language to Loc.Languages in Core/Loc.cs and fill in "to".'); return 0
    def place(l): return ', '.join(f'{t.file.split("/")[-1]}:{t.line}' for t in l[:3])+(' ...' if len(l) > 3 else '')
    def mine(l): return not only or any(any(t.file.endswith(o.replace('\\', '/').split('/')[-1]) for o in only) for t in l)
    total = 0
    def show(title, l, fail=True):
        nonlocal total
        if fail: total += len(l)
        print(f'{"ok  " if not l else "FAIL" if fail else "note"} {title}: {len(l)}')
        for x in l: print('     ', x)
    print(f'{len(texts)} strings in the source, {len(keys)} different texts for players')
    show('sentences glued together in the code, use Loc.F("... {0} ...", x) so other languages can change the order', [f'{t.whole!r}  {t.file.split("/")[-1]}:{t.line} in {t.call}' for t in composed if mine([t])])
    show('Loc.F with the wrong number of values', [f'{t.raw!r} has {len(holes(t.raw))}, the call gives {t.args-1}  {t.file.split("/")[-1]}:{t.line}' for t in formats if (holes(t.raw) or [-1])[-1]+1 != t.args-1 and '...' not in t.raw])
    fixed = [f'{en!r}  {place(l)}' for en, l in keys.items() if mine(l) and not any(l[0].file.endswith(x) for x in ('KeyNames.cs',)) and re.search(r'(?<![A-Za-z])(LMB|RMB|MMB|Shift|Ctrl|Alt|Space|Tab|Esc|W/A/S/D|W/S|A/D)(?![A-Za-z])|·\s*[A-Z] [a-z]|^[A-Z] [a-z].*·|Press [A-Z] ', en) and en not in RULES['key_words']]
    show('fixed key names, use Controls.Key(...) so the hint follows the bindings and the device', fixed)
    # a number written with ToString("N0") follows the language of Windows, not the one of the game: an English game then shows 29.550 on a German computer
    loose = []
    for f in sorted(glob.glob(SRC+'**/*.cs', recursive=True)):
        f = f.replace('\\', '/')
        if '/Dev/' in f or '/Tests/' in f or '/Editor/' in f: continue
        for n, l in enumerate(open(f, encoding='utf-8-sig').read().split('\n'), 1):
            for m in re.finditer(r'Loc\.F\("[^"]*\{\d\} credits[^"]*",(.{0,60})', l):
                if 'Loc.N(' not in m.group(1): loose.append(f'credits without Loc.N  {f.split("/")[-1]}:{n}')
            for m in re.finditer(r'ToString\("(?:[NFP]\d|#,?[0#.]*|0\.[0#]+)"\)', l):
                if not re.search(r'\bname = [\w.]*$', l[:m.start()].rstrip('.')): loose.append(f'{m.group(0)}  {f.split("/")[-1]}:{n}')
    show('numbers in the language of Windows or without thousands separators, use Loc.N(...)', loose)
    # the Atelier plays every sound: a file without a name there would show its id
    named = set(re.findall(r'\{ "([a-z0-9_]+)",', open(SRC+'Core/SoundNames.cs', encoding='utf-8-sig').read()))
    heard = {re.sub(r'_[0-9]+$', '', os.path.splitext(os.path.basename(f))[0]) for f in glob.glob(SRC+'Resources/Audio/*.*') if f.lower().endswith(('.ogg', '.wav', '.mp3'))}
    show('sounds without a name, add them to Core/SoundNames.cs', sorted(heard-named))
    for lang in langs:
        rows, bad, names = load(lang); have = lambda k: k in rows or capital(k) in rows
        print(f'---- {lang}: {len(rows)} rows')
        missing = [f'{en!r}  {place(l)}' for en, l in keys.items() if not have(en) and mine(l)]
        show('missing', missing)
        show('empty', [repr(e) for e, (to, f) in rows.items() if not to.strip()])
        show('defined twice', [b for _, b in bad])
        known = set(keys) | {capital(k) for k in keys} | set(RULES['used_elsewhere'])
        if not only: show('not used any more', [f'{e!r}  {f}' for e, (to, f) in rows.items() if e not in known])
        show('different placeholders', [f'{e!r} -> {to!r}' for e, (to, f) in rows.items() if holes(e) != holes(to) or e.count('\n') != to.count('\n')])
        show('different keys or buttons in the hint', [f'{e!r} -> {to!r}' for e, (to, f) in rows.items() if tokens(e) != tokens(to)])
        same = set(RULES['same'].get(lang, [])); show('same as English, translate it or list it in loc_rules.json as "same" or as a name in <language>_names.json', [f'{e!r}  {f}' for e, (to, f) in rows.items() if e == to and e not in names and e not in same and letters(e)])
        if lang == 'de':
            km = []
            for e, (to, f) in rows.items():
                for k, l in KEYS.items():
                    x = len(re.findall(rf'(?<![A-Za-z]){k}(?![A-Za-z])', e)); y = sum(len(re.findall(rf'(?<![A-Za-z]){z}(?![A-Za-z])', to)) for z in l)
                    if x != y and not (e in RULES['key_words']): km.append(f'{e!r} -> {to!r}'); break
            show('different key names in the text', km)
            st = []
            for e, (to, f) in rows.items():
                for pat, why in RULES['style_de'].items():
                    if re.search(pat, to) and e not in RULES['style_ok']: st.append(f'{to!r}: {why}')
            show('wording against Docs/OverhaulV2/GLOSSAR.md', st)
        if long: show(f'more than {long} times as long as the English text', [f'{len(to)}/{len(e)} {e!r} -> {to!r}' for e, (to, f) in rows.items() if len(e) > 3 and len(to) > max(len(e)*long, len(e)+6) and len(e) < 60], False)
    dead = [json.dumps(r.r, ensure_ascii=False) for r in HIDDEN if r.hits == 0]
    if '--rules' in a: show('rules that explain nothing any more', dead, False)
    print('everything has a translation' if not total else f'{total} findings'); return 1 if total else 0
if __name__ == '__main__': sys.exit(main())
