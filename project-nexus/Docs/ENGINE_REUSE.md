# Wiederverwendung der Nexus-Technik in anderen Spielen

Stand: 22. Dezember 2026. Ziel sind **Loot Launch, Destroy All und Abyssal unter Godot**. An diesen Projekten wurde nichts geändert, sie wurden auch nicht geöffnet. Es geht um die Technik, nicht darum, Nexus-Figuren oder den Nexus-Stil zu übernehmen. Wie die Technik arbeitet, steht in [PRODUCTION_PIPELINE.md](PRODUCTION_PIPELINE.md).

**Empfehlung:** Zuerst die Modellgeneratoren mit glTF-Ausgabe und die Testbots übernehmen. Beides bringt am meisten und hängt nicht am Stil. Effekte und Atelier danach, Klang bei Bedarf.

## 1. Übersicht

| Baustein | Läuft ohne Änderung | Muss angepasst werden | Muss neu geschrieben werden |
|---|---|---|---|
| Modellgeneratoren | `nx.py`, `kit.py`, `sdf.py`, `voxkit.py`, `vehicles_lib.py`, `city_lib.py` | Maße, Formen und Materialnamen je Spiel | nichts, Ausgabe über `Tools/nxm2glb.py` |
| Texturen und Materialien | `textures.py` und die PNG-Dateien | Farben und Muster | Shader für Abrieb und Leuchtlinien in Godots Sprache |
| Automatische Produktion | `Tools/rebuild.py`, `rebuild_compare.py` | Liste der Aufträge | nichts |
| Visuelle Kontrolle | Vorschau mit Blender (`nx.preview`) | Kamerapunkte | Bildaufnahme im Spiel |
| Gameplay-Testbots | nur das Konzept | | Bot je Spiel in GDScript oder C# |
| Atelier | nur das Konzept | | Szene in Godot |
| Screenshots und Videos | ffmpeg-Teil | | Aufnahme, Godot bringt dafür den Movie Maker mit |
| Leistungsmessung | Auswertung (Median, p95, p99) | | Messpunkte über `Performance` und `RenderingServer` |
| Klang und Musik | `Audio/*.py`, OGG-Dateien | Klangliste je Spiel | Musiksteuerung |
| Spielregeln in `Core/` | als C#-Bibliothek in Godot mit .NET | | bei GDScript neu |

## 2. Parametrische Modelle in Godot

`Tools/nxm2glb.py` wandelt jede `.nxm`-Datei in glTF um. Sieben unterschiedliche Modelle wurden so umgewandelt und in Blender wieder geladen: Waffe, Baum, Haus, Anzug, Boss, Fahrzeug und Mensch. Dreiecke, Größe, Knochen und Gesichtsformen stimmten überein. **In Godot selbst wurde noch nichts geladen**, dort ist kein Test gelaufen.

```powershell
.pipeline\env\Scripts\python.exe Tools\nxm2glb.py ausgabe Unity\Assets\Nexus\Resources\Models\city\tree_plane.nxm --godot
```

| Nexus | glTF | In Godot zu tun |
|---|---|---|
| Achsen: y oben, z vorn, linkshändig | y oben, rechtshändig, x gespiegelt | nichts, das macht der Umwandler |
| Detailstufen `_lod1`, `_lod2` | eigene Knoten, Stufe in `extras.lod` | im Importskript `visibility_range_begin/end` setzen. Godots eigene Detailstufen reichen für einfache Objekte |
| Kollision `col_*` | mit `--godot` Endung `-colonly` oder `-convcolonly` | nichts, Godot legt daraus Kollisionskörper an |
| Ansatzpunkte (Mündung, Sitz, Licht) | leere Knoten | im Spielcode nach Namen suchen |
| Materialname | gleicher Name, Grundwerte aus `materials.json` | im Importskript durch eigene Materialien ersetzen |
| Verdeckung, Abrieb, Zufall, Leuchtmaske | `COLOR_0` | eigener Shader. **Nicht als Farbe verwenden**, sonst wird das Modell rötlich |
| Gesichtsformen, Skelett | Morph Targets, Skin | nichts |

**Für ein neues Spiel** kommen nur die Werkzeugdateien mit, nicht die Nexus-Modelle: `nx.py`, `kit.py`, `sdf.py`, `voxkit.py`, je nach Bedarf `vehicles_lib.py` und `city_lib.py`, dazu `Tools/nxm.py` und `nxm2glb.py`. Eigene Formen entstehen in neuen Dateien. Der Stil steckt in vier Stellen: Größe der Fasen, Zahl der Segmente, Materialliste und Abriebstärke. Kräftige Fasen, wenige Segmente und flache Farben ergeben schon einen anderen Look als Nexus.

## 3. Texturen und Materialien

Die PNG-Sätze passen in Godots Standardmaterial (`ORMMaterial3D` erwartet eine andere Kanalreihenfolge):

| `_M`-Kanal in Nexus | Bedeutung | Godot `StandardMaterial3D` |
|---|---|---|
| Rot | Metall | Metallic Texture, Kanal Rot |
| Grün | Verdeckung | AO Texture, Kanal Grün |
| Blau | Höhe | Heightmap hat keine Kanalwahl. Bei Bedarf als eigenes Bild speichern |
| Alpha | Glätte | Roughness braucht `1 - Alpha`. Am einfachsten beim Umwandeln umrechnen |

Die Normalmaps nutzen Grün nach oben, wie Godot. Übernehmen sollte man vor allem die **benannte Materialliste**: Modelle kennen nur Namen, Werte stehen an einer Stelle. Damit lässt sich der Stil eines ganzen Spiels ändern, ohne Modelle neu zu bauen.

## 4. Automatische Produktion und Reproduzierbarkeit

`rebuild.py` baut alle Inhalte in einem getrennten Ordner neu und vergleicht Prüfsummen, Dreiecke, Maße, Bilder und Klänge. Für ein neues Spiel sind drei Regeln wichtiger als das Skript, weil sie in Nexus gefehlt haben:

1. Paketversionen vom ersten Tag an festschreiben (`requirements-art.txt`).
2. Nach jeder Änderung an einem Generator alle betroffenen Modelle neu exportieren oder den alten Stand als Schalter behalten.
3. Zufall immer aus einem festen Startwert, nie aus der Reihenfolge einer Menge.

## 5. Gameplay-Testbots

Der Bot ist der Teil, der die meisten Fehler gefunden hat. Der Aufbau ist unabhängig von der Engine:

| Baustein in Nexus | Zweck | Umsetzung in Godot |
|---|---|---|
| Virtuelle Eingabe | Bot drückt dieselben Tasten wie der Spieler | `Input.action_press`, `Input.parse_input_event` |
| Echte Mausklicks auf Knöpfe | findet Knöpfe, die verdeckt oder unerreichbar sind | `InputEventMouseButton` an die Bildschirmlage des Knopfs schicken |
| `Check(Text, Bedingung)` | eine Zeile je Prüfung, bestanden oder nicht | gleiche Funktion, Bericht als Textdatei |
| Teile, die einzeln starten | kurze Läufe, parallel | Startargument, `OS.get_cmdline_user_args()` |
| Eigener Testspielstand | schützt den Spielstand des Menschen | eigener Pfad unter `user://` |
| Fehlermeldungen zählen als Fehler | stille Fehler fallen auf | Ausgabe des Prozesses nach `ERROR` durchsuchen |

**Lehre aus Nexus:** Ein Bot darf nichts abkürzen, was er prüfen soll. 18 der 27 Talente waren im Menü nicht erreichbar. Die Tests haben es nicht gemeldet, weil sie sich die Talente direkt gegeben haben. Fortschritt nur über dieselben Knöpfe, die der Spieler hat.

Die nachgebaute Unity-Umgebung (`Tools/sim`) braucht man für Godot nicht. Godot startet mit `--headless` ohne Fenster. Bilder gibt es dabei aber nicht, für Screenshots muss das Spiel sichtbar laufen.

**Vorschläge je Spiel**, nur aus den Namen abgeleitet und vor Beginn zu prüfen: Startphase und Beute in Loot Launch, viele Objekte und Bildzeit in Destroy All, Bereichswechsel und Lichtverhältnisse in Abyssal.

## 6. Visuelle Kontrolle

1. Feste Kamerapunkte je Ort und Tageszeit, Bilder mit gleichem Namen je Lauf.
2. Bilder nebeneinander legen und wirklich ansehen.
3. Zahlen nur als Alarm: Anteil fast schwarzer Pixel, mittlere Helligkeit, Abweichung vom letzten Bild.
4. Fehler am Modell zusätzlich als Test festhalten. In Nexus prüft ein Test alle Modelle auf schwarz gebackene Böden.

Ein reiner Pixelvergleich taugt bei bewegten Szenen nicht, weil Partikel und Wetter schwanken.

## 7. Atelier

Ein Raum, in dem jedes Modell einzeln drehbar ist, mit Tageszeit, Zoom und Animation. Er findet Fehler, die im Spiel untergehen. Eine kleine Fassung reicht: Liste aus dem Modellordner, Bühne, drei Lichtstimmungen, Taste für Detailstufen, Taste für Kollision.

## 8. Aufnahme und Messung

- **Bilder:** `get_viewport().get_texture().get_image().save_png(...)` nach dem Zeichnen des Bilds.
- **Video:** `godot --write-movie datei.avi` rechnet mit fester Bildrate und ruckelt nicht. Danach mit ffmpeg umwandeln.
- **Leistung:** Bildzeiten sammeln und Median, p95 und p99 ausgeben, dazu Zeit von Hauptprozess und Grafikkarte getrennt. Messläufe einzeln starten, nie parallel. Nexus-Vorlage: `Core/FrameStats.cs`, reine Rechnung ohne Unity.

## 9. Was sich nicht lohnt

- Unity-Shader Zeile für Zeile übersetzen. Besser die Formel nehmen und in Godots Sprache neu schreiben.
- `Fx.cs` umwandeln. Übertragbar ist der Aufbau in Schichten mit festen Zeiten und einem Budget, nicht der Code.
- Den Stadtplan übernehmen. `city_layout.py` ist auf Meridian zugeschnitten.
- Menschen auf MakeHuman-Basis, wenn das Spiel stilisierte Figuren hat.

## 10. Vorgeschlagene Reihenfolge

| Schritt | Ergebnis | Fertig, wenn |
|---|---|---|
| 1. Werkzeugpaket | eigener Ordner mit Generatorgrundlage, Umwandler, Paketliste | ein Beispielmodell entsteht auf einem zweiten Rechner gleich |
| 2. Ein Testobjekt in einem Godot-Projekt | Importskript für Detailstufen und Materialien | Modell steht richtig herum, Kollision stimmt, Farben passen zum Spiel |
| 3. Testbot | ein Durchlauf vom Start bis zum ersten Ziel mit Bericht | absichtlich eingebauter Fehler wird gemeldet |
| 4. Feste Kamerapunkte | Bildsatz je Lauf | Vergleichsblatt entsteht automatisch |
| 5. Kleines Atelier | alle Modelle einzeln ansehbar | |
| 6. Effekte und Klang | nach Bedarf je Spiel | |

Mit welchem Spiel man beginnt, hängt davon ab, wo gerade die meisten Modelle oder die meisten Fehlersuchen anstehen. Das kann ich erst nach einem Blick in die Projekte sagen.

**Rechte:** Die Generatoren sind eigener Code. Blender (GPL) wird nur als Werkzeug benutzt, erzeugte Modelle fallen nicht unter die GPL. Skripte, die `bpy` einbinden, sollte man vor einer Weitergabe an Dritte lizenzrechtlich prüfen lassen. Das ist keine Rechtsberatung.
