"""Builds the website of ONE game from site/: start page (German, English), Impressum and privacy page.
Destroy Everything and Block City are separate games with separate websites; neither page mentions the other.

  DE_CONTROLLER="Name, street, town" DE_CONTACT=hello@example.com python3 tools/site/build.py GAME FOLDER [ADDRESS]
  python3 tools/site/build.py --preview GAME FOLDER      # with sample details, never for publishing

GAME is destroy-everything or block-city. FOLDER is the folder "start" inside the folder of the game, which lies in ../.
Name, address and contact never lie in the repository. Without them nothing is written, because a public page
without an Impressum is not allowed. Optional: DE_PHONE, DE_VAT (USt-IdNr. or W-IdNr.).
Social media links come from site/GAME/links.json; empty ones are left out."""
import html,json,os,re,shutil,sys

ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE=os.path.join(ROOT,"site")
NAMES={"instagram":"Instagram","tiktok":"TikTok","youtube":"YouTube"}
esc=lambda text: html.escape(text,quote=True)

GAMES={"destroy-everything":("Destroy Everything","#34413f"),"block-city":("Block City","#4b4d50")}
GAME=""     # set by main()

SHARED={
"de":dict(other="English",play="Jetzt spielen",menu="Seiten",
  free=("Kostet nichts","Es gibt keine Werbung, keine Käufe und keine Anmeldung."),app=("Auf den Startbildschirm","iPhone: in Safari auf „Teilen“ tippen, dann „Zum Home-Bildschirm“. Android: im Chrome-Menü „Zum Startbildschirm hinzufügen“."),kept=("Dein Spielstand","Er liegt nur in deinem Browser. Löschst du die Browserdaten, ist er weg."),
  imprint="Impressum",privacy="Datenschutz",mail="Schreib uns"),
"en":dict(other="Deutsch",play="Play now",menu="Pages",
  free=("It is free","There are no ads, no purchases and no sign-up."),app=("Add it to your home screen","iPhone: tap Share in Safari, then “Add to Home Screen”. Android: tap “Add to Home screen” in the Chrome menu."),kept=("Your progress","It is stored in your browser only. If you delete your browser data, it is gone."),
  imprint="Legal notice",privacy="Privacy",mail="Write to us")}
TEXT={
"destroy-everything":{
"de":dict(title="Destroy Everything – kostenlos im Browser spielen",about="Du bist ein kleiner Roboter und frisst alles, was kleiner ist als du. Kostenlos im Browser, ohne Installation und Anmeldung.",
  lead="Du bist ein kleiner Roboter und frisst alles, was kleiner ist als du. Mit jedem Bissen wirst du größer. Scroll nach unten, er läuft mit.",count="% gefressen",
  zones=(("reactor","eat","World Eater","So fängt jeder Lauf an: winzig, zwischen Kisten und Reifen. Ein paar Minuten später frisst du Lagerhallen."),
    ("harbor","boss","Sechs Bosse","Am Ende jeder Welt wartet ein Riese. Er zeigt dir vorher, wo er hinschlägt. Weich aus und schlag zurück."),
    ("frost","tower","Tower Defense","Du baust vier Arten von Türmen auf sechs Karten und hältst 15 Wellen durch. Oder du spielst endlos weiter."),
    ("magma","arena","3D-Arena","Derselbe Roboter und dieselben Bosse, aber du stehst mittendrin.")),
  boss="Der hier ist noch zu groß für dich. Im Spiel wächst du weiter.",overlord="Violetter Kampfroboter mit zwei Kanonen",runs=("Läuft im Browser","Auf Handy, Tablet und Computer, ohne Download."),made="Gemacht mit Godot. Schrift: Saira (SIL Open Font License)."),
"en":dict(title="Destroy Everything – play free in your browser",about="You are a small robot and you eat everything smaller than you. Free in your browser, no installation, no sign-up.",
  lead="You are a small robot and you eat everything smaller than you. Every bite makes you bigger. Scroll down, he runs along.",count="% eaten",
  zones=(("reactor","eat","World Eater","Every run starts like this: tiny, between crates and tyres. A few minutes later you eat warehouses."),
    ("harbor","boss_en","Six bosses","A giant waits at the end of every world. It shows you where it is going to hit. Dodge, then strike back."),
    ("frost","tower","Tower Defense","You build four kinds of towers on six maps and hold out for 15 waves. Or you keep going without an end."),
    ("magma","arena","3D arena","The same robot and the same bosses, but you stand right among them.")),
  boss="This one is still too big for you. You keep growing in the game.",overlord="Purple battle robot with two cannons",runs=("Runs in your browser","On phone, tablet and computer, without a download."),made="Made with Godot. Font: Saira (SIL Open Font License).")},
"block-city":{
"de":dict(title="Block City – kostenlos im Browser spielen",about="Ein Browserspiel in einer Stadt aus Blöcken. Du fliegst, kämpfst und baust, und jede Wand geht kaputt. Kostenlos und ohne Anmeldung.",
  lead="Das ist die Stadt aus dem Spiel. Zieh, um sie zu drehen. Tipp auf ein Haus, um es zu sprengen.",tools=("Sprengen","Bauen"),broken="% Blöcke kaputt",mend="Alles reparieren",view="Drehbare 3D-Ansicht der Stadt",
  places=(("last","Letzter steht","fly","Du gegen 14 Kämpfer, die der Computer steuert. Die Zone wird immer kleiner, und fliegen könnt ihr alle."),
    ("team","Team 5 gegen 5","team","Blau gegen Rot. Wer zuerst 20 K.o. hat, gewinnt. Deine vier Mitspieler und die Gegner steuert der Computer."),
    ("duel","Duell","duel","Einer gegen einen, mit Fäusten, Tritten, Schild und einem großen Strahl."),
    ("build","Frei bauen","build","Keine Gegner und endlos Material. Tipp auf den Platz: Hier stellst du Wände auf, wie im Spiel.")),facts="Gut zu wissen",
  runs=("Läuft im Browser","Auf Handy, Tablet und Computer, ohne Download. Am Handy drehst du das Gerät quer."),made="Gemacht mit Godot. Schrift: Overpass (SIL Open Font License)."),
"en":dict(title="Block City – play free in your browser",about="A browser game in a city made of blocks. You fly, fight and build, and every wall breaks. Free and without sign-up.",
  lead="This is the city from the game. Drag to turn it. Tap a building to blow it up.",tools=("Blow up","Build"),broken="% blocks broken",mend="Repair everything",view="3D view of the city that you can turn",
  places=(("last","Last standing","fly","You against 14 fighters controlled by the computer. The zone keeps getting smaller, and all of you can fly."),
    ("team","Team 5 vs 5","team","Blue against red. The first team with 20 knockouts wins. The computer controls your four teammates and the enemies."),
    ("duel","Duel","duel","One against one, with fists, kicks, a shield and a big beam."),
    ("build","Free build","build","No enemies and endless material. Tap the open ground: you put up walls here, as in the game.")),facts="Good to know",
  runs=("Runs in your browser","On phone, tablet and computer, without a download. Turn your phone sideways."),made="Made with Godot. Font: Overpass (SIL Open Font License).")}}

text=lambda lang: SHARED[lang]|TEXT[GAME][lang]
film=lambda name: '<video src="clips/%s.mp4" poster="clips/%s.webp" muted loop playsinline preload="none" aria-hidden="true"></video>' % (name,name)
facts=lambda t: "".join("<div><h3>%s</h3><p>%s</p></div>" % t[key] for key in ("runs","free","app","kept"))

def links():
    found=json.load(open(os.path.join(SITE,GAME,"links.json"),encoding="utf-8")); out=[]
    for key,address in found.items():
        if key not in NAMES: sys.exit("links.json: unknown entry %s" % key)
        if address and not re.fullmatch(r"https://[^\s\"<>]+",address): sys.exit("links.json: %s must be an https address" % key)
        if address: out.append((NAMES[key],address))
    return out

def footer(t,contact):
    social="".join('<a href="%s">%s</a>' % (esc(link),place) for place,link in links())
    return '<footer><a href="impressum.html">%s</a><a href="datenschutz.html">%s</a><a href="mailto:%s">%s</a>%s<p>%s</p></footer>' % (t["imprint"],t["privacy"],esc(contact),t["mail"],social,t["made"])

def head(lang,title,extra="",sheet="site.css"):
    return '<!doctype html>\n<html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><meta name="theme-color" content="%s"><link rel="icon" href="img/favicon.png"><link rel="stylesheet" href="%s">%s</head>\n<body>\n' % (lang,esc(title),GAMES[GAME][1],sheet,extra)

def start(lang,contact,address):
    t=text(lang); name=GAMES[GAME][0]; file,other=("index.html","en.html") if lang=="de" else ("en.html","index.html")
    extra='<meta name="description" content="%s"><meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s">' % (esc(t["about"]),esc(t["title"]),esc(t["about"]))
    if address: extra+='<meta property="og:url" content="%s"><meta property="og:image" content="%simg/share.jpg"><meta name="twitter:card" content="summary_large_image">' % (esc(address+(file if lang=="en" else "")),esc(address))
    language='<a href="%s" hreflang="%s">%s</a>' % (other,"en" if lang=="de" else "de",t["other"])
    logo='<h1><img class="logo" src="img/logo.webp" alt="%s" width="900" height="%d"></h1>' % (name,size("logo"))
    return head(lang,t["title"],extra)+(level if GAME=="destroy-everything" else city)(t,logo,footer(t,contact).replace("<footer>","<footer>"+language,1))+"</body></html>\n"

def level(t,logo,foot):
    """Destroy Everything: the page is one long level, start.js lets the robot run through it."""
    zones="".join('<section class="zone %s" data-floor="%s"><div class="text"><h2>%s</h2><p>%s</p>%s</div></section>\n' % (floor,floor,title,words,film(clip)) for floor,clip,title,words in t["zones"])
    return f'''<div class="bar"><p class="count" data-t="{t["count"]}"></p><a class="go" href="../">{t["play"]}</a></div>
<main>
<section class="zone" data-floor="scrapyard"><div class="text">{logo}<p class="lead">{t["lead"]}</p></div></section>
{zones}<section class="zone neon" data-floor="neon"><div class="last"><img src="img/overlord.webp" alt="{t["overlord"]}" width="460" height="460"><p>{t["boss"]}</p><a class="go" href="../">{t["play"]}</a></div>
<div class="end"><div class="facts">{facts(t)}</div>{foot}</div></section>
</main>
<script src="start.js"></script>
'''

def city(t,logo,foot):
    """Block City: the city of the game in 3D, beside it a signpost with the places."""
    signs="".join('<li><a href="#%s">%s</a></li>' % (key,title) for key,title,_,_ in t["places"]+(("facts",t["facts"],"",""),))
    places="".join('<article class="place" id="%s"><h2>%s</h2><p>%s</p>%s</article>\n' % (key,title,words,film(clip)) for key,title,clip,words in t["places"])
    return f'''<div class="city"><canvas role="img" aria-label="{t["view"]}"></canvas><div class="broken" data-t="{t["broken"]}" hidden><span></span><button type="button">{t["mend"]}</button></div>
<div class="hand" hidden><button type="button" aria-pressed="true">{t["tools"][0]}</button><button type="button" aria-pressed="false">{t["tools"][1]}</button></div></div>
<main class="post">{logo}<p class="lead">{t["lead"]}</p>
<nav aria-label="{t["menu"]}"><ul class="signs">{signs}</ul></nav>
<a class="go" href="../">{t["play"]}</a>
{places}<article class="place" id="facts"><h2>{t["facts"]}</h2>{facts(t)}</article>
{foot}</main>
<script src="world.js"></script><script src="start.js"></script>
'''

def size(name):
    """Height for the width in the page, read from the webp file itself (VP8X or VP8L header)."""
    raw=open(os.path.join(SITE,GAME,"img",name+".webp"),"rb").read(32)
    if raw[12:16]==b"VP8X": w,h=int.from_bytes(raw[24:27],"little")+1,int.from_bytes(raw[27:30],"little")+1
    else: sys.exit("%s.webp: unexpected format" % name)
    return round(h*900/w)

def legal(title,body,preview,contact):
    note='<p class="sample">Vorschau mit Beispieldaten. Hier stehen später deine echten Angaben.</p>' if preview else ""
    return head("de",title+" – "+GAMES[GAME][0],sheet="legal.css")+'<main><p><a href="./">Zur Startseite</a></p>%s<h1>%s</h1>%s</main>\n%s\n</body></html>\n' % (note,title,body,footer(text("de"),contact))

def imprint(controller,contact,phone,vat):
    lines="<br>".join(esc(part.strip()) for part in controller.split(",") if part.strip()); mail='<a href="mailto:%s">%s</a>' % ((esc(contact),)*2)
    body='<h2>Angaben nach § 5 DDG</h2><p>%s</p><h2>Kontakt</h2><p>E-Mail: %s%s</p>' % (lines,mail,"<br>Telefon: "+esc(phone) if phone else "")
    if vat: body+="<h2>Steuerliche Angabe</h2><p>%s</p>" % esc(vat)
    social=links(); body+="<h2>Gültig für</h2><p>Dieses Impressum gilt für diese Website, für das Spiel %s und für unsere Profile zu diesem Spiel in sozialen Netzwerken%s.</p>" % (GAMES[GAME][0],": "+", ".join('<a href="%s">%s</a>' % (esc(link),name) for name,link in social) if social else "")
    return body+'<div lang="en"><h2>Legal notice</h2><p>The details above are the provider information required by German law. They also apply to our social media profiles. You can write to us in English at the e-mail address above.</p></div>'

def privacy(controller,contact):
    who=esc(controller); mail='<a href="mailto:%s">%s</a>' % ((esc(contact),)*2)
    return f'''<p>Kurz gesagt: Wir sammeln keine Daten über dich. Es gibt keine Cookies, keine Werbung und keine Analyse-Dienste.</p>
<h2>Verantwortlich</h2><p>{who}<br>{mail}</p>
<h2>Aufruf dieser Seite</h2><p>Website und Browser-Spiel liegen bei GitHub Pages (GitHub, Inc., USA). Beim Aufruf verarbeitet GitHub technisch bedingt deine IP-Adresse und speichert sie aus Sicherheitsgründen. Wir selbst sehen diese Daten nicht. Rechtsgrundlage ist unser berechtigtes Interesse an einer sicheren, erreichbaren Website (Art. 6 Abs. 1 Buchst. f DSGVO). Mehr dazu in der <a href="https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement">Datenschutzerklärung von GitHub</a>.</p>
<h2>Spielstand und Speicher im Browser</h2><p>Dein Spielstand und die Spieldateien werden nur in deinem Browser gespeichert, damit du weiterspielen und auch ohne Internet starten kannst. Sie werden nicht an uns übertragen. Du löschst sie, indem du die Daten dieser Website in deinem Browser löschst.</p>
<h2>Schriften und Bilder</h2><p>Alles kommt von dieser Website. Es werden keine Inhalte von anderen Anbietern geladen.</p>
<h2>E-Mail</h2><p>Schreibst du uns, nutzen wir deine Adresse und Nachricht nur, um dir zu antworten (Art. 6 Abs. 1 Buchst. f DSGVO). Danach löschen wir sie, sofern wir sie nicht gesetzlich aufbewahren müssen.</p>
<h2>Soziale Netzwerke</h2><p>Unsere Profile sind nur verlinkt. Erst wenn du einen Link antippst oder unser Profil besuchst, verarbeitet der jeweilige Anbieter deine Daten nach seinen eigenen Regeln.</p>
<h2>Deine Rechte</h2><p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung und Datenübertragbarkeit. Du kannst einer Verarbeitung aus berechtigtem Interesse widersprechen und dich bei einer Datenschutz-Aufsichtsbehörde beschweren.</p>
<h2>Das Spiel als App</h2><p>Für die App gilt eine <a href="../datenschutz.html">eigene Erklärung</a>.</p>
<p>Stand: 28.12.2026</p>
<div lang="en"><h2>English summary</h2><p>We collect no data about you. There are no cookies, ads or analytics. The site is hosted on GitHub Pages (GitHub, Inc., USA), which processes your IP address for technical and security reasons. Your progress stays in your browser only. Contact and rights: write to {mail}. You may complain to a data protection authority.</p></div>'''

def main():
    global GAME
    args=sys.argv[1:]; preview="--preview" in args
    if preview: args.remove("--preview")
    if len(args) not in (2,3) or args[0] not in GAMES: sys.exit(__doc__)
    GAME,folder=args[:2]; address=args[2].rstrip("/")+"/" if len(args)==3 else ""
    if address and not address.startswith("https://"): sys.exit("The address must start with https://")
    get=lambda name: os.environ.get(name,"").strip()
    controller,contact,phone,vat=("Dein Name, Musterstraße 1, 12345 Musterstadt","hallo@example.com","","") if preview else (get("DE_CONTROLLER"),get("DE_CONTACT"),get("DE_PHONE"),get("DE_VAT"))
    if len(controller)<10 or "," not in controller or not re.fullmatch(r"[^@\s\"<>]+@[^@\s\"<>]+\.[^@\s\"<>]+",contact):
        print("::warning::No website: DE_CONTROLLER (name, street, town) or DE_CONTACT (e-mail) is not set, so there would be no Impressum."); return
    if os.path.exists(folder) and os.listdir(folder): sys.exit("The folder is not empty: %s" % folder)
    pages={"index.html":start("de",contact,address),"en.html":start("en",contact,address),"impressum.html":legal("Impressum",imprint(controller,contact,phone,vat),preview,contact),"datenschutz.html":legal("Datenschutz",privacy(controller,contact),preview,contact)}
    shutil.copytree(os.path.join(SITE,GAME),folder,dirs_exist_ok=True,ignore=shutil.ignore_patterns("links.json")); shutil.copy(os.path.join(SITE,"legal.css"),folder)
    for name,page in pages.items():
        open(os.path.join(folder,name),"w",encoding="utf-8").write(page)
    for name,page in pages.items():
        for link in re.findall(r'(?:src|href|poster)="([^"#:]+)"',page):
            if not link.startswith("../") and link!="./" and not os.path.isfile(os.path.join(folder,link)): sys.exit("%s: %s is missing" % (name,link))
    print("Website of %s written: %s" % (GAMES[GAME][0],", ".join(pages)))

if __name__=="__main__": main()
