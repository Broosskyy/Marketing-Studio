"""Builds the website of both games from site/: start page (German, English), Impressum and privacy page.

  DE_CONTROLLER="Name, street, town" DE_CONTACT=hello@example.com python3 tools/site/build.py FOLDER [ADDRESS]
  python3 tools/site/build.py --preview FOLDER      # with sample details, never for publishing

FOLDER is the folder "start" beside the games: Destroy Everything lies in ../ and Block City in ../block-city/.
Name, address and contact never lie in the repository. Without them nothing is written, because a public page
without an Impressum is not allowed. Optional: DE_PHONE, DE_VAT (USt-IdNr. or W-IdNr.).
Social media links come from site/links.json; empty ones are left out."""
import html,json,os,re,shutil,sys

ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE=os.path.join(ROOT,"site")
NAMES={"instagram":"Instagram","tiktok":"TikTok","youtube":"YouTube"}
esc=lambda text: html.escape(text,quote=True)

TEXT={
"de":dict(title="Destroy Everything und Block City – kostenlos im Browser",about="Zwei kostenlose Actionspiele für Handy und Computer: Werde als Mech riesig oder zerlege eine ganze Stadt aus Blöcken. Ohne Installation, ohne Anmeldung.",
  skip="Zum Inhalt",other="English",nav="Spiele",h1="Hier geht alles kaputt",tap="Tipp die Stadt an.",score="% der Stadt sind kaputt.",again="Stadt wieder aufbauen",play="Jetzt spielen",stop="Film anhalten",go="Film abspielen",
  eat=(("eat","World Eater","Friss alles, was kleiner ist als du. Dann den Rest."),("boss","Sechs Bosse","Jede Welt endet mit einem Riesen, der seine Angriffe ankündigt. Weich aus und schlag zurück."),("tower","Tower Defense","Sechs Karten, vier Türme, 15 Wellen. Oder endlos."),("arena","3D-Arena","Derselbe Mech, dieselben Bosse, mitten im Kampf in 3D.")),
  town=(("fly","Letzter steht","Du gegen 14 Computer-Kämpfer. Flieg über die Dächer, die Zone wird immer kleiner."),("team","Team 5 gegen 5","Das erste Team mit 20 K.o. gewinnt. Alle anderen steuert der Computer."),("duel","Duell","Fäuste, Tritte, Schild und der große Strahl. Eins gegen eins."),("build","Frei bauen","Wände, Böden und Rampen in Sekunden. Keine Gegner, endlos Material.")),
  grow_h="Vom Zwerg zum Riesen",grow_p="In jedem Lauf fängst du winzig an. Zieh den Regler und sieh, was aus dir wird.",size="Deine Größe",stand="Winzig|Halbstark|Ausgewachsen|Riesig",foe="Such dir einen Gegner aus",
  foes=("Eisenkoloss","Reaktor\u00adwächter","Hafen\u00adleviathan","Frost\u00adwächter","Magmatitan","Glitch-Tyrann"),
  fair_h="Einfach losspielen",
  fair=(("Kostet nichts","Keine Werbung, keine Käufe, keine Anmeldung."),("Läuft im Browser","Auf Handy, Tablet und Computer. Für Block City drehst du das Handy quer."),("Wie eine App","iPhone: in Safari „Teilen“, dann „Zum Home-Bildschirm“. Android: im Chrome-Menü „Zum Startbildschirm hinzufügen“."),("Dein Fortschritt","Er liegt nur in deinem Browser. Löschst du die Browserdaten, ist er weg.")),
  follow="Neue Videos gibt es hier",imprint="Impressum",privacy="Datenschutz",mail="Schreib uns",made="Gemacht mit Godot. Schriften: Lilita One und Nunito (SIL Open Font License)."),
"en":dict(title="Destroy Everything and Block City – free in your browser",about="Two free action games for phone and computer: grow into a giant mech or tear down a whole city made of blocks. No installation, no sign-up.",
  skip="Skip to content",other="Deutsch",nav="Games",h1="Everything here breaks",tap="Tap the city.",score="% of the city is gone.",again="Rebuild the city",play="Play now",stop="Pause film",go="Play film",
  eat=(("eat","World Eater","Eat everything smaller than you. Then the rest."),("boss_en","Six bosses","Every world ends with a giant that shows its attacks early. Dodge and strike back."),("tower","Tower Defense","Six maps, four towers, 15 waves. Or endless."),("arena","3D arena","The same mech, the same bosses, right in the fight in 3D.")),
  town=(("fly","Last one standing","You against 14 computer fighters. Fly over the roofs while the zone gets smaller."),("team","Team 5 vs 5","The first team with 20 knockouts wins. The computer controls everyone else."),("duel","Duel","Fists, kicks, shield and the big beam. One on one."),("build","Free build","Walls, floors and ramps in seconds. No enemies, endless material.")),
  grow_h="From tiny to giant",grow_p="You start every run tiny. Drag the slider and see what becomes of you.",size="Your size",stand="Tiny|Half grown|Full grown|Giant",foe="Pick an opponent",
  foes=("Iron Colossus","Reactor Sentinel","Harbor Leviathan","Frost Warden","Magma Titan","Glitch Tyrant"),
  fair_h="Just start playing",
  fair=(("Free","No ads, no purchases, no sign-up."),("Runs in your browser","On phone, tablet and computer. Turn your phone sideways for Block City."),("Like an app","iPhone: in Safari tap Share, then “Add to Home Screen”. Android: in the Chrome menu tap “Add to Home screen”."),("Your progress","It stays in your browser only. If you delete your browser data, it is gone.")),
  follow="New videos are here",imprint="Legal notice",privacy="Privacy",mail="Write to us",made="Made with Godot. Fonts: Lilita One and Nunito (SIL Open Font License)."),
}
FOES=("boss_colossus.webp","boss_sentinel.webp","boss_leviathan.webp","boss_frost_warden.webp","boss_magma_titan.webp","boss_glitch.svg")

def links():
    found=json.load(open(os.path.join(SITE,"links.json"),encoding="utf-8")); out=[]
    for key,address in found.items():
        if key not in NAMES: sys.exit("links.json: unknown entry %s" % key)
        if address and not re.fullmatch(r"https://[^\s\"<>]+",address): sys.exit("links.json: %s must be an https address" % key)
        if address: out.append((NAMES[key],address))
    return out

def footer(t,contact):
    return '<footer><div class="wrap"><nav aria-label="%s"><a href="impressum.html">%s</a><a href="datenschutz.html">%s</a><a href="mailto:%s">%s</a></nav><p>%s</p></div></footer>' % (esc(t["imprint"]),t["imprint"],t["privacy"],esc(contact),t["mail"],t["made"])

def head(lang,title,extra=""):
    return '<!doctype html>\n<html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><meta name="theme-color" content="#ff5b3a"><link rel="icon" href="img/favicon.png"><link rel="stylesheet" href="site.css">%s</head>\n<body>\n' % (lang,esc(title),extra)

def start(lang,contact,address):
    t=TEXT[lang]; file,other=("index.html","en.html") if lang=="de" else ("en.html","index.html")
    extra='<meta name="description" content="%s"><meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s">' % (esc(t["about"]),esc(t["title"]),esc(t["about"]))
    if address: extra+='<meta property="og:url" content="%s"><meta property="og:image" content="%simg/share.jpg"><meta name="twitter:card" content="summary_large_image">' % (esc(address+(file if lang=="en" else "")),esc(address))
    social="".join('<a href="%s">%s</a>' % (esc(link),name) for name,link in links())
    pick=lambda where,name,logo: '<a href="%s"><img src="img/%s.webp" alt="%s" width="900" height="%d"><b>%s</b></a>' % (where,logo,name,size(logo),t["play"])
    def stage(key,where,name,logo):
        rows=t[key]; first=rows[0]
        tabs="".join('<button type="button" aria-pressed="%s" data-film="%s" data-what="%s">%s</button>' % ("true" if row is first else "false",row[0],esc(row[2]),row[1]) for row in rows)
        return f'''<section class="stage {key}" id="{key}" aria-label="{name}">
<div class="film"><video src="clips/{first[0]}.mp4" poster="clips/{first[0]}.webp" muted loop playsinline preload="none" aria-hidden="true"></video><button class="halt" type="button" hidden data-stop="{t["stop"]}" data-go="{t["go"]}">{t["stop"]}</button></div>
<div class="wrap info"><div><img class="logo" src="img/{logo}.webp" alt="{name}" width="900" height="{size(logo)}" loading="lazy"><p class="what" aria-live="polite">{first[2]}</p></div><a class="play" href="{where}">{t["play"]}<span class="sr">: {name}</span></a><div class="tabs">{tabs}</div></div></section>'''
    foes="".join('<button type="button" aria-pressed="%s"><img src="img/%s" alt="" width="420" height="420" loading="lazy">%s</button>' % ("true" if file==FOES[4] else "false",file,name) for file,name in zip(FOES,t["foes"]))
    return head(lang,t["title"],extra+'<script src="start.js" defer></script>')+f'''<a class="skip" href="#eat">{t["skip"]}</a>
<main>
<div class="hero"><nav class="top" aria-label="{t["nav"]}"><a href="#eat">Destroy Everything</a><a href="#town">Block City</a><a href="{other}" hreflang="{"en" if lang=="de" else "de"}">{t["other"]}</a></nav>
<div class="say"><h1>{t["h1"]}</h1><p class="score" data-t="{t["score"]}">{t["tap"]}</p></div><canvas aria-hidden="true"></canvas><button class="again" type="button" hidden>{t["again"]}</button>
<div class="pick">{pick("../","Destroy Everything","logo_de")}{pick("../block-city/","Block City","logo_bc")}</div></div>
{stage("eat","../","Destroy Everything","logo_de")}
<section class="grow"><div class="wrap"><h2>{t["grow_h"]}</h2><p>{t["grow_p"]}</p><div class="duel"><img class="me" src="img/mk1.webp" alt="" width="420" height="420"><img class="boss" src="img/{FOES[4]}" alt="" width="420" height="420"></div></div>
<div class="ctl"><div class="wrap"><label for="size"><span>{t["size"]}</span><span id="stand" data-words="{t["stand"]}"></span></label><input type="range" id="size" min="0" max="100" value="12"><div class="foes" role="group" aria-label="{t["foe"]}">{foes}</div></div></div></section>
{stage("town","../block-city/","Block City","logo_bc")}
<section class="fair"><div class="wrap"><h2>{t["fair_h"]}</h2><div class="facts">{"".join("<div><h3>%s</h3><p>%s</p></div>" % row for row in t["fair"])}</div>{f'<h3 style="margin-top:44px">{t["follow"]}</h3><div class="social">{social}</div>' if social else ""}</div></section>
</main>
{footer(t,contact)}
</body></html>
'''

def size(name):
    """Height for the width in the page, read from the webp file itself (VP8X or VP8L header)."""
    raw=open(os.path.join(SITE,"img",name+".webp"),"rb").read(32)
    if raw[12:16]==b"VP8X": w,h=int.from_bytes(raw[24:27],"little")+1,int.from_bytes(raw[27:30],"little")+1
    else: sys.exit("%s.webp: unexpected format" % name)
    return round(h*900/w)

def legal(title,body,preview,contact):
    note='<p class="sample">Vorschau mit Beispieldaten. Hier stehen später deine echten Angaben.</p>' if preview else ""
    return head("de",title+" – Destroy Everything und Block City")+'<main class="wrap text"><p><a href="./">Zur Startseite</a></p>%s<h1>%s</h1>%s</main>\n%s\n</body></html>\n' % (note,title,body,footer(TEXT["de"],contact))

def imprint(controller,contact,phone,vat):
    lines="<br>".join(esc(part.strip()) for part in controller.split(",") if part.strip()); mail='<a href="mailto:%s">%s</a>' % ((esc(contact),)*2)
    body='<h2>Angaben nach § 5 DDG</h2><p>%s</p><h2>Kontakt</h2><p>E-Mail: %s%s</p>' % (lines,mail,"<br>Telefon: "+esc(phone) if phone else "")
    if vat: body+="<h2>Steuerliche Angabe</h2><p>%s</p>" % esc(vat)
    social=links(); body+="<h2>Gültig für</h2><p>Dieses Impressum gilt für diese Website, für die Spiele Destroy Everything und Block City und für unsere Profile in sozialen Netzwerken%s.</p>" % (": "+", ".join('<a href="%s">%s</a>' % (esc(link),name) for name,link in social) if social else "")
    return body+'<div lang="en"><h2>Legal notice</h2><p>The details above are the provider information required by German law. They also apply to our social media profiles. You can write to us in English at the e-mail address above.</p></div>'

def privacy(controller,contact):
    who=esc(controller); mail='<a href="mailto:%s">%s</a>' % ((esc(contact),)*2)
    return f'''<p>Kurz gesagt: Wir sammeln keine Daten über dich. Es gibt keine Cookies, keine Werbung und keine Analyse-Dienste.</p>
<h2>Verantwortlich</h2><p>{who}<br>{mail}</p>
<h2>Aufruf dieser Seite</h2><p>Website und Browser-Spiele liegen bei GitHub Pages (GitHub, Inc., USA). Beim Aufruf verarbeitet GitHub technisch bedingt deine IP-Adresse und speichert sie aus Sicherheitsgründen. Wir selbst sehen diese Daten nicht. Rechtsgrundlage ist unser berechtigtes Interesse an einer sicheren, erreichbaren Website (Art. 6 Abs. 1 Buchst. f DSGVO). Mehr dazu in der <a href="https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement">Datenschutzerklärung von GitHub</a>.</p>
<h2>Spielstand und Speicher im Browser</h2><p>Dein Spielstand und die Spieldateien werden nur in deinem Browser gespeichert, damit du weiterspielen und auch ohne Internet starten kannst. Sie werden nicht an uns übertragen. Du löschst sie, indem du die Daten dieser Website in deinem Browser löschst.</p>
<h2>Schriften und Bilder</h2><p>Alles kommt von dieser Website. Es werden keine Inhalte von anderen Anbietern geladen.</p>
<h2>E-Mail</h2><p>Schreibst du uns, nutzen wir deine Adresse und Nachricht nur, um dir zu antworten (Art. 6 Abs. 1 Buchst. f DSGVO). Danach löschen wir sie, sofern wir sie nicht gesetzlich aufbewahren müssen.</p>
<h2>Soziale Netzwerke</h2><p>Unsere Profile sind nur verlinkt. Erst wenn du einen Link antippst oder unser Profil besuchst, verarbeitet der jeweilige Anbieter deine Daten nach seinen eigenen Regeln.</p>
<h2>Deine Rechte</h2><p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung und Datenübertragbarkeit. Du kannst einer Verarbeitung aus berechtigtem Interesse widersprechen und dich bei einer Datenschutz-Aufsichtsbehörde beschweren.</p>
<h2>Die Spiele als App</h2><p>Für die Apps gelten eigene Erklärungen: <a href="../datenschutz.html">Destroy Everything</a> und <a href="../block-city/datenschutz.html">Block City</a>.</p>
<p>Stand: 28.12.2026</p>
<div lang="en"><h2>English summary</h2><p>We collect no data about you. There are no cookies, ads or analytics. The site is hosted on GitHub Pages (GitHub, Inc., USA), which processes your IP address for technical and security reasons. Your progress stays in your browser only. Contact and rights: write to {mail}. You may complain to a data protection authority.</p></div>'''

def main():
    args=sys.argv[1:]; preview="--preview" in args
    if preview: args.remove("--preview")
    if len(args) not in (1,2): sys.exit(__doc__)
    folder=args[0]; address=args[1].rstrip("/")+"/" if len(args)==2 else ""
    if address and not address.startswith("https://"): sys.exit("The address must start with https://")
    get=lambda name: os.environ.get(name,"").strip()
    controller,contact,phone,vat=("Dein Name, Musterstraße 1, 12345 Musterstadt","hallo@example.com","","") if preview else (get("DE_CONTROLLER"),get("DE_CONTACT"),get("DE_PHONE"),get("DE_VAT"))
    if len(controller)<10 or "," not in controller or not re.fullmatch(r"[^@\s\"<>]+@[^@\s\"<>]+\.[^@\s\"<>]+",contact):
        print("::warning::No website: DE_CONTROLLER (name, street, town) or DE_CONTACT (e-mail) is not set, so there would be no Impressum."); return
    if os.path.exists(folder) and os.listdir(folder): sys.exit("The folder is not empty: %s" % folder)
    pages={"index.html":start("de",contact,address),"en.html":start("en",contact,address),"impressum.html":legal("Impressum",imprint(controller,contact,phone,vat),preview,contact),"datenschutz.html":legal("Datenschutz",privacy(controller,contact),preview,contact)}
    shutil.copytree(SITE,folder,dirs_exist_ok=True,ignore=shutil.ignore_patterns("links.json","README.md"))
    for name,page in pages.items():
        open(os.path.join(folder,name),"w",encoding="utf-8").write(page)
    for name,page in pages.items():
        for link in re.findall(r'(?:src|href|poster)="([^"#:]+)"',page)+["clips/%s.%s" % (film,kind) for film in re.findall(r'data-film="([^"]+)"',page) for kind in ("mp4","webp")]:
            if not link.startswith("../") and link!="./" and not os.path.isfile(os.path.join(folder,link)): sys.exit("%s: %s is missing" % (name,link))
    print("Website written: %s" % ", ".join(pages))

if __name__=="__main__": main()
