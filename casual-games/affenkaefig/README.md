# Affenkäfig – das Spiel

> Aktueller Arbeitsstand und offene Punkte: [UEBERGABE.md](UEBERGABE.md)

Es gibt zwei Fassungen: das **Hauptspiel in Godot 4.8** (Ordner `godot/`) und die ältere three.js-Fassung (Ordner `src/`, weiter unten).

## Hauptspiel (Godot 4.8, Browser und App)

Offene Welt Mendig aus amtlichen Geodaten (Höhen, Häuser, Luftbild) mit Bahnhof, Flugplatz, Festival, Camping, Maria Laach und Laacher See.

| Bereich | Datei |
| --- | --- |
| Festival: sieben Bühnen, Publikum, Feuerwerk | `festival.gd`, `orte.gd` |
| Jahrgänge 2024 bis 2027, Werbung, Bauzaun, Luftschiff, Drohnenshow | `marken.gd` |
| Kart in der Halle und draußen, Driftplatz | `rennen.gd` |
| Begehbare Märkte: nehmen, zahlen, klauen, Pfand | `laden.gd` |
| Story und Lavakeller mit Endgegner | `aufgabe.gd`, `keller.gd` |
| Aufträge: Royale, Bombe, Käfigkampf, Rennen, Einkauf | `einsatz.gd`, `kaefig.gd` |
| Goldmodus mit Bassstrahl | `macht.gd` |
| Beute mit Seltenheit, Talente, Werkstatt | `beute.gd` |
| Weltbosse, Klangschreine, Goldplatten, Erzadern, Sprungpilze, Himmelsduell | `welt.gd`, `golem.gd` |
| Vulkanausbruch und Titan Magmor (62 m), Riesenaffe hinter der Hauptbühne | `vulkan.gd`, `koloss.gd`, `festival.gd` |
| Affen-Mech, Monstertruck, Motorrad, Jetpack | `auto.gd`, `koloss.gd`, `rucksack.gd` |
| Scanner und Hacken | `cyber.gd` |
| Affentaxi, Zielbahn, Suchhubschrauber | `dienst.gd` |
| Regen, nasse Straßen, Hologramme | `wetter.gd` |
| Waffen, Kraftflug, Bauen, Autos, Flugzeuge | `kampf.gd`, `bauen.gd`, `auto.gd` |
| Bahnhof mit Zug, Hangars, Stadt | `bahn.gd`, `hallen.gd`, `stadt.gd` |
| Läden, Straßenmöbel, echte Hecken, Mauern, Gauben und Schornsteine | `gassen.gd` |
| Shuttlebusse, Bahnhofsvorplatz mit Taxis | `bus.gd`, `vorplatz.gd` |
| Museumslay, Brunnen, Statuen, Spielplätze am echten Ort | `wahrzeichen.gd` |
| Online: gemeinsam durch Mendig, Rufe, Duell, Royale | `netz.gd`, `runde.gd`, `../server/` |

**Steuerung PC:** WASD laufen und fahren, Maus umsehen, E benutzen, Leertaste springen und driften, 1 bis 0 Waffen, R laden, Q bauen, G Goldmodus, V Scan und Hack, I Tasche, B Sprungpilz, M Karte, Umschalt rennen, rechte Maustaste zielen, X von allein laufen. Alle Tasten lassen sich im Menü unter Steuerung neu belegen.

**Steuerung Handy:** Links laufen, rechts umsehen, auch vom Knopf aus. Stick ganz durchdrücken = rennen, weit nach oben ziehen = von allein weiterlaufen, zwei Finger = Kamera näher oder weiter. Tipp auf die Waffe in der Hand lädt nach. Größe, Deckkraft, Linkshänder, Vibration, Zielhilfe und Tempo stehen im Menü unter Steuerung.

**Dateien:** `oberflaeche.gd` Eingabe und Anzeige, `menue.gd` Menü, `einstellung.gd` Einstellungen und Tasten, `zeichen.gd` eigene Symbole. Prüfung: `probe=test12`.

**Hangar 5:** `hangar.gd` baut Bühne, Theke, Lounge und Einlass, `pult.gd` ist das DJ-Set, der Track kommt aus `tools/film_musik.py hangar`.
**Mech:** Leertaste halten für die Düsen, Klick oder F halten für Raketen. **Jetpack:** springen, dann Leertaste in der Luft halten.
**Handy:** links ziehen zum Laufen, rechts ziehen zum Umsehen, Knöpfe rechts unten.
**Gamepad:** erst einen Knopf drücken, dann linker Stick laufen, rechter Stick umsehen, A springen, X benutzen, B Aktion, Y Waffe, Steuerkreuz hoch Goldmodus, runter Scan, Start Menü. Nicht mit echtem Gerät geprüft.

```
GODOT=/pfad/zu/godot tools/godot.sh      # baut die Browserfassung
cd godot
godot --headless --path . --fixed-fps 60 -- probe=test     # ebenso test2 bis test7 sowie test10, test11 und test13 (6 = Kamera und Eingabe, 7 = Stadt, 10 = Goldmodus, Beute, Bosse, Scanner, Taxi, 11 = Mech, Jetpack, Ausbruch, Magmor, 13 = Hangar 5 mit DJ-Set)
godot --headless --path . --fixed-fps 60 -- probe=messung q=1 fahrt=1   # Ruckler beim Nachladen
node ../tests/godot-touch.cjs bilder/    # Touch-Bedienung im echten Browser
```

### Stadtdaten

```
python3 tools/pack-osm.py <Ordner mit .osm>     # echte Läden, Haltestellen, Bänke, Denkmäler -> godot/data/echt.json
python3 tools/pack-laser.py <Ordner mit las/>   # Laserscan (.laz, je km² etwa 100 MB) -> daten/laser.json; braucht laspy, lazrs, scikit-image
cd godot && godot --headless --path . -s tools/gassen.gd    # setzt daraus die Stadt zusammen -> data/gassen.json, data/laser.bin
godot --headless --path . -s tools/schlote.gd   # nimmt erfundene Schornsteine heraus, wo der Laserscan echte kennt
```

Laserscan: `https://geobasis-rlp.de/data/las/current/las/lpolpg_32_<Ost>_<Nord>_1_rp.laz`, zwölf Kacheln von 376 bis 380 Ost und 5579 bis 5582 Nord.
Lage, Höhe und Breite von Hecken, Mauern und Dachaufbauten sind gemessen, ihr Aussehen ist geraten. Läden stehen, wo OpenStreetMap welche kennt, tragen aber erfundene Namen.

### Online

```
cd server && npm install && PORT=8090 npm start                    # Server
godot --path godot -- server=ws://127.0.0.1:8090                   # Spiel dazu, im Browser: ?server=wss://...
node tests/online.mjs; node tests/online-royale.mjs                # Server prüfen
godot --headless --path godot -- probe=test8 q=1 server=ws://127.0.0.1:8090   # Spiel gegen den Server prüfen
# test9 (Royale) braucht einen Server im Zeitraffer: ROYALE_WAIT=2 ROYALE_SPEED=6
node tests/online-last.mjs 10000 30                                # Lasttest: 10.000 Spieler, 30 Sekunden; mit "eng" dahinter alle auf einem Haufen
```

Für den Betrieb: auf einem Rechner mit Docker `DOMAIN=spiel.example.de ORIGINS=https://www.example.de docker compose up -d` im Ordner `server/`.
Die Adresse kommt dann in `godot/shell.html` (`<meta name="game-server" content="wss://...">`) und für die App in `godot/project.godot` (`affenkaefig/server`).
**Noch nicht gehostet**, bis dahin zeigt das Menü keinen Online-Teil.

- Eine Welt für alle (`MAX_WELT`, sonst 12.000 Spieler) und eigene Räume mit Code (`?raum=CODE`, je bis `MAX_PLAYERS` = 100). Gleiche Tageszeit für alle.
- Jeder bekommt nur seine Umgebung geschickt: die 16 Nächsten zehnmal je Sekunde, bis 64 weitere seltener, dazu alle paar Sekunden eine grobe Karte, wo wie viele sind. Die Leitungen laufen in mehreren Arbeitern (`server/leitung.mjs`), die Lage liegt in gemeinsamem Speicher (`server/lage.mjs`).
- Gemessen auf 4 Kernen, auf denen auch die 10.000 nachgestellten Spieler liefen: 2,7 Kerne, 0,8 GB, rund 50 MB je Sekunde hinaus, 8 Lagen je Sekunde, 99 % unter 230 ms, niemand verloren. Übers Internet ist das nicht geprüft.
- 100.000 Einwohner (`godot/einwohner.gd`) mit 36 Tätigkeiten folgen aus Nummer und Serverzeit. Alle sehen dieselben, ohne dass etwas über die Leitung geht.
- Kein freier Chat, nur feste Rufe (Taste T). Zufallsnamen. Der Server speichert nichts und schreibt keine Adressen mit.
- Battle Royale gegen echte Leute (`godot/runde.gd`): ab zwei Angemeldeten startet nach 20 Sekunden eine Runde bis 100 Leute am Flugplatz, Marktplatz oder Bahnhof. Kreis, Leben, Schild und Kisten führt der Server, nach höchstens etwa fünf Minuten ist Schluss. Ohne Computer-Affen.
- Bauteile sehen alle in der Nähe, der Server lässt sie zerbrechen und räumt sie nach 15 Minuten weg.
- Duell nur, wenn beide es einschalten. Leben, Reichweite und Schaden begrenzt der Server. Orte meldet das Spiel selbst, Fliegen durch Wände könnte jemand also schummeln.
- Verkehr und Aufträge sieht noch jeder nur bei sich. Schild aus Getränken zählt online nicht, nur das aus Kisten.

### App

```
python3 tools/klein.py                   # einmalig: kleine Luftbilder fürs Handy (data/b aus data/a)
GODOT=/pfad/zu/godot tools/app.sh android   # oder windows, linux; Ergebnis in dist-app/
```

Android braucht Java, das Android-SDK (Build-Tools 36.1.0) und einen Signaturschlüssel in `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER` und `_PASSWORD`.
Der Schlüssel gehört nicht ins Repo. Updates lassen sich nur mit demselben Schlüssel installieren.

Browser und Handy laufen mit dem Compatibility-Renderer, die PC-App mit Forward+ (Vulkan: Nebel im Licht, Spiegelungen auf nassem Boden). Ohne Vulkan fällt sie auf OpenGL zurück;
von Hand geht das mit `Affenkaefig.exe --rendering-method gl_compatibility`.

Fehlende Kollisionskörper für Anbauten baut `godot/tools/anbauten.gd`, `godot/tools/dachluecken.gd` misst nach, wie viel Dachfläche noch keinen hat.

Autos entstehen mit `tools/modell/auto.py` (eigene Formen, keine echten Marken) und `godot/tools/autobacken.gd`. Der Gorilla entsteht mit `tools/leute/tier.py` (Kopf, Fell, Haut; Kostümliste aus `tools/form/affe.py`), sein Kopfputz mit `tools/leute/putz.py`, die Menschen mit `tools/leute/person.py <name> godot/data/form/<name>.bin`: Körper aus dem MakeHuman-Grundnetz (CC0), Kleidung als Stoff simuliert, Haare, Schuhe und Bemalung eigen. Jede Figur hat vier Stufen, die feinste liegt in `<name>_nah.bin` und fehlt im Browser. Ansehen mit `godot/tools/schau_leute.gd`, Schilder mit `tools/marken.py`, Geräusche mit `tools/geraeusche.py`.

Oberflächen packt `python3 tools/pack-stoffe.py <Zwischenordner>` in drei Größen: 512 in `data/`, 1024 in `data/g/`, 2048 in `data/h/`. Die großen liegen nicht im Repo (30 MB) und stecken nur in der PC-App:
vor `tools/app.sh windows` einmal packen, sonst nimmt die App die 1024er. Die Höhenbilder geben auf der höchsten Stufe echte Tiefe (`stoff.gdshaderinc`, `tiefer`). Gras sind einzelne Halme (`halm.gdshader`, `stadt.gd`).

**Frei erfunden oder geschätzt:** Lage der Kartbahn draußen und des Driftplatzes, Aufbau der Bühnen, das Innere der Hallen und Märkte.
Die Märkte stehen auf echten Grundrissen, tragen aber eigene Namen. Die Schriftzüge von Affenkäfig, RheinAudio, EVT Media und TEA Mendig
sind eigene Entwürfe und keine offiziellen Logos.

**Quellen:** Geodaten © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de (Daten bearbeitet) · Karte © OpenStreetMap-Mitwirkende, ODbL ·
Oberflächen, Himmel, Rinde, Zweige und Gräser zum Teil Poly Haven, CC0 · Körper der Menschen aus MakeHuman (hm08), CC0 · Godot Engine, MIT. Die Nennung im Menü muss bleiben.

## Ältere Fassung (three.js)

3D-Browserspiel (Three.js, Vite) für Handy und PC. Hauptspiel ist die offene Welt Mendig, dazu das Festivalgelände mit Minispielen:

- **Mendig** (`src/world.js`, `src/map.js`, `src/cars.js`): ganze Stadt samt Flugplatz und Maria Laach im Maßstab 1:1 aus OpenStreetMap, zu Fuß, mit Auto, Trecker oder Doppeldecker, Verkehr, Fußgänger, Security, Navi, Tag und Nacht
- **Story** (`src/story.js`): acht Missionen, jede eine Liste von Schritten (`talk`, `goto`, `collect`, `chase`, `rings`, `defuse` ...)
- **Mendig Royale** (`src/royale.js`): 20 Affen, ein Sturm, Gegner sind Computer-Affen
- **Online** (`src/net.js`, `server/server.mjs`): gemeinsam frei durch Mendig, siehe unten
- **Gelände** (`src/hub.js`): frei laufen, 10 Geheim-Bananen, Garderobe, Ticketbude mit Link zur Festivalseite
- **Rave Runner** (`src/runner.js`): Strecke in Schlägen gemessen, Drop und neue Welt alle 48 Schläge
- **Affen-Arena** (`src/arena.js`): 60 Sekunden zerlegen, Treffer auf den Beat zählen doppelt
- **Festival-Büro** (`src/fest.js`): Festival bauen, DJs buchen, Gäste versorgen

Grafik: `src/gfx.js` (Bloom, Farblook, Bodenspiegelung, drei Qualitätsstufen, automatische Anpassung), `src/worlds.js` (sechs Runner-Welten).
Die Affen modelliert `tools/bake.mjs` als Distanzfelder und schreibt `src/models.js`.

Musik (`src/audio.js`) und 3D-Modelle (`src/kit.js`) entstehen im Code, ohne fremde Samples oder Modelle.
Schriften: Bowlby One und Barlow (SIL OFL), eingebettet, keine Anfragen an fremde Server.

```
npm install
npm run dev      # Entwicklung
npm run build    # dist/index.html, eine einzige Datei
npm test         # spielt den Build automatisch durch (braucht Playwright)
```

## Karte

`src/mapdata.js` ist aus OpenStreetMap abgeleitet und steht unter der ODbL 1.0. Der Hinweis „Kartendaten © OpenStreetMap-Mitwirkende“
(Pause-Menü und Karte) muss im Spiel bleiben. Neu erzeugen: Overpass-Antwort (`out body geom`) mit `highway`, `building`, `aeroway`, `natural`,
`landuse`, `waterway` samt Relationen im Bereich 50.350,7.235,50.425,7.345 speichern, dann `python3 tools/bake-map.py osm.json`.
Gebäudehöhen fehlen in den Daten meist und sind geschätzt, das Gelände ist flach.

## Online-Server (ältere Fassung)

```
npm install && PORT=8090 ORIGINS=https://deine-seite.de node server/server.mjs
```

Derselbe Server bedient beide Fassungen in getrennten Räumen. Verteilt für diese Fassung nur Positionen, speichert nichts, vergibt Zufallsnamen, kein Chat. Im Spiel wird die Adresse über
`<meta name="game-server" content="wss://...">` oder `?server=wss://...` gesetzt; ohne Adresse zeigt „Online“ einen Hinweis.
Noch nicht gehostet. Royale und Story laufen nur offline. Positionen kommen vom Client und sind nicht gegen Schummeln geschützt.

## Daten

Spielstand und Rekorde liegen nur im Browser des Spielers (`localStorage`). Eine gemeinsame Bestenliste oder ein
Gewinnspiel braucht einen Server mit Prüfung der Punkte, Teilnahmebedingungen und Datenschutzhinweise.

Themenwelten und Looks sind eigene Entwürfe im Stil bekannter Genres. Keine Namen, Logos oder Figuren fremder Spiele einbauen.

## Teaser und Trailer

Alles kommt aus dem Spiel selbst, die Musik wird berechnet. `tests/film.gd` enthält die Einstellungen (Ort, Uhrzeit, Handlung, Kamera), `tools/film.sh` dreht, vertont und schneidet:

```sh
GODOT=/pfad/zu/godot tools/film.sh trailer   # 1920x1080, etwa 70 Sekunden, dist-film/trailer.mp4
GODOT=/pfad/zu/godot tools/film.sh teaser    # 1080x1920, etwa 22 Sekunden, dist-film/teaser.mp4
```

Braucht ffmpeg und Python mit numpy, scipy, Pillow, fonttools und brotli. Ohne Grafikkarte dauert das Drehen des Trailers gut eine halbe Stunde. Texte und Reihenfolge stehen oben in `tools/film_schnitt.py`.
