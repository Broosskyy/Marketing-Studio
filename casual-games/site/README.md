# Websites der beiden Spiele

Destroy Everything und Block City sind zwei getrennte Spiele mit zwei getrennten Websites. Keine Seite erwähnt das andere Spiel. Auch Aussehen, Aufbau und Programm sind getrennt, nur das schlichte `legal.css` für Impressum und Datenschutz ist gemeinsam.

| Spiel | Spiel liegt unter | Website liegt unter |
|---|---|---|
| Destroy Everything | `/` | `/start/` |
| Block City | `/block-city/` | `/block-city/start/` |

- **Ansehen:** `python3 tools/site/build.py --preview destroy-everything ORDNER` oder `… block-city ORDNER` (Beispieldaten, nicht zum Veröffentlichen)
- **Bauen:** `casual-games-web.yml` baut und prüft beide. **Block City kommt nur mit in die Veröffentlichung, wenn der Lauf mit `block_city` gestartet wird.** Fehlen die Angaben fürs Impressum, wird keine Website veröffentlicht.
- **Angaben fürs Impressum:** nur als Repo-Variablen (GitHub: Settings > Secrets and variables > Actions > Variables), nie als Datei hier. Sie gelten für beide Spiele:
  - `DE_CONTROLLER`: Name, Straße Hausnummer, PLZ Ort (mit Kommas getrennt)
  - `DE_CONTACT`: E-Mail-Adresse
  - `DE_PHONE`: Telefon (freiwillig)
  - `DE_VAT`: USt-IdNr. oder W-IdNr., falls vorhanden, z. B. `USt-IdNr.: DE…`
- Das Repository ist öffentlich: Die Variablen erscheinen auch in den Bau-Protokollen. Also erst eintragen, wenn die Angaben öffentlich sein dürfen.
- **Social-Media-Links:** `links.json` im Ordner des Spiels. Leere Einträge werden nicht gezeigt.
- Texte stehen in `tools/site/build.py`. Impressum und Datenschutz sind Entwürfe, keine Rechtsberatung.
- **Destroy Everything:** Die Seite ist ein Level von oben. Der Roboter läuft beim Scrollen mit, frisst, was kleiner ist als er, und wächst. Böden, Gegenstände und Laufbilder kommen aus dem Spiel: `python3 tools/site/pictures.py` baut sie neu.
- **Block City:** Die Seite zeigt die echte Stadt des Spiels in 3D zum Drehen, Sprengen und Bauen, daneben ein Wegweiser zu den Modi. `world.js` enthält Stadt, Figur und Autos und kommt aus `block-city/tools/brand/site_world.gd`. Eigene kleine 3D-Anzeige (WebGL 2) ohne fremde Bibliothek.
- Ohne JavaScript, ohne WebGL oder bei reduzierter Bewegung bleiben Texte, Bilder und Links nutzbar.
- **Szenen:** `clips/` enthält stumme Szenen von 3 bis 6 Sekunden (1280 x 720, je etwa 1 MB) aus den echten Spielen, jede mit Standbild. Es lädt immer nur die gewählte. Trailer und Aufnahmen gehören weiterhin nicht ins Repository.
