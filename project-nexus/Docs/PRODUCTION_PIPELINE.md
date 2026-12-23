# Produktionspipeline von Nexus Ascension

Stand: 22. Dezember 2026. Dieses Dokument erklärt, wie die Inhalte des Spiels entstehen, was davon Unity braucht und wie man die Pipeline auf einem anderen Rechner einrichtet. Zahlen zur Herkunft stehen im [Audit](DEVELOPMENT_AND_ASSET_ORIGIN_AUDIT.md), die Übertragung auf Godot in [ENGINE_REUSE.md](ENGINE_REUSE.md).

Kurz gesagt: Die Modelle sind **geschriebene Programme**, keine gespeicherten Zeichnungen. Jedes Haus, jede Waffe und jeder Baum ist eine Python-Funktion mit Maßen. Blender läuft dabei nur als Rechenbibliothek ohne Fenster. Niemand hat Modelle von Hand in Blender geformt, und es wurde keine Bild- oder 3D-KI benutzt. Den Code hat Claude geschrieben.

---

## 1. Überblick

```
Python-Quelltext (Maße, Formeln, Zufallswerte)
   │
   ├─ Art/*.py ──► numpy + Blender (bpy) ──► .nxm   Modelle mit Detailstufen, Kollision, Ansatzpunkten
   ├─ Art/textures.py, skin.py, cloth.py ──► numpy ──► PNG / JPG   Oberflächen
   ├─ Art/anim*.py ──► numpy ──► heroes.bytes   Animationen
   ├─ Art/city_layout.py ──► layout.json   Platzierung der ganzen Stadt
   ├─ Art/ui/*.py ──► PNG / JPG   Symbole, Gegenstandsbilder, Karte
   └─ Audio/*.py ──► numpy, scipy ──► ffmpeg ──► OGG   Klänge und Musik
                                 │
        ─────────── bis hier ohne Unity ───────────
                                 │
   Unity: NxmImporter ──► Mesh, Detailstufen, Kollision
          Kit.cs + materials.json + eigene Shader ──► Material
          Fx.cs + Fx.shader ──► Effekte zur Laufzeit
```

| Schicht | Sprache | Werkzeuge |
|---|---|---|
| Modelle, Texturen, Animationen, Stadtplan | Python 3.13 | Blender als Modul (`bpy`), numpy, scipy, shapely, scikit-image, fast-simplification, embreex, Pillow |
| Klang und Musik | Python 3.13 | numpy, scipy, ffmpeg (libvorbis) |
| Spiel, Import, Effekte | C# | Unity 6000.3.31f1, URP 17.3 |
| Oberflächen im Spiel | HLSL | URP-Shaderbibliothek |

## 2. Was unabhängig von Unity ist und was nicht

| Inhalt | Erzeugung ohne Unity | Nutzung ohne Unity |
|---|---|---|
| Modelle: Gebäude, Pflanzen, Waffen, Fahrzeuge, Gegner, Bosse, Figuren | ja | ja, über `Tools/nxm2glb.py` als glTF |
| Skelett, Hautgewichte, Gesichtsformen | ja | ja, in der glTF-Datei enthalten |
| Texturen | ja | ja, PNG und JPG. Die Kanäle der `_M`-Dateien müssen zugeordnet werden (Abschnitt 6) |
| Materialwerte (`materials.json`) | ja | Zahlen ja, Shader nein |
| Animationen (`heroes.bytes`) | ja | Daten ja, Abspieler nein. Einen glTF-Export für Clips gibt es noch nicht |
| Klänge und Musik | ja | ja, OGG |
| Stadtplan (`layout.json`) | ja | Daten ja, Platzierungscode nein |
| Symbole, Karte, Gegenstandsbilder | ja | ja |
| Effekte: Explosionen, Rauch, Schilde, Blitze | **nein**, entstehen im Spiel | Aufbau und Formeln übertragbar, Code nicht |
| Himmel, Wasser, Nebel, Fensterräume | **nein**, Shader | Formeln übertragbar |
| Bewegung von Kreaturen, Fahrzeugen, Schal | **nein**, C#-Code zur Laufzeit | als Vorlage |
| Zerfall in Trümmer | **nein**, Physik der Engine | als Vorlage |
| Oberfläche des Spiels | **nein**, C#-Code auf uGUI | als Vorlage |

## 3. Wie ein Modell ohne Vorlage entsteht

409 der 434 Modelldateien haben keine fremde Grundlage. Die anderen 25 sind Menschen und Anzüge auf dem MakeHuman-Grundnetz (CC0). „Ohne Vorlage“ heißt: Punkte und Flächen kommen aus Formeln und Maßen im Quelltext. Es heißt nicht, dass die Gestaltung ohne Vorbilder aus der Wirklichkeit oder aus Genres auskommt.

### 3.1 Der gemeinsame Weg

1. **Form festlegen.** Eine Funktion beschreibt den Gegenstand mit Maßen in Metern oder Millimetern.
2. **Punkte und Flächen berechnen.** Je nach Gegenstand mit einer der sechs Methoden unten.
3. **Kanten veredeln.** Blender rundet Kanten ab, verschneidet Körper und berechnet gewichtete Normalen. Dadurch glänzen Kanten wie bei echten Teilen.
4. **Teile zusammensetzen.** `nx.Model` baut einen Baum aus Knoten: sichtbare Teile, bewegliche Teile mit Drehpunkt, Ansatzpunkte (Mündung, Sitz, Licht), Kollisionskörper `col_*` und Detailstufen.
5. **Oberflächendaten einbacken.** `Model.export` schreibt in die Farbe jedes Eckpunkts vier Werte:

   | Kanal | Inhalt | Berechnung |
   |---|---|---|
   | Rot | Umgebungsverdeckung | 16 bis 32 Strahlen je Punkt gegen das ganze Modell (embree) |
   | Grün | Abrieb an Außenkanten | Winkel zwischen Nachbarflächen |
   | Blau | Zufallszahl je Teil | Prüfsumme des Namens |
   | Alpha | Maske für Leuchtlinien | vom Generator gesetzt |

6. **Speichern.** Punkte werden gerundet, doppelte zusammengelegt, Flächen nach Material sortiert.
7. **Ansehen und nachbessern.** `nx.preview` rendert Bilder mit Blender Cycles. Diese Kontrolle ist der Teil, der nicht automatisch läuft.

### 3.2 Sechs Methoden der Geometrie

| Methode | Datei | So funktioniert sie | Verwendung |
|---|---|---|---|
| Umrisse, Drehkörper, Rohre | `nx.py`, `kit.py` | Seitenansicht als Punktliste, daraus Platten mit Fasen, Bohrungen, Rippen, Schienen. Drehteile aus einem Profil, Rohre entlang einer Kurve | Waffen, Maschinen, Stadtmöbel |
| Querschnitte und Projektion | `vehicles_lib.py` | Karosserie aus Schlüssellinien, dazwischen glatt gefüllt. Fugen, Fenster und Luken werden in einer Ansicht gezeichnet und auf die Hülle projiziert oder ausgeschnitten | Fahrzeuge |
| Flächensammlung mit drei Detailstufen | `city_lib.py` | Wände, Öffnungen und Dächer werden direkt als Vielecke geschrieben. Dieselbe Funktion läuft dreimal, kleine Teile fallen je Stufe weg | Gebäude, Straßen |
| Distanzfelder | `sdf.py`, `plates.py`, `exosuit.py` | Eine Formel nennt für jeden Punkt im Raum den Abstand zur Oberfläche. Formen verschmelzen weich, Marching Cubes macht ein Netz daraus, danach wird es vereinfacht | Rüstung, Juno V1, organische Übergänge |
| Voxel | `voxkit.py` | Ein Raster wird nach Formeln gefüllt, Kanten gefast, Labyrinthmuster aufgesetzt | Mawgrid, Pixelwesen |
| Höhenfeld und Vielecke im Plan | `city_plan2.py`, `city_ground2.py`, `city_gorge.py` | Grundstücke, Straßen und Ufer als Flächen (shapely), geschnitten entlang eines Höhenrasters, damit Nachbarn lückenlos passen | Boden, Gelände, Schlucht |

### 3.3 Kleines Beispiel

Ein kompletter Poller mit Kollision, von der Idee bis zur Spieldatei:

```python
import nx
nx.reset()
m = nx.Model('demo_bollard')
profil = [(0, 0), (.11, 0), (.11, .05), (.08, .08), (.075, .80), (.10, .84), (.09, .92), (0, .95)]   # Radius, Höhe in m
m.add(nx.lathe(profil, material='iron_black'), 'body', collider='convex')
m.export('city')            # schreibt Models/city/demo_bollard.nxm
```

## 4. Generatoren im Einzelnen

Eintrag „Zeilen“: Umfang des Skripts. Alle Pfade unter `Art/`, wenn nichts anderes dasteht.

| Bereich | Skripte | Eingabe | Ausgabe |
|---|---|---|---|
| Grundlage | `nx.py` (Netze, Verdeckung, Export, Vorschau), `kit.py`, `sdf.py`, `voxkit.py` | | |
| Alte Stadt und Türme | `city_lib.py`, `city_houses.py`, `city_towers.py`, `city_land.py` | Maße im Code | Häuser, sechs Türme, begehbare Wahrzeichen |
| Viertel | `city_quarter.py`, `city_works.py` | Katalog `CAT`: rund 35 Werte je Haus | 26 Stadthäuser, 16 Lager, Werke, Labore |
| Orte und Innenräume | `city_places.py`, `city_places2.py`, `city_rooms.py` | Maße im Code | Zollhaus, Bahnhof, Unterstadt, Gießerei, Wohnung |
| Straßen, Boden, Schienen | `city_plan*.py`, `city_streets.py`, `city_ground2.py`, `city_props2.py rail` | Stadtplan als Vielecke | Bodenstücke, Kais, Brücken |
| Vegetation und Fels | `city_nature.py` | Höhe, Astzahl, Startwert | Bäume, Büsche, Felsen, Gelände |
| Schlucht, Ferne | `city_gorge.py`, `city_shore.py`, `city_far.py` | Höhenfeld, fertige Stadt | Schlucht, Ufer, vereinfachte Häuserblöcke |
| Ausstattung | `city_props.py`, `city_props2.py`, `city_birds.py` | Maße im Code | rund 100 Objekte |
| Platzierung | `city_layout.py`, `city_layout2.py`, `city_fill.py`, `city_life.py` | Plan, Kollision der Modelle | `layout.json` |
| Waffen | `weapons.py`, `kit.py` | Seitenumrisse in mm | 16 Dateien mit Ansatzpunkten |
| Fahrzeuge | `vehicles_*.py`, `vehicles_lib.py` | Schlüssellinien | 13 Dateien |
| Kreaturen, Bosse | `creatures*.py`, `voxkit.py` | Formeln, Raster | 18 Dateien |
| Menschen | `human.py`, `figure.py`, `skin.py`, `hair.py`, `wardrobe.py`, `cloth.py`, `cast.py`, `people.py` | Merkmale je Figur in `cast.py` | 21 Modelle mit Texturen |
| Anzüge | `exosuit.py`, `plates.py` | Plattenumrisse auf der Haut | Halcyon, Basalt, Truppen, Postmeister |
| Texturen | `textures.py`, `city_mats.py` | Formeln in Metern | 28 Sätze zu je drei Bildern |
| Animation | `anim.py`, `anim_combat.py`, `body.py` | Posen als Zahlen | 112 Clips |
| Oberfläche | `ui/icons.py`, `ui/items.py`, `ui/map.py` | Zeichenbefehle, fertige Modelle | Symbole, Bilder, Karte |
| Klang | `Audio/*.py` | Formeln, Noten im Code | 236 OGG-Dateien |

**Gebäude.** `house()` in `city_quarter.py` nimmt Breite, Tiefe, Geschosse, Dachart, Ladenzeile, Erker, Balkone und Farben. `facade()` teilt jede Wand in Achsen, `window()` setzt den passenden Fenstertyp, `opening()` baut die Laibung direkt aus Flächen, ohne teure Verschneidung. Die Türme sind einzeln geschrieben, sie teilen sich nur die Bausteine.

**Vegetation.** Ein Baum ist ein Stamm, der sich zweimal verzweigt, mit zufälliger, aber fest vorgegebener Krümmung. Blätter sind Karten mit einer berechneten Zweigtextur. Fernstufen lassen Blätter weg und vergrößern die übrigen.

**Waffen.** Umrisse in Millimetern, dazu Bohrungen, Nuten, Rippen, Schienen und Schrauben aus `kit.py`. Verschluss, Magazin und Abzug sind eigene Knoten, damit das Spiel sie bewegen kann. Mündung, Hülsenauswurf und Hände haben Ansatzpunkte.

**Fahrzeuge.** Glatte Hülle aus Querschnitten, Fugen und Lampen projiziert, Räder aus Profil und Speichen. Räder, Lenkrad, Türme und Greifer sind Gelenkteile.

**Gegner und Bosse.** Mawgrid ist ein gefülltes Raster mit 35 cm Kantenlänge und Labyrinthrelief, ohne Skelett. Mechanische Gegner bestehen aus denselben Bausteinen wie Waffen. Der Postmeister ist ein Mensch mit Unteranzug und Platten aus `plates.py`. Sein Verhalten und das der anderen steht in C#.

**Menschen.** Das MakeHuman-Grundnetz wird mit Reglern geformt und Knochen für Knochen auf das eigene Skelett gesetzt. Haut, Lippen und Augen werden nach der Lage auf der echten Oberfläche bemalt. Kleidung wird aus der Körperoberfläche geschnitten und von Blenders Stoffrechner 28 Bilder lang fallen gelassen, danach fest gespeichert.

## 5. UV-Koordinaten

| Verfahren | Wo | Wirkung |
|---|---|---|
| Kastenprojektion in Metern (`nx._box_uv`) | Standard | Jede Fläche nimmt ihre stärkste Achse. Texturen sind überall gleich groß, Zusammennähen entfällt |
| Metermaß je Wand (`city_lib.py`) | Gebäude | Ziegel und Fenster laufen sauber um das Haus |
| Streifenblatt (`city_mats.py trim`) | Kleinteile an Häusern | 21 einfache Materialien in einem Bild, spart Zeichenaufrufe |
| MakeHuman-Aufteilung | Haut | übernommen (CC0) |
| Zuschnitt aus der Körperfläche (`cloth.fit_uv`) | Kleidung | jede Kleiderlage bekommt eigene Bilder |

## 6. Texturen und Materialien

`textures.py` rechnet in echten Metern. Bausteine sind nahtloses Rauschen über Fourier-Reihen, Zellmuster, Ziegelverbände und gezeichnete Kratzer. Aus einer Höhenkarte entstehen Normalen und Verdeckung. Es gibt keine Fotos.

| Datei | Kanäle |
|---|---|
| `<name>_A.png` | Grundfarbe, fast neutral. Bei Blättern im Alpha die Aussparung |
| `<name>_N.png` | Normale, Grün zeigt nach oben (OpenGL-Art) |
| `<name>_M.png` | Rot Metall, Grün Verdeckung, Blau Höhe, Alpha Glätte (128 = neutral) |

`materials.json` hält 145 benannte Materialien: Farbe, Textur, Kachelgröße, Metall, Glätte, Leuchten, Abriebfarbe, Shader. Modelle speichern nur den **Namen**. Dadurch ändert eine Zeile alle Bronzeteile der Stadt, und Lackierungen tauschen Namen aus. In Unity macht `Runtime/Kit/Kit.cs` daraus Materialien für 15 eigene Shader.

## 7. Skelett und Animation

- **Skelett:** 50 Knochen in `body.py`, für alle Menschen und Anzüge gleich. Hautgewichte kommen umgerechnet aus MakeHuman, höchstens vier je Punkt. Rüstungsplatten hängen starr an einem Knochen.
- **Clips:** Eine Pose nennt Ziele für Hände, Füße, Hüfte und Wirbelsäule. `solve()` rechnet Arme und Beine mit Zwei-Knochen-IK aus. `anim.py` speichert 30 Bilder je Sekunde.
- **Dateiformat `heroes.bytes`:** `NXA1`, Länge, JSON-Kopf (Knochen, Clips, Ereignisse), danach je Bild Hüftlage und eine Drehung je Knochen als 32-Bit-Zahlen.
- **Wiedergabe:** eigener Code in `Runtime/Kit/Rig.cs`, Überblendung, getrennter Oberkörper, Fuß-IK. Unitys Mecanim wird nicht benutzt.

## 8. Effekte

Effekte sind der größte Teil, der an Unity hängt. Sie werden nicht vorab erzeugt. `Fx.Explode` startet Schichten aus Blitz, Druckwelle, Feuer, Rauch, Funken und Brandfleck. Jede Schicht ist eine einfache Fläche oder Kugel, deren Bild `Fx.shader` in einem von 26 Modi aus Rauschformeln berechnet. Es gibt keine Bildfolgen und keine Effektpakete. Ein Budget je Grafikstufe begrenzt die Zahl der Partikel. Der genaue Ablauf steht im Audit, Abschnitt 8.2.

## 9. Klang und Musik

`dsp.py` enthält Oszillatoren, Filter, Hall, Verzerrung und Begrenzer, `parts.py` fertige Klangteile wie Knall, Servo oder Trümmer. Jede Datei `sfx_*.py` meldet ihre Klänge mit `@clip(name, varianten)` an. Der Startwert ist die Prüfsumme des Namens. `music.py` enthält die Noten als Text, `synth.py` die Instrumente. Schleifen sind in sich geschlossen gerechnet, ein Ausklang läuft in den Anfang hinein. ffmpeg speichert OGG Vorbis mit `+bitexact`.

## 10. Das Format `.nxm`

```
4 Byte  "NXM1" oder "NXM2"
4 Byte  Länge des Kopfs            (NXM2: danach Länge des Inhalts und 4 Byte frei)
Kopf    JSON: nodes, meshes, bones
Inhalt  je Netz: Position 3×f32, Normale 3×f32, UV 2×f32, Farbe 4×u8,
        bei Skelett: 4×u8 Knochen, 4×f32 Gewicht, danach Dreiecke als u32, danach Gesichtsformen
```

Achsen wie Unity: y nach oben, z nach vorn, linkshändig. `NXM2` speichert denselben Inhalt nach Bytes sortiert und gepackt. Lesen können das Format `Editor/NxmImporter.cs` und `Tools/nxm.py`, umwandeln `Tools/nxm2glb.py`.

## 11. Reproduzierbarkeit: Ergebnis

Am 22. Dezember 2026 wurden alle erzeugten Inhalte in einem getrennten Ordner von null an neu gebaut und mit den ausgelieferten Dateien verglichen. Die Originale wurden nur gelesen. Windows 11, Python 3.13, Pakete aus `Tools/requirements-art.txt`, 301 Aufträge.

**Ergebnis: 1.248 von 1.262 Dateien (98,9 %) entstehen gleich oder gleichwertig neu.**

| Gruppe | Dateien | bitgleich | gleicher Inhalt | gleichwertig | anders | nicht erzeugt |
|---|---|---|---|---|---|---|
| Stadtmodelle | 297 | 204 | 0 | 93 | 0 | 0 |
| Fernmodelle der Häuserblöcke | 64 | 54 | 0 | 0 | 10 | 0 |
| Kreaturen | 18 | 16 | 2 | 0 | 0 | 0 |
| Waffen | 16 | 13 | 2 | 1 | 0 | 0 |
| Fahrzeuge | 13 | 0 | 1 | 12 | 0 | 0 |
| Menschen, Anzüge, Juno V1 | 26 | 0 | 0 | 26 | 0 | 0 |
| Materialtexturen | 84 | 40 | 44 | 0 | 0 | 0 |
| Personentexturen | 478 | 218 | 223 | 34 | 0 | 3 |
| Klänge, Musik, Klangliste | 237 | 56 | 0 | 181 | 0 | 0 |
| Animationen | 1 | 0 | 1 | 0 | 0 | 0 |
| Stadtplan und Personendaten | 23 | 22 | 0 | 1 | 0 | 0 |
| Symbole, Karte, Gegenstandsbilder | 5 | 2 | 1 | 1 | 1 | 0 |
| **Summe** | **1.262** | **625** | **274** | **349** | **11** | **3** |

- **Bitgleich:** gleiche Prüfsumme (die Dateien werden Byte für Byte verglichen).
- **Gleicher Inhalt:** Bilder Pixel für Pixel gleich, nur anders gepackt. Modelle mit denselben Punkten bis auf höchstens 1 mm.
- **Gleichwertig bei Modellen:** gleiche Knoten und Materialien, höchstens 2 % mehr oder weniger Dreiecke, höchstens 1 % andere Fläche, Außenmaße innerhalb von 0,2 %. Bei Menschen und Anzügen zählt der Abstand der Oberflächen: im Mittel höchstens 1 mm, bei 99 % der Punkte höchstens 10 mm.
- **Gleichwertig bei Bildern:** mittlere Abweichung höchstens 1,5 von 255. **Bei Klängen:** Abweichung mindestens 20 dB leiser als der Klang.

Nicht verglichen wurden handgeschriebene Dateien: `materials.json`, Übersetzungen, Shader und Schriften.

### Gemessene Abweichungen

| Inhalt | Abweichung | Ursache |
|---|---|---|
| Stadt, Fahrzeuge, Waffen | Außenmaße gleich. Höchstens 38 Dreiecke Unterschied, meist nur andere Reihenfolge der Punkte | andere Aufteilung derselben Fläche in Dreiecke, vermutlich durch andere Bibliotheksversionen |
| Menschen, Anzüge | Oberflächen im Mittel 0,02 bis 0,41 mm auseinander, an einzelnen Falten und Plattenrändern bis rund 3 cm | Der Stoffrechner und die Vereinfachung verstärken kleinste Rundungsunterschiede |
| 34 Kleidungsbilder | mittlere Abweichung höchstens 1,0 von 255 | werden nach der Lage der Falten gemalt |
| 181 Klänge | Abweichung 26 bis 109 dB leiser als der Klang, Median 55 dB | anderer Stand von ffmpeg und Rundung |
| Stadtplan | alle 9.257 Objekte gleich, ein Gehweg liegt an einer Bordsteinkante 12 cm anders | Rundung beim Abtasten der Höhe |
| `metro_passage` | Form gleich, Normalen und Schatten anders | Das Original wurde nach dem Export direkt in der Datei korrigiert |

### Was nicht gleich herauskommt

| Datei | Befund | Folge |
|---|---|---|
| 10 von 64 Fernblöcken (`far/block_*`) | Form gleich, ein Dach- oder Wandmaterial mehr | Sie wurden offenbar aus einem älteren Stand der Häuser abgeleitet. Nur aus großer Entfernung sichtbar |
| `UI/items.png` | Anzüge sehen anders aus | **Das ausgelieferte Bild zeigt noch die V1-Anzüge.** Die Neuerzeugung zeigt die heutigen. Das Original blieb unverändert |
| 3 Bilder `juno_shirt_*` (127 KB) | kein Generator erzeugt sie noch, kein Modell und kein Code nennt sie | Reste eines alten Kleidungsstücks. Nicht gelöscht |

### Der wichtigste Fund: Modelle aus älteren Generatorständen

84 Stadtmodelle kamen zuerst mit anderen Materialien heraus, bei exakt gleicher Form. Grund: Die Regel, welche Kleinteile auf das gemeinsame Streifenblatt kommen, wurde mehrmals geändert, ohne alle Modelle neu zu exportieren. Die alten Stände sind jetzt als Schalter erhalten:

| `NX_TRIM` | Stand | Modelle |
|---|---|---|
| leer | heute | alle übrigen |
| `v1` | ohne Regel für große Böden | 34 Aufträge |
| `v0` | dazu ohne Regel für Ziegeldächer | 1 Auftrag |
| `off` | ohne Streifenblatt | 49 Aufträge |

Die Zuordnung steht in `Tools/rebuild_older.json`, das Vergleichsskript wendet sie selbst an. Mit den passenden Schaltern sind die meisten dieser Modelle bitgleich. Wer eines davon normal neu exportiert, bekommt die heutige Regel. Das spart bei Objekten Zeichenaufrufe, ändert aber das Aussehen leicht.

### Schritte, die vorher nur auf dem Entwicklungsrechner liefen

| Schritt | Zustand vorher | jetzt |
|---|---|---|
| Probebilder | feste Linux-Pfade in 10 Skripten, `ui/icons.py` brach unter Windows ab | Ordner über `NEXUS_TMP`, sonst Temp-Ordner |
| Vorschau von Figuren und Anzügen | brauchte `os.fork`, unter Windows nicht vorhanden | läuft nacheinander |
| `juno.py` (V1) | schrieb unter dem Namen `juno` und hätte die heutige Juno ersetzt | schreibt `juno_v1` |
| Prüfung der Klänge | brach unter Windows ab | behoben |
| Paketversionen | nirgends notiert | `Tools/requirements-art.txt` |
| Reihenfolge der Stadt | nur im Kopf der Skripte | in `Tools/rebuild.py`. Der Stadtplan muss zweimal laufen: vor und nach den Bodenstücken |

**Nicht belegbar bleibt**, mit welchen Paketversionen die Originale entstanden sind. Die genannten Versionen sind die geprüften, nicht unbedingt die ursprünglichen. Die MakeHuman-Daten liegen fertig gepackt bei. Neu packen lässt sich `makehuman_cc0.npz` nur mit dem Paket `anny` 0.6.2, das wurde nicht versucht.

## 12. Zufall und Parameter

| Bereich | Startwert | Wo |
|---|---|---|
| Gebäude, Pflanzen, Objekte | Prüfsumme des Modellnamens (`nx.hash_name(name) % 9999`) | `city_lib.make` |
| Blaukanal der Eckpunkte | Prüfsumme des Teilenamens | `nx.export` |
| Stadtplan, Leben in der Stadt | feste Zahlen 7, 11, 41, 77, 4 | `city_layout.py`, `city_life.py`, `city_plan.py` |
| Schlucht | feste Zahlen je Funktion | `city_gorge.py` |
| Texturen | feste Zahlen je Muster | `textures.py`, `city_mats.py` |
| Menschen | `seed` je Figur | `cast.py` |
| Haare, Haut, Voxel | fester Startwert als Parameter | `hair.py`, `skin.py`, `voxkit.py` |
| Klänge | CRC32 des Klangnamens | `Audio/dsp.py` |
| Reihenfolge von Mengen | `PYTHONHASHSEED=0` | setzt `rebuild.py` selbst |

Die Parameter der Modelle stehen im Quelltext: Häuser in `CAT` (`city_quarter.py`, `city_works.py`), Figuren in `CAST` (`cast.py`), alles andere als Maße in der jeweiligen Funktion. Mit dem Quellstand in Git sind sie gesichert.

## 13. Einrichtung auf einem anderen Rechner

### 13.1 Voraussetzungen

| Werkzeug | Version | Wofür |
|---|---|---|
| Windows 10/11 oder Linux, 64 Bit | geprüft: Windows 11 | |
| Python | 3.13, 64 Bit | von `bpy` 5.3.1 verlangt |
| Pakete | `Tools/requirements-art.txt` | Generatoren |
| ffmpeg mit libvorbis | geprüft: 9.0.1 | nur Klang |
| Unity | 6000.3.31f1 | nur für das Spiel, nicht für die Generatoren |
| Speicher | 16 GB RAM, rund 5 GB frei für Umgebung und Kopie | |

### 13.2 Installieren

Im Ordner `project-nexus`, mit dem Paketmanager [uv](https://docs.astral.sh/uv/):

```powershell
uv venv --python 3.13 .pipeline\env
uv pip install --python .pipeline\env\Scripts\python.exe -r Tools\requirements-art.txt
```

Diese Schritte wurden auf dem Entwicklungsrechner in einer leeren Umgebung nachgestellt: gleiche Paketversionen, drei Probemodelle bitgleich. Auf einem zweiten Rechner wurden sie noch nicht ausprobiert.

Unter Linux heißt der zweite Pfad `.pipeline/env/bin/python`. Ohne uv geht dasselbe mit `python -m venv` und `pip`.

**Smart App Control:** Ist diese Windows-Funktion an, prüft sie unbekannte Programmdateien. Auf dem Entwicklungsrechner hat sie eine Umgebung mit Python 3.11 dauerhaft gesperrt. Die Umgebung mit Python 3.13 durfte starten, nachdem eine numpy-Datei beim ersten Laden einmal abgelehnt worden war. Bei einer Sperre die Schutzfunktion bitte nicht abschalten. Besser Python von python.org nehmen, denn dieses Installationsprogramm ist signiert.

### 13.3 Prüfen, ohne etwas zu verändern

```powershell
.pipeline\env\Scripts\python.exe Tools\rebuild.py
```

Das Skript kopiert Generatoren und Daten nach `.pipeline\rebuild`, löscht **dort** alle erzeugten Dateien, baut sie neu und vergleicht sie mit den Originalen. Die Originale liest es nur. Auf dem Entwicklungsrechner dauert das rund 25 Minuten, davon allein 14 für das archivierte Juno-V1-Modell. Einzelne Bereiche gehen mit `--only weapons`, die Auswertung allein mit `--compare`.

### 13.4 Etwas ändern oder neu bauen

Die Generatoren schreiben direkt nach `Unity/Assets/Nexus/Resources`. Vorher committen, damit sich jede Änderung zurücknehmen lässt.

```powershell
cd Art
..\.pipeline\env\Scripts\python.exe weapons.py longshore          # eine Waffe, mit Vorschaubild
..\.pipeline\env\Scripts\python.exe city_quarter.py st_07          # ein Haus
..\.pipeline\env\Scripts\python.exe people.py teo -x               # eine Figur
..\.pipeline\env\Scripts\python.exe textures.py limestone          # ein Textursatz, Name der Funktion
```

Umgebungsvariablen: `NEXUS_TMP` legt den Ordner für Probebilder fest, `PYTHONHASHSEED=0` macht die Reihenfolge von Mengen fest, `NX_CORNER_SHADE=1` stellt die alte Schattenberechnung der Version 0.2 wieder her. `NX_TRIM` wählt einen älteren Stand der Materialregel (Abschnitt 11).

**Reihenfolge bei der Stadt:** erst alle Einzelmodelle, dann `city_layout.py`, `city_ground2.py`, noch einmal `city_layout.py`, `city_far.py`, zuletzt `ui/map.py` und `ui/items.py`. `city_shore.py` muss nach `city_nature.py` laufen, weil beide `skyline_far` schreiben. `Tools/rebuild.py` hält diese Reihenfolge ein.

### 13.5 Ein neues Modell ins Spiel bringen

1. Funktion im passenden Skript schreiben, exportieren, Vorschaubild ansehen.
2. Unity öffnen oder `build.ps1` starten. Der Import läuft von selbst.
3. Einbinden: Waffen und Gegenstände in `Core/Items.cs`, Stadtobjekte in `city_layout.py`, Fahrzeuge im Code der Fahrzeugklasse.
4. `python Tools/lint/names.py` findet falsch geschriebene Modell-, Knoten- und Klangnamen.
5. Testteil laufen lassen und den Screenshot ansehen.

## 14. Grenzen

- **Gestaltung bleibt Handarbeit.** Ein neues Stadthaus ist ein Parametersatz. Eine neue Waffe, ein Turm oder ein Boss ist neuer Code mit mehreren Runden aus Vorschau und Korrektur.
- **Keine automatische Schönheitsprüfung.** Geprüft werden Namen, Zahlen und Abstürze. Ob etwas gut aussieht, sieht nur jemand, der das Bild anschaut. Die schwarzen Böden in Kapitel 4 haben alle Prüfungen bestanden.
- **Klang ist nur gemessen.** Lautstärke, Tonhöhe und Schleifen sind berechnet, angehört hat die Dateien niemand.
- **Drehbücher der Clips** sind Zahlenlisten. Für neue Bewegungen fehlt ein Editor.
