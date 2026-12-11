import fitz,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from playwright.sync_api import sync_playwright
Q=[l.split('\t') for i in '123' for l in Path('q'+i+'.tsv').read_text().splitlines() if l.strip()]
for a,lang in enumerate(['de','en']):
 with zipfile.ZipFile('paid/'+lang+'.epub') as z:
  assert z.testzip()==None
  for f in z.namelist():
   if f.endswith(('.xml','.opf','.xhtml')):ET.fromstring(z.read(f))
  assert len(ET.fromstring(z.read('book.xhtml')).findall('.//{*}p'))==365
 for folder,n in [('paid',365),('shop',25)]:
  doc=fitz.open(folder+'/'+lang+'.pdf')
  content=' '.join(' '.join(pg.get_text().split()) for pg in doc)
  seen=sum(' '.join(x[a].split()) in content for x in Q);print(folder,lang,len(doc),seen)
  assert seen==n and len(doc[1].get_links())==15
  for p in doc:
   for x,y,r,b,*_ in p.get_text('words'):assert x>=0 and r<=360 and b<640
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for file,n in [('paid/cards.html',365),('shop/index.html',25)]:
  tab=br.new_page(viewport={'width':320,'height':665},locale='de-DE')
  tab.set_content(Path(file).read_text())
  for i in [0,1]:
   assert tab.evaluate('''()=>{let s=new Set;for(let i=0;i<data.length;i++){s.add(document.querySelector('#question').textContent);if(document.body.scrollWidth>320)throw Error('overflow');document.querySelector('#next').click()}return s.size}''')==n
   tab.click('#lang')
  tab.select_option('#topic',index=15)
  assert tab.is_disabled('#next')==(n==25)
  tab.select_option('#topic',index=1);tab.click('#mix');tab.click('#prev')
  if n==365:
   tab.click('#giftlabel');tab.fill('input','Für uns');tab.click('#give');assert tab.inner_text('#note')=='Für uns'
  for route in [16,17,18]:
   tab.select_option('#topic',index=route)
   assert tab.evaluate('pool.length===5 && pool.every(([i])=>!!hints[i])')
   tab.click('#prompt');assert tab.is_visible('#detail')
   tab.click('#save')
  tab.select_option('#topic',index=19)
  assert tab.evaluate('pool.length')==3
  for _ in range(3):tab.click('#save')
  assert tab.evaluate('pool.length')==n
  print(file,'OK')
 br.close()
