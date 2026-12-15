# Asset-Pipeline: vom ChatGPT-Blatt ins Spiel

## Ablauf für das Grafikteam
1. Prompt eines Blattes aus `docs/assets/WELLE_01.md` in ChatGPT einfügen. Ergebnis: ein Bild 1536 × 1024.
2. Bild unverändert als `art/incoming/wave01_sheetNN.png` speichern (NN = Blattnummer 01–10). Oder einfach mir im Chat geben, dann lege ich es ab.
3. `python3 tools/asset_pipeline.py wave 1` ausführen.
4. Ergebnis prüfen: Konsole (✓ ok, ! Hinweis, ✗ Fehler) und Kontaktbogen `art/incoming/report_wave01.png`.
5. Godot einmal öffnen (Import) bzw. `godot --headless --editor --import --quit`, danach die Tests.

## Was die Pipeline automatisch macht
| Schritt | Umsetzung |
|---|---|
| Freistellen | Vorhandenes Alpha wird genutzt. Sonst wird die einheitliche Eckfarbe (z. B. Magenta) mit weicher Kante ausgestanzt. Uneinheitlicher Hintergrund führt zum Abbruch mit Meldung. |
| Zuschneiden | Raster aus der Spezifikation (3×2 oder 4×2) |
| Prüfungen pro Zelle | leer bzw. fast leer → **Fehler, wird nicht übernommen**; berührt den Zellrand → Warnung (angeschnitten oder überlappt); füllt über 85 % → Warnung (Hintergrund nicht entfernt); hochskaliert → Hinweis |
| Benennung, Ordner | exakt nach Spezifikation, z. B. `art/wave01/player/player_mk1.webp` |
| Skalierung | Objekt getrimmt, mittig in ein Quadrat der Zielgröße (256/384/512) mit 6 % Rand |
| Format | WebP mit Alpha, Qualität 92 |
| Sprite-Zuordnung | `art/asset_manifest.gd`: Spiel-Schlüssel (z. B. `colossus`) → neue Datei, inklusive Anker |
| Anker, Kollision | Anker steht im Manifest (`manifest_anchor()`); die Kollision bleibt Code-Logik (Kreisradien in `core/world_eater.gd`) und ist in der Spezifikation dokumentiert |
| Animation | Welle 1 liefert Einzelposen; Bewegung entsteht im Code (Wippen, Squash, Tween). Frame-Animationen folgen später als eigenes Blatt (Schlüssel `name_00..`) |
| Atlas | nicht nötig: Godot packt Texturen beim Export, Einzeldateien sind leichter auszutauschen. Die alten Atlanten bleiben als Fallback. |
| Fallback | `ui/world_eater_skin.gd art()` fragt zuerst das Manifest. Fehlt der Eintrag oder die Datei, wird die bisherige Grafik genutzt. Alte Dateien werden nicht überschrieben. |
| Bericht | `art/incoming/report_waveNN.json` + `.png` (lokal, nicht im Git) |

## Schneiden nach Objekten
Die Blätter werden nicht an festen Linien geschnitten. Jedes Objekt wird anhand der deckenden Pixel (Alpha > 160) erkannt und über seinen Schwerpunkt seiner Rasterzelle zugeordnet. Weiche Ränder (Glow, Rauch) wachsen dem nächsten Objekt zu. Objekte dürfen also über die gedachten Linien ragen. Sie dürfen sich nur nicht deckend berühren.

Lieferung weicht vom Plan ab: Variante angeben, z. B. `python3 tools/asset_pipeline.py wave 1 --spec geliefert` (liest `docs/assets/welle_01_geliefert.json`).

## Tests
- `python3 -m unittest tools/test_asset_pipeline.py` (10 Tests): Spezifikation vollständig (10 Blätter, alle Pflichtfelder, eindeutige Namen); Lieferungs-Zuordnung eindeutig; transparentes Blatt; Magenta-Blatt; leere Zelle wird abgelehnt; Randberührung warnt; Objekte über Rasterlinien bleiben ganz; vorhandene Manifest-Einträge bleiben erhalten; uneinheitlicher Hintergrund wird abgelehnt.
- Godot `tests/gameplay_checks.gd`: Jeder Manifest-Eintrag lädt und ist quadratisch; unbekannte Schlüssel fallen auf die bisherige Grafik zurück; Sprite-Tests akzeptieren das Manifest und prüfen weiter, dass das Original vorhanden ist.
- `python3 tools/asset_pipeline.py check`: Manifest gegen die Dateien prüfen.

## Spezifikation ändern
Die einzige Quelle ist `tools/wave_specs.py`. `python3 tools/wave_specs.py` erzeugt `docs/assets/welle_01.json` (für die Pipeline) und `docs/assets/WELLE_01.md` (für das Grafikteam) neu.

## Bekannte Grenzen
- Über das Manifest laufen nur Grafiken, die das Spiel per `AtlasSkin.art(name)` lädt. Das sind Spieler, Gegner, Bosse aus WebP, Props, FX und Beute. Die SVG-Figuren (Frostwächter, Magmatitan, Schildwache, Mörser, Kits) sind noch fest per `preload` eingebunden. Ihr Umbau auf `art()` gehört zur Integration von Welle 1 in V1.20.
- Neue Grafiken sind quadratisch. Wo der Code bisher andere Seitenverhältnisse annimmt (Laufframes 416×512), muss beim Einbau ein Blick auf Screenshots erfolgen.
