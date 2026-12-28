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
  skip="Zum Inhalt",other="English",h1="Zwei Spiele, in denen alles kaputtgeht",play="Jetzt spielen",free="Kostenlos im Browser",eat="Kleiner Mech. Großer Hunger. Werde riesig.",city="Eine Stadt aus Blöcken. Jede Wand geht kaputt.",hint="Kostenlos. Handy quer halten.",
  eat_h="Friss alles. Werde riesig.",eat_p="Erst weichst du Mülltonnen aus. Ein paar Minuten später verschlingst du ganze Gebäude und stehst einem Boss gegenüber, der noch größer ist als du.",
  shots=(("02_scrapyard","Räum sechs Welten leer"),("03_magma_boss","Besiege sechs Bosse"),("04_frost","Weich neuen Gefahren aus"),("07_tower_defense","Halte 15 Wellen auf"),("06_skins","Spiel dir Skins frei")),
  eat_modes=(("World Eater","Fressen, wachsen, Boss besiegen. In jeder Stufe holst du bis zu drei Sterne."),("Tower Defense","Sechs Karten, vier Türme zum Aufwerten. 15 Wellen oder endlos."),("Dungeon","Fünf Etagen mit Relikten, die deinen Lauf verändern."),("3D-Arena","Der Mech von hinten, mitten in der Stadt, gegen die Bosse in 3D.")),
  city_h="Letzter in der Stadt gewinnt",city_p="Lauf durch die Straßen, flieg über die Dächer, bau dir Deckung oder fahr mitten durch. Deine Gegner und Mitspieler steuert der Computer.",
  wide=(("01_team","Team: fünf gegen fünf"),("02_duel","Duell: Fäuste und Energiestrahl"),("03_last_one","Letzter steht: Die Zone schrumpft")),
  city_modes=(("Letzter steht","Du gegen 14 Computer-Kämpfer, und die Zone wird immer kleiner."),("Team 5 gegen 5","Das erste Team mit 20 K.o. gewinnt."),("Duell","Fäuste, Tritte, Schild und der große Strahl."),("Frei bauen","Keine Gegner, endlos Material.")),
  fair_h="Einfach losspielen",fair_p="Beide Spiele kosten nichts. Es gibt keine Werbung, keine Käufe und keine Anmeldung.",
  fair=(("Ohne Installation","Seite öffnen, kurz laden, spielen. Auf Handy, Tablet und Computer."),("Auf dem Startbildschirm","iPhone: in Safari auf „Teilen“, dann „Zum Home-Bildschirm“. Android: im Chrome-Menü auf „Zum Startbildschirm hinzufügen“."),("Dein Fortschritt","Er liegt nur in deinem Browser. Löschst du die Browserdaten, ist er weg.")),
  follow="Neue Videos gibt es hier",imprint="Impressum",privacy="Datenschutz",mail="Schreib uns",made="Gemacht mit Godot. Schriften: Lilita One und Nunito (SIL Open Font License)."),
"en":dict(title="Destroy Everything and Block City – free in your browser",about="Two free action games for phone and computer: grow into a giant mech or tear down a whole city made of blocks. No installation, no sign-up.",
  skip="Skip to content",other="Deutsch",h1="Two games where everything breaks",play="Play now",free="Free in your browser",eat="Tiny mech. Huge appetite. Become a giant.",city="A city made of blocks. Every wall breaks.",hint="Free. Turn your phone sideways.",
  eat_h="Eat everything. Become a giant.",eat_p="At first you dodge the bins. A few minutes later you swallow whole buildings and face a boss that is even bigger than you.",
  shots=(("02_scrapyard","Clear six worlds"),("03_magma_boss","Beat six bosses"),("04_frost","Dodge new dangers"),("07_tower_defense","Hold off 15 waves"),("06_skins","Unlock skins by playing")),
  eat_modes=(("World Eater","Eat, grow, beat the boss. Every stage has up to three stars."),("Tower Defense","Six maps, four towers to upgrade. 15 waves or endless."),("Dungeon","Five floors with relics that change your run."),("3D arena","Your mech from behind, in the middle of the city, against the bosses in 3D.")),
  city_h="Last one in the city wins",city_p="Run through the streets, fly over the roofs, build your own cover or drive right through. The computer controls your opponents and teammates.",
  wide=(("01_team","Team: five against five"),("02_duel","Duel: fists and energy beam"),("03_last_one","Last one standing: the zone shrinks")),
  city_modes=(("Last one standing","You against 14 computer fighters while the zone gets smaller."),("Team 5 vs 5","The first team with 20 knockouts wins."),("Duel","Fists, kicks, shield and the big beam."),("Free build","No enemies, endless material.")),
  fair_h="Just start playing",fair_p="Both games are free. There are no ads, no purchases and no sign-up.",
  fair=(("No installation","Open the page, wait a moment, play. On phone, tablet and computer."),("On your home screen","iPhone: in Safari tap Share, then “Add to Home Screen”. Android: in the Chrome menu tap “Add to Home screen”."),("Your progress","It stays in your browser only. If you delete your browser data, it is gone.")),
  follow="New videos are here",imprint="Legal notice",privacy="Privacy",mail="Write to us",made="Made with Godot. Fonts: Lilita One and Nunito (SIL Open Font License)."),
}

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
    return '<!doctype html>\n<html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><meta name="theme-color" content="#101b2d"><link rel="icon" href="img/favicon.png"><link rel="stylesheet" href="site.css">%s</head>\n<body>\n' % (lang,esc(title),extra)

def start(lang,contact,address):
    t=TEXT[lang]; file,other=("index.html","en.html") if lang=="de" else ("en.html","index.html")
    extra='<meta name="description" content="%s"><meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s">' % (esc(t["about"]),esc(t["title"]),esc(t["about"]))
    if address: extra+='<meta property="og:url" content="%s"><meta property="og:image" content="%simg/share.jpg"><meta name="twitter:card" content="summary_large_image">' % (esc(address+(file if lang=="en" else "")),esc(address))
    modes=lambda rows: '<div class="modes">%s</div>' % "".join("<div><h3>%s</h3><p>%s</p></div>" % row for row in rows)
    play=lambda where,name: '<a class="play" href="%s">%s<span class="sr">: %s</span></a>' % (where,t["play"],name)
    eat,city=play("../","Destroy Everything"),play("../block-city/","Block City")
    social="".join('<a href="%s">%s</a>' % (esc(link),name) for name,link in links())
    return head(lang,t["title"],extra)+f'''<a class="skip" href="#inhalt">{t["skip"]}</a>
<a class="lang" href="{other}" hreflang="{"en" if lang=="de" else "de"}">{t["other"]}</a>
<main id="inhalt"><h1 class="sr">{t["h1"]}</h1>
<div class="posters">
<div class="poster eat"><div class="who"><img src="img/mech.webp" alt="" width="512" height="512"></div><img class="logo" src="img/logo_de.webp" alt="Destroy Everything" width="900" height="{size("logo_de")}"><p>{t["eat"]}</p>{eat}<small>{t["free"]}</small></div>
<div class="poster city"><div class="who"><img src="img/hero.webp" alt="" width="760" height="{size("hero")}"></div><img class="logo" src="img/logo_bc.webp" alt="Block City" width="900" height="{size("logo_bc")}"><p>{t["city"]}</p>{city}<small>{t["hint"]}</small></div>
</div>
<section class="world"><div class="wrap"><h2>{t["eat_h"]}</h2><p class="lead">{t["eat_p"]}</p>
<div class="shots" tabindex="0" role="group" aria-label="Destroy Everything">{"".join(f'<figure><img src="img/{lang}_{n}.webp" alt="" width="540" height="960" loading="lazy"><figcaption>{c}</figcaption></figure>' for n,c in t["shots"])}</div>
{modes(t["eat_modes"])}<div class="again">{eat}</div></div></section>
<section class="town"><div class="wrap"><h2>{t["city_h"]}</h2><p class="lead">{t["city_p"]}</p>
<div class="wide">{"".join(f'<figure><img src="img/{lang}_bc_{n}.webp" alt="" width="1100" height="619" loading="lazy"><figcaption>{c}</figcaption></figure>' for n,c in t["wide"])}</div>
{modes(t["city_modes"])}<div class="again">{city}</div></div></section>
<section class="fair"><div class="wrap"><h2>{t["fair_h"]}</h2><p class="lead">{t["fair_p"]}</p>{modes(t["fair"])}{f'<h3 style="margin-top:40px">{t["follow"]}</h3><div class="social">{social}</div>' if social else ""}</div></section>
</main>
{footer(t,contact)}
</body></html>
'''

def size(name):
    """Height for the width in the page, read from the webp file itself (VP8X or VP8L header)."""
    raw=open(os.path.join(SITE,"img",name+".webp"),"rb").read(32)
    if raw[12:16]==b"VP8X": w,h=int.from_bytes(raw[24:27],"little")+1,int.from_bytes(raw[27:30],"little")+1
    else: sys.exit("%s.webp: unexpected format" % name)
    return round(h*{"hero":760}.get(name,900)/w)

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
        for link in re.findall(r'(?:src|href)="([^"#:]+)"',page):
            if not link.startswith("../") and link!="./" and not os.path.isfile(os.path.join(folder,link)): sys.exit("%s: %s is missing" % (name,link))
    print("Website written: %s" % ", ".join(pages))

if __name__=="__main__": main()
