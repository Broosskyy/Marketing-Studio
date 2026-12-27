# Affenkäfig Mendig in Godot 4.8

Offene Welt mit dem echten Mendig: 13.535 Gebäude, Gelände, 145.804 Bäume und Luftbilder aus amtlichen Daten. Laufen, fahren, fliegen, Festival auf dem Flugplatz, Tageslauf, Verkehr, Security, Karte mit Navigation. Handy (Touch) und PC (Tastatur, Maus).

Story, Battle Royale, Online, Runner und Arena laufen noch in der three.js-Version im Ordner darüber.

- Bauen fürs Web: `GODOT=/pfad/zu/godot ../tools/godot.sh import` (Ergebnis in `../dist-godot/`, Web-Vorlagen 4.8 nötig)
- Spieltest: `godot --headless --path . --fixed-fps 60 -- probe=test`
- Bild aus dem Browser: `node ../tests/godot-shot.cjs bild.png 40 "probe=fuss&q=0"`

Dateien: `main.gd` Spielablauf, `geo.gd` Höhen, Kollision und Straßennetz, `stadt.gd` Kacheln, `festival.gd`, `himmel.gd`, `auto.gd`, `affe.gd`, `oberflaeche.gd`, `shaders/`.

Daten neu erzeugen, aus `..`: `dump-models.cjs`, `dump-town.cjs`, `pack-town.py`, `pack-geo.py`, `dump-audio.cjs` in `tools/`, danach `godot/tools/bake.gd`.

Der Export besteht aus zwei Paketen: `index.pck` (Start) und `luft.pck` (Luftbilder und ferne Kacheln, lädt nach). `motor.pck` ist die gepackte Engine.

Quellen: © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de (Daten bearbeitet). © OpenStreetMap-Mitwirkende, ODbL 1.0. Schrift Bowlby One, OFL.
