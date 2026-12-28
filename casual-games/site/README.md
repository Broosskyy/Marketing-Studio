# Website der beiden Spiele

Startseite (deutsch, englisch), Impressum und Datenschutz. Liegt nach dem Veröffentlichen unter `/start/`; die Spiele behalten ihre Adressen.

- **Ansehen:** `python3 tools/site/build.py --preview ORDNER` (Beispieldaten, nicht zum Veröffentlichen)
- **Bauen:** `casual-games-web.yml` baut sie mit. Fehlen die Angaben, kommt keine Website in die Veröffentlichung.
- **Angaben fürs Impressum:** nur als Repo-Variablen (GitHub: Settings > Secrets and variables > Actions > Variables), nie als Datei hier:
  - `DE_CONTROLLER`: Name, Straße Hausnummer, PLZ Ort (mit Kommas getrennt)
  - `DE_CONTACT`: E-Mail-Adresse
  - `DE_PHONE`: Telefon (freiwillig)
  - `DE_VAT`: USt-IdNr. oder W-IdNr., falls vorhanden, z. B. `USt-IdNr.: DE…`
- Das Repository ist öffentlich: Die Variablen erscheinen auch in den Bau-Protokollen. Also erst eintragen, wenn die Angaben öffentlich sein dürfen.
- **Social-Media-Links:** `links.json`. Leere Einträge werden nicht gezeigt.
- Texte stehen in `tools/site/build.py`. Impressum und Datenschutz sind Entwürfe, keine Rechtsberatung.
- **Aufbau:** `start.js` macht die Stadt im ersten Bild kaputtbar, spielt die kurzen Szenen und steuert den Größenregler. Ohne JavaScript bleiben Texte, Bilder und Links nutzbar.
- **Szenen:** `clips/` enthält neun stumme Szenen von 3 bis 6 Sekunden (1280 x 720, je etwa 1 MB) aus den echten Spielen, jede mit Standbild. Es lädt immer nur die gewählte. Trailer und Aufnahmen gehören weiterhin nicht ins Repository.
