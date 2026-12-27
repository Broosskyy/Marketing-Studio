# Affenkäfig – das Spiel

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
| Waffen, Kraftflug, Bauen, Autos, Flugzeuge | `kampf.gd`, `bauen.gd`, `auto.gd` |
| Bahnhof mit Zug, Hangars, Stadt | `bahn.gd`, `hallen.gd`, `stadt.gd` |

**Steuerung PC:** WASD laufen und fahren, Maus umsehen, E benutzen, Leertaste springen und driften, 1 bis 0 Waffen, R laden, Q bauen, M Karte.
**Handy:** links ziehen zum Laufen, rechts ziehen zum Umsehen, Knöpfe rechts unten.
**Gamepad:** erst einen Knopf drücken, dann linker Stick laufen, rechter Stick umsehen, A springen, X benutzen, B Aktion, Y Waffe, Start Menü. Nicht mit echtem Gerät geprüft.

```
GODOT=/pfad/zu/godot tools/godot.sh      # baut die Browserfassung
cd godot
godot --headless --path . --fixed-fps 60 -- probe=test     # ebenso test2 bis test6 (6 = Kamera und Eingabe)
godot --headless --path . --fixed-fps 60 -- probe=messung q=1 fahrt=1   # Ruckler beim Nachladen
node ../tests/godot-touch.cjs bilder/    # Touch-Bedienung im echten Browser
```

### App

```
python3 tools/klein.py                   # einmalig: kleine Luftbilder fürs Handy (data/b aus data/a)
GODOT=/pfad/zu/godot tools/app.sh android   # oder windows, linux; Ergebnis in dist-app/
```

Android braucht Java, das Android-SDK (Build-Tools 36.1.0) und einen Signaturschlüssel in `GODOT_ANDROID_KEYSTORE_RELEASE_PATH`, `_USER` und `_PASSWORD`.
Der Schlüssel gehört nicht ins Repo. Updates lassen sich nur mit demselben Schlüssel installieren.

Fehlende Kollisionskörper für Anbauten baut `godot/tools/anbauten.gd`, `godot/tools/dachluecken.gd` misst nach, wie viel Dachfläche noch keinen hat.

Figuren entstehen mit `tools/form/*.py` (Blender als Python-Modul), Schilder mit `tools/marken.py`, Geräusche mit `tools/geraeusche.py`.

**Frei erfunden oder geschätzt:** Lage der Kartbahn draußen und des Driftplatzes, Aufbau der Bühnen, das Innere der Hallen und Märkte.
Die Märkte stehen auf echten Grundrissen, tragen aber eigene Namen. Die Schriftzüge von Affenkäfig, RheinAudio, EVT Media und TEA Mendig
sind eigene Entwürfe und keine offiziellen Logos.

**Quellen:** Geodaten © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de (Daten bearbeitet) · Karte © OpenStreetMap-Mitwirkende, ODbL ·
Oberflächen und Himmel zum Teil Poly Haven, CC0 · Godot Engine, MIT. Die Nennung im Menü muss bleiben.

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

## Online-Server

```
npm install && PORT=8090 ORIGINS=https://deine-seite.de node server/server.mjs
```

Verteilt nur Positionen, speichert nichts, vergibt Zufallsnamen, kein Chat. Im Spiel wird die Adresse über
`<meta name="game-server" content="wss://...">` oder `?server=wss://...` gesetzt; ohne Adresse zeigt „Online“ einen Hinweis.
Noch nicht gehostet. Royale und Story laufen nur offline. Positionen kommen vom Client und sind nicht gegen Schummeln geschützt.

## Daten

Spielstand und Rekorde liegen nur im Browser des Spielers (`localStorage`). Eine gemeinsame Bestenliste oder ein
Gewinnspiel braucht einen Server mit Prüfung der Punkte, Teilnahmebedingungen und Datenschutzhinweise.

Themenwelten und Looks sind eigene Entwürfe im Stil bekannter Genres. Keine Namen, Logos oder Figuren fremder Spiele einbauen.
