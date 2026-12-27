# Affenkäfig – das Spiel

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
