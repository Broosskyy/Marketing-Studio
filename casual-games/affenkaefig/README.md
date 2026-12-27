# Affenkäfig – das Spiel

3D-Browserspiel (Three.js, Vite) für Handy und PC. Ein Festivalgelände verbindet vier Bereiche:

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

Spielstand und Rekorde liegen nur im Browser des Spielers (`localStorage`). Eine gemeinsame Bestenliste oder ein
Gewinnspiel braucht einen Server mit Prüfung der Punkte, Teilnahmebedingungen und Datenschutzhinweise.

Themenwelten und Looks sind eigene Entwürfe im Stil bekannter Genres. Keine Namen, Logos oder Figuren fremder Spiele einbauen.
