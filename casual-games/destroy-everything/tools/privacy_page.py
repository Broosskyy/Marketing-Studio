"""Writes datenschutz.html (German and English) into a finished web export, from docs/store/DATENSCHUTZ.md.

  DE_CONTROLLER="Name, street, town" DE_CONTACT=hello@example.com python3 tools/privacy_page.py FOLDER

The name, address and contact are never stored in the repository; the build takes them from repository
variables. Without them, or while the text still has an open [placeholder], no page is written.
"""
import html,os,re,sys

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE="body{margin:0;background:#101b2d;color:#fff6df;font:17px/1.6 system-ui,sans-serif}main{max-width:720px;margin:auto;padding:24px 18px 60px}h1{color:#ffd98a;font-size:26px}h2{color:#ffd98a;margin-top:40px}a{color:#7dbdff}li{margin:10px 0}"

def sections(text):
    found=dict(re.findall(r"^## (Deutsch|English)\n(.*?)(?=^## |\Z)",text,re.M|re.S))
    if set(found)!={"Deutsch","English"}: raise ValueError("DATENSCHUTZ.md: German and English section expected")
    return found["Deutsch"].strip(),found["English"].strip()

def fill(text,controller,contact):
    for whole in ("[Name], [ladungsfähige Anschrift], [E-Mail]","[Name], [address], [e-mail]"): text=text.replace(whole,controller+", "+contact)
    text=text.replace("[E-Mail]",contact).replace("[e-mail]",contact)
    left=re.findall(r"\[[^\]]*\]",text.replace(controller,"").replace(contact,""))
    if left: raise ValueError("Still open: "+", ".join(left))
    return text

def markup(text):
    line=lambda value: re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",html.escape(value.strip(),quote=False))
    out=[]; listed=False
    for row in filter(str.strip,text.split("\n")):
        item=re.match(r"\d+\. (.*)",row)
        if bool(item)!=listed: out.append("<ol>" if item else "</ol>"); listed=bool(item)
        out.append("<li>%s</li>" % line(item.group(1)) if item else "<p>%s</p>" % line(row))
    return "\n".join(out+(["</ol>"] if listed else []))

def page(source,controller,contact):
    german,english=(markup(fill(part,controller,contact)) for part in sections(source))
    return ('<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Datenschutz – Destroy Everything</title><style>%s</style>'
        '<main><p><a href="#english">English version below</a> · <a href="start/impressum.html">Impressum</a></p><h1>Datenschutzerklärung – Destroy Everything</h1>\n%s\n<section lang="en"><h2 id="english">Privacy policy – Destroy Everything</h2>\n%s\n</section></main></html>\n') % (STYLE,german,english)

def main():
    if len(sys.argv)!=2 or not os.path.isdir(sys.argv[1]): sys.exit(__doc__)
    controller=os.environ.get("DE_CONTROLLER","").strip(); contact=os.environ.get("DE_CONTACT","").strip()
    if len(controller)<10 or "@" not in contact: print("No privacy page: DE_CONTROLLER (name and address) or DE_CONTACT (e-mail) is not set."); return
    try: result=page(open(os.path.join(ROOT,"docs","store","DATENSCHUTZ.md"),encoding="utf-8").read(),controller,contact)
    except ValueError as error: sys.exit("No privacy page: %s" % error)
    open(os.path.join(sys.argv[1],"datenschutz.html"),"w",encoding="utf-8").write(result)
    print("Privacy page written: datenschutz.html")

if __name__=="__main__": main()
