"""The page to choose from: Docs/OverhaulV2/figuren/uebersicht.html. One file, relative pictures, no network, works by double click."""
import html, json, os
import katalog as K
E_ = html.escape
CSS = '''
:root{--bg:#f3f2ee;--card:#fff;--ink:#1d1d1f;--soft:#5f5e5a;--line:#dcdad4;--acc:#1f5f8b;--ok:#2c6e49;--no:#a8402a}
@media(prefers-color-scheme:dark){:root{--bg:#17181a;--card:#222326;--ink:#ecebe7;--soft:#a9a7a1;--line:#36373b;--acc:#7db8e0;--ok:#7fc79b;--no:#e79079}}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:120px}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 "Segoe UI",system-ui,sans-serif;padding-bottom:96px}
.w{max-width:1500px;margin:0 auto;padding:0 20px}header{padding:36px 0 8px}h1{font-size:clamp(28px,4.4vw,46px);line-height:1.12;margin:0 0 12px}h2{font-size:clamp(23px,3vw,32px);margin:52px 0 10px}h3{font-size:20px;margin:0}p{max-width:76ch;margin:0 0 12px}a{color:var(--acc)}
nav{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 0}.bar{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px}
button{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:9px 14px;min-height:44px;white-space:nowrap;cursor:pointer}button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}button:focus-visible,a:focus-visible,summary:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:18px;margin:18px 0}.c{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}.c.on{outline:4px solid var(--ok);outline-offset:-1px}.c img{width:100%;height:auto;display:block;background:#dddcd8}.b{padding:12px 14px 14px;display:flex;flex-direction:column;gap:8px;flex:1}.b p{margin:0}
.id{font-weight:700;margin-right:6px}.s{color:var(--soft);font-size:15px}.pick{display:flex;align-items:center;gap:10px;min-height:44px;font-weight:600;cursor:pointer}.pick input{width:24px;height:24px;accent-color:var(--ok);margin:0}
summary{cursor:pointer;min-height:44px;display:flex;align-items:center;color:var(--acc)}dl{margin:0;display:grid;gap:7px;font-size:15px}dt{font-weight:600}dd{margin:0;color:var(--soft)}
.q{list-style:none;margin:0;padding:0;font-size:15px}.y{color:var(--ok);font-weight:600}.n{color:var(--no);font-weight:700}
.pil{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:18px;margin:22px 0}.pil img{width:100%;height:auto;display:block;border-radius:6px;margin:12px 0}.scroll{overflow-x:auto}.scroll img{min-width:900px}.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:14px 28px;margin-top:8px}
.big img{width:100%;height:auto;border:1px solid var(--line);border-radius:8px}.sel{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:10px 0;z-index:6}.sel .w{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.sel b{margin-right:auto}
textarea{width:100%;min-height:150px;font:15px/1.45 Consolas,monospace;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:10px}#out[hidden],[hidden]{display:none!important}
@media(max-width:600px){body{font-size:16px}.w{padding:0 14px}.g{grid-template-columns:1fr}.sel b{width:100%}}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
'''
JS = '''
const KEY='nexus-figuren-auswahl',N=%s;let S=new Set();try{S=new Set(JSON.parse(localStorage.getItem(KEY)||'[]'))}catch(e){}
const $=q=>[...document.querySelectorAll(q)];let fam='*',only=false;
function show(){$('.c').forEach(c=>{const i=c.dataset.id,on=S.has(i);c.classList.toggle('on',on);c.hidden=!((fam==='*'||fam===c.dataset.f||(fam==='P'&&c.dataset.p))&&(!only||on))});$('.fam').forEach(s=>s.hidden=![...s.querySelectorAll('.c')].some(c=>!c.hidden));$('input[data-i]').forEach(x=>x.checked=S.has(x.dataset.i));document.getElementById('n').textContent=S.size===1?'1 Figur ausgewählt':S.size+' Figuren ausgewählt';$('[data-fam]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.fam===fam));document.getElementById('only').setAttribute('aria-pressed',only);document.getElementById('txt').value=text()}
function text(){return S.size?'Meine Auswahl ('+S.size+'):\\n'+Object.keys(N).filter(i=>S.has(i)).map(i=>i+' '+N[i]).join('\\n'):'Noch nichts ausgewählt.'}
document.addEventListener('change',e=>{const i=e.target.dataset&&e.target.dataset.i;if(!i)return;e.target.checked?S.add(i):S.delete(i);try{localStorage.setItem(KEY,JSON.stringify([...S]))}catch(x){}show()});
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.fam){fam=b.dataset.fam;show();document.getElementById('alle').scrollIntoView()}if(b.id==='only'){only=!only;show()}if(b.id==='clear'&&S.size&&confirm('Auswahl wirklich leeren?')){S.clear();try{localStorage.removeItem(KEY)}catch(x){}show()}
if(b.id==='copy'){const o=document.getElementById('out'),t=document.getElementById('txt');o.hidden=false;t.value=text();t.focus();t.select();let ok=false;try{ok=document.execCommand('copy')}catch(x){}const say=k=>{b.textContent=k?'Kopiert':'Text ist markiert, bitte kopieren';setTimeout(()=>b.textContent='Auswahl kopieren',2500)};if(ok)say(true);else if(navigator.clipboard)navigator.clipboard.writeText(t.value).then(()=>say(true),()=>say(false));else say(false)}});show();
'''
def write(OUT, sh):
    size = lambda n: __import__('PIL.Image', fromlist=['Image']).open(f'{OUT}/{n}').size if os.path.exists(f'{OUT}/{n}') else None
    def img(n, alt, lazy=True):
        z = size(n)
        if not z: print('missing picture', n); return f'<p class="s">Bild fehlt noch: {E_(n)}</p>'
        return f'<a href="{n}"><img src="{n}" width="{z[0]}" height="{z[1]}" alt="{E_(alt)}"{" loading=lazy" if lazy else ""}></a>'
    def pick(i): return f'<label class="pick"><input type="checkbox" data-i="{i}"> {i} auswählen</label>'
    def card(i):
        x = K.K[i]; a = sh.antworten(i); j, v = sh.nah(i); n = a.count('J'); q = ''.join(f'<li><span class="{"y" if c == "J" else "n"}">{"Ja" if c == "J" else "Nein"}</span> {E_(t)}</li>' for c, t in zip(a, K.FRAGEN))
        d = [('Gang', x[3]), ('Verwandlung', x[5]), ('Kann nicht', x[6]), ('Skelett', f'{x[1]}: {K.SKEL.get(x[1][0], "")}'), ('Aufwand', f'Klasse {x[7]}: {K.EFF[x[7]]}'), ('Ähnlichster Umriss', f'{j} {K.K[j][0]} ({v:.2f}'.replace('.', ',')+' von 1,00)')]+([('Geändert', x[9])] if x[9] else [])
        return f'<article class="c" data-id="{i}" data-f="{i[0]}"{" data-p=1" if i in K.PILOT else ""}>{img(sh.slug(i)+".jpg", x[0]+": "+x[2])}<div class="b"><h3><span class="id">{i}</span>{E_(x[0])}</h3><p>{E_(x[2])}</p><p class="s">{n} von 6 Prüffragen mit Ja{"" if n >= 5 else ", muss überarbeitet werden"}{" · empfohlener Pilot" if i in K.PILOT else ""}</p>{pick(i)}<details><summary>Einzelheiten</summary><dl>'+''.join(f'<div><dt>{t}</dt><dd>{E_(str(s))}</dd></div>' for t, s in d)+f'<div><dt>Prüffragen</dt><dd><ul class="q">{q}</ul></dd></div></dl></details></div></article>'
    def pil(i):
        p = K.PILOT[i]; T = (('Bewegung', 'bewegung'), ('Klang', 'klang'), ('Rolle im Spiel', 'rolle'), ('Risiken', 'risiko'), ('Bringt für andere Figuren', 'nutzen')); return f'<section class="pil" id="p{i}"><h3><span class="id">{i}</span>{E_(K.K[i][0])}</h3><p>{E_(p["warum"])}</p>{pick(i)}<div class="scroll">{img(f"pilot_{i}_ansichten.jpg", K.K[i][0]+" von drei Seiten")}</div><div class="scroll">{img(f"pilot_{i}_verwandlung.jpg", "Verwandlung von "+K.K[i][0]+" in Stufen")}</div><dl class="two">'+''.join(f'<div><dt>{t}</dt><dd>{E_(p[k])}</dd></div>' for t, k in T)+'</dl></section>'
    md = lambda t: __import__('re').sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', E_(t))
    B = f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nexus Ascension: 56 Figuren zur Auswahl</title><style>{CSS}</style></head><body>
<header class="w"><h1>56 Figuren zur Auswahl</h1><p>Hier siehst du jedes Konzept als Bild, bevor irgendetwas gebaut wird. Setze bei allen Figuren, die du im Spiel haben willst, einen Haken. Unten kannst du deine Auswahl als Text kopieren und in den Chat einfügen.</p><p class="s">Alle Bilder stammen aus eigenem Code. Es sind Entwürfe und keine Aufnahmen aus dem Spiel. Die graue Person ist 1,80 m groß. Deine Haken bleiben auf diesem Gerät gespeichert.</p></header>
<nav><div class="w bar"><button data-fam="*">Alle 56</button><button data-fam="P">Empfohlene Piloten</button>{''.join(f'<button data-fam="{q}">{q} {E_(n)}</button>' for q, (n, _) in K.FAM.items())}</div></nav>
<main class="w"><h2>Alle auf einen Blick</h2><div class="big">{img('umrisse_alle.png', 'Alle 56 Figuren als schwarze Umrisse im gleichen Maßstab', False)}</div><h2>Größenvergleich</h2><div class="big scroll">{img('groessenvergleich.jpg', 'Ausgewählte Figuren auf einer Bodenlinie mit Meterangaben')}</div>
<h2 id="alle">Alle Figuren</h2>{''.join(f'<section class="fam"><h2>{q}. {E_(n)}</h2><div class="g">'+''.join(card(i) for i in K.K if i[0] == q)+'</div></section>' for q, (n, _) in K.FAM.items())}
<h2 id="piloten">Empfehlung: {len(K.PILOT)} Piloten</h2><p>Diese Gruppe ist so gewählt, dass jede Figur einen anderen Körper, einen anderen Gang und einen anderen Verwandlungsvorgang hat. Es ist ein Vorschlag, entscheiden musst du.</p><p>{md(K.SPAETER)}</p>{''.join(pil(i) for i in K.PILOT)}
<h2>Ehrliche Prüfung</h2><p>Die vollständige Tabelle steht in <a href="PRUEFTABELLE.md">PRUEFTABELLE.md</a>. Die Antworten sind ein Urteil am Bild und am Text. Gang und Spielweise lassen sich erst im Spiel wirklich prüfen.</p>{''.join(f'<p>{md(t)}</p>' for t in K.FAZIT if t)}</main>
<div class="sel"><div class="w"><b id="n" aria-live="polite"></b><button id="only" aria-pressed="false">Nur Auswahl zeigen</button><button id="clear">Leeren</button><button id="copy">Auswahl kopieren</button><div id="out" hidden style="width:100%"><textarea id="txt" readonly aria-label="Auswahl als Text"></textarea></div></div></div>
<script>{JS % json.dumps({i: x[0] for i, x in K.K.items()}, ensure_ascii=False)}</script></body></html>'''
    open(OUT+'/uebersicht.html', 'w', encoding='utf8', newline='\n').write(B); print('page', len(B)//1024, 'kB')
