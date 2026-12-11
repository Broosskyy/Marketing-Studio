"""Private Downloads und Verkaufspaket strikt trennen."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=True)
books={f'{name} - {lang.upper()}.{ext}':f'paid/{lang}.{ext}' for lang,name in [('de','Wir zwei'),('en','Us Two')] for ext in ['pdf','epub']}
def pack(name,files):
    path=out/(name+'.zip')
    with ZipFile(path,'w',ZIP_DEFLATED) as z:
        for filename,src in files.items():
            z.write(src,filename)
    with ZipFile(path) as z:
        assert set(z.namelist())==set(files) and z.testzip() is None
    print(path)
    return path
book=pack('Wir-zwei-Buch',books)
pack('Wir-zwei',{**books,'Karten - Cards.html':'paid/cards.html'})
pack('Shop-Entwurf',{'Kaufdatei/Wir-zwei-Buch.zip':book,'Angebot.txt':'ops/Angebot.txt',**{f'Probe/{l}.pdf':f'shop/{l}.pdf' for l in ['de','en']},**{f'Cover/{l}.png':f'media/{l}.png' for l in ['de','en']}})
pack('Winterduo',{'Weihnachtsfall.html':'stories/Stern.html','Mondabenteuer.html':'stories/Mond.html'})
pack('Leseprobe',{p.name:p for p in map(Path,['shop/index.html','shop/de.pdf','shop/en.pdf'])})
