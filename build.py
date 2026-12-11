from pathlib import Path
import json,zipfile,html,random,fitz
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
for n,f in [('book','Serif'),('it','Serif-Italic'),('label','Sans-Bold')]:fm.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/DejaVu'+f+'.ttf'))
Q=[l.split('\t') for i in '123' for l in Path('q'+i+'.tsv').read_text().splitlines() if l.strip()]
assert len(Q)==365 and all(len(x)==2 for x in Q)
C=['Alltag|Kindheit|Erste Begegnungen|Humor|Mit allen Sinnen|Nähe|Vertrauen|Wenn es knirscht|Freundschaft|Werte|Unterwegs|Fantasie|Träume|Zuhause|Unsere Zukunft','Daily life|Childhood|First impressions|Humour|The senses|Closeness|Trust|Disagreements|Friendship|Values|On the road|Imagination|Dreams|Home|Our future']
C=[t.split('|') for t in C]
names=['Wir zwei','Us Two']
intro=['Sucht euch eine Frage aus. Eine Person erzählt, die andere hört zu. Fragt nach einem kleinen Detail, dann tauscht die Rollen. Jede Frage darf ohne Erklärung weiterziehen.','Choose a question. One of you tells a story while the other listens. Ask about one small detail, then switch roles. Either of you can pass at any time.']
sample=[25*i for i in range(15)]+[25*i+7 for i in range(10)]
ink='#402237';red='#bd3d45';cream='#fff7e8';pink='#ffb3aa'
def fill(s):p.setFillColor(s)
def line(y,t,size=12,font='book',col=ink,x=26):
 fill(col);p.setFont(font,size);p.drawString(x,640-y,t)
def para(y,t,size=17,w=305,font='book',col=ink):
 for l in simpleSplit(t,font,size,w):
  line(y,l,size,font,col);y+=size*1.35
 return y
def bg(col=cream):fill(col);p.rect(0,0,360,640,fill=1,stroke=0)
def art(y):
 p.saveState();p.translate(180,640-y)
 for x,c in [(-55,red),(55,pink)]:
  fill(c);p.circle(x,0,92,fill=1,stroke=0);p.wedge(x-55,-107,x+55,3,180 if x<0 else 270,90,fill=1,stroke=0)
 fill(ink);path=p.beginPath();path.moveTo(0,73.75);path.curveTo(-49,39,-49,-39,0,-73.75);path.curveTo(49,-39,49,39,0,73.75);p.drawPath(path,fill=1,stroke=0)
 line(636,'✦',22,'label',cream,-9);p.restoreState()
def pdf(file,ids):
 global p
 p=Canvas(file+'.pdf',pagesize=(360,640));p.setTitle(title);p.setAuthor('Wir zwei / Us Two')
 bg();line(47,'01    /    '+lang.upper()+'     •     '+['GESPRÄCHSKARTEN','CONVERSATION CARDS'][a],10,'label',red)
 line(144,title,63,'it');para(192,str(len(ids))+[' Fragen für mehr Nähe',' questions to bring us closer'][a],17)
 art(375);line(574,['Ein Abend. Zwei Stimmen.','One evening. Two voices.'][a],19,'it');line(607,['ZEIT ZU ZWEIT','TIME FOR TWO'][a],10,'label',red);p.showPage()
 bg();line(55,['So geht’s','How to play'][a],30,'it');para(95,intro[a],15)
 for i,t in enumerate(cats):
  y=255+i*24;line(y,'%02d'%(i+1),10,'label',red);line(y,t,14,x=66);p.linkAbsolute(t,str(i),(22,640-y-5,335,640-y+16),thickness=0)
 p.showPage()
 for i,t in enumerate(cats):
  group=[j for j in ids if j//25==i]
  for k in range(0,len(group),3):
   bg()
   if k==0:p.bookmarkPage(str(i));p.addOutlineEntry(t,str(i))
   line(44,'%02d    /    '%(i+1)+t.upper(),12,'label',red)
   for b,j in enumerate(group[k:k+3]):
    y=82+b*175;line(y,'%03d'%(j+1),11,'label',red);s=19
    while len(simpleSplit(q[j],'book',s,305))*s*1.35>136:s-=1
    assert s>=13
    para(y+31,q[j],s)
   line(613,title,14,'it');line(613,str(p.getPageNumber()),10,'label',red,305);p.showPage()
 p.save();d=fitz.open(file+'.pdf')
 if len(ids)==365:d[0].get_pixmap(matrix=fitz.Matrix(3,3)).save('media/'+lang+'.png')
def epub():
 esc=html.escape
 with zipfile.ZipFile('paid/'+lang+'.epub','w') as z:
  z.writestr('mimetype','application/epub+zip')
  def put(n,s):z.writestr(n,s,compress_type=8)
  put('META-INF/container.xml','<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="package.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
  def page(s):return f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{lang}"><head><title>{title}</title><style>p{{line-height:1.55;margin-bottom:2em;break-inside:avoid}} h2{{break-before:page}} small{{font-weight:bold}}</style></head><body>{s}</body></html>'
  put('nav.xhtml',page('<h1>'+title+'</h1><p>'+intro[a]+'</p><nav epub:type="toc"><ol>'+''.join(f'<li><a href="book.xhtml#c{i}">{t}</a></li>' for i,t in enumerate(cats))+'</ol></nav>'))
  put('book.xhtml',page(''.join((f'<h2 id="c{j//25}">{cats[j//25]}</h2>' if j%25==0 else '')+f'<p><small>{j+1:03}</small><br/>{esc(t)}</p>' for j,t in enumerate(q))))
  z.write('media/'+lang+'.png','cover.png')
  put('package.opf',f'<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">urn:wirzwei:365:{lang}</dc:identifier><dc:title>{title}</dc:title><dc:language>{lang}</dc:language><meta property="dcterms:modified">2026-12-11T00:00:00Z</meta></metadata><manifest><item id="cover" href="cover.png" media-type="image/png" properties="cover-image"/><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="book" href="book.xhtml" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="nav"/><itemref idref="book"/></spine></package>')
for a,lang in enumerate(['de','en']):
 title=names[a];q=[v[a] for v in Q];cats=C[a];assert len(set(q))==365
 pdf('paid/'+lang,list(range(365)));pdf('shop/'+lang,sample);epub()
for file,ids in [('shop/index',sample),('paid/cards',list(range(365)))]:
 Path(file+'.html').write_text(Path('template.html').read_text().replace('DATASET',json.dumps([[i,Q[i]] for i in ids],ensure_ascii=False)).replace('CATEGORIES',json.dumps(C,ensure_ascii=False)))
