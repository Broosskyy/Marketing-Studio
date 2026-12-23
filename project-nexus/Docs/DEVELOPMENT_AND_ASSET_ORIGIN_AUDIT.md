# Nexus Ascension: Entwicklungs-, Technologie- und Herkunftsaudit

Geprüfter Stand: Commit `d376ef9`, Branch `claude/inspiring-keller-zn33v5`, 22. Dezember 2026.
Umfang: reine Bestandsaufnahme. Es wurde kein neuer Build erstellt, kein Test gestartet, kein Generator ausgeführt und am Spiel nichts geändert. Diese Datei ist die einzige Änderung.

**Wie die Aussagen entstanden sind**

| Kennzeichen | Bedeutung |
|---|---|
| Gezählt | mit einem Skript aus Dateien, Git-Historie oder Modelldateien berechnet |
| Gelesen | aus dem Quellcode abgeleitet, mit Pfadangabe |
| Gemessen | aus den gespeicherten Berichten `Unity/Shots/<Teil>/report.txt` oder früheren Messläufen auf dem Test-PC |
| Nicht belegt | im Repository gibt es keinen Nachweis, die Lücke wird genannt |

Pfade ohne Zusatz gelten ab `project-nexus/`. `R/` steht für `Unity/Assets/Nexus/Runtime/`, `C/` für `Unity/Assets/Nexus/Core/`, `Res/` für `Unity/Assets/Nexus/Resources/`.

**Grenzen dieses Audits**

- Fast der gesamte Inhalt entstand in einer früheren Cloud-Sitzung. Ihr Protokoll wurde nicht ausgewertet. Aussagen über diese Phase stützen sich nur auf Git, Code und Dokumente.
- „Keine Fremdquelle gefunden“ heißt: Im Repository gibt es keine Spur davon. Ein Beweis für das Gegenteil ist damit nicht möglich.
- Drei Hilfsagenten haben Spielsysteme, Grafik und Stadt am Code untersucht. Ihre wichtigsten Befunde wurden anschließend am Code nachgeprüft, nicht aber jede einzelne Zeilenangabe.

---

## 1. Management-Zusammenfassung

1. **Die sichtbare 3D-Welt ist überwiegend durch projekteigenen Code entstanden.** 434 Modelldateien (321 MB) stammen aus Python-Generatoren in `Art/`, die Blender als Geometriebibliothek benutzen. Es gibt keine Datei aus einem Asset Store, keine FBX-, OBJ-, GLTF- oder BLEND-Datei und keinen Download-Code.
2. **Eine wichtige Ausnahme sind die Menschen.** Körper, Gesichtsformen, Gelenke und Hautgewichte bauen auf dem fertigen Grundmodell von MakeHuman auf (CC0). Darauf beruhen 21 Menschenmodelle, ihre Texturen und indirekt die beiden Exo-Anzüge: 207,1 von 499,4 MB, also 41,5 % der Spieldaten nach Dateigröße.
3. **Fremd und unverändert sind nur zwei Schriftfamilien** (Jost, Barlow Condensed, SIL OFL), zusammen 0,11 MB.
4. **Es gibt keinen Hinweis auf Bild-, 3D- oder Audio-KI.** Der Code selbst wurde jedoch von einer KI (Claude) geschrieben. „Eigenleistung“ meint in diesem Bericht: für dieses Projekt geschrieben, nicht: von Hand modelliert.
5. **Unity liefert den Renderer, die Physik, das Partikelsystem und das Skinning.** Eigene Leistung sind Inhalte, Materialien und Shader, Effekte, Animationssystem, Streaming, Spielregeln, Oberfläche und Tests. Terrain, Mecanim, NavMesh, Cinemachine, VFX Graph, Shader Graph und Addressables werden nicht benutzt.
6. **519 Prüfungen laufen im echten Windows-Build ohne Fehler.** Viele davon mit unverwundbarer Figur und eingespielter Ausrüstung. Ein Mensch hat das Spiel noch nicht durchgespielt.
7. **Der Audit hat einen schweren Spielfehler gefunden: 18 von 27 Talenten sind für Spieler nicht erlernbar.** Damit sind 11 von 15 aktiven Kräften im normalen Spiel unerreichbar. Die Tests sind trotzdem grün, weil sie die Talente direkt in den Spielstand schreiben (Abschnitt 11.1).
8. **Die Generatoren sind vorhanden, eine Neuerzeugung ist aber nicht belegt.** Es fehlt eine Umgebungsbeschreibung, auf diesem PC fehlen die nötigen Bibliotheken, und mindestens eine Modelldatei wurde direkt gepatcht statt neu erzeugt.
9. **Das Projekt ist ein weit ausgebauter technischer Prototyp, kein veröffentlichungsreifes Spiel.**

---

## 2. Entwicklungsstatistik

### 2.1 Ausgangslage

| Frage | Befund | Beleg |
|---|---|---|
| Was gab es vorher? | Vor `839abe9` enthielt das Repository `.github` (6 Workflows), `.gitignore`, `README.md`, `casual-games/` und `vercel.json`. Kein `project-nexus` | Git-Baum vor `839abe9` |
| Aus bestehenden Projekten übernommen | Nichts nachweisbar. Der Vergleich aller Dateiinhalte (Git-Blob-Hashes) mit dem früheren Repository-Stand ergab **0 identische Dateien** | gezählt |
| Was dieser Vergleich nicht zeigt | leicht veränderte Kopien und Übernahmen aus Projekten außerhalb des Repositorys. Loot Launch und Abyssal wurden auftragsgemäß nicht geöffnet | |
| Neu entstanden | 3.255 Dateien unter `project-nexus`, dazu 1 Workflow `.github/workflows/nexus-unity.yml` | `git diff --name-status` |
| Nur erweitert oder angepasst | außerhalb von `project-nexus` nichts. Fremdes Material angepasst: MakeHuman-Grundmodell (Abschnitt 3) | |

### 2.2 Dateien nach Art

| Gruppe | Dateien | Größe | Einordnung |
|---|---|---|---|
| Unity-Metadaten `.meta` | 1.518 | 1,9 MB | von Unity erzeugt, keine Leistung |
| Unity-Assets `.asset`, `.unity` | 38 | klein | Projekteinstellungen und Grafikprofile, von Unity beziehungsweise `Unity/Assets/Nexus/Editor/NexusSetup.cs` erzeugt |
| Modelle `.nxm` | 434 | 321,4 MB | Ergebnis der Generatoren |
| Bilder `.png`, `.jpg` | 659 | 204,7 MB | Texturen, UI-Bilder, dazu 94 Vorschaubilder in `Docs/previews` (rund 50 MB) |
| Audio `.ogg` | 236 | 18,4 MB | Ergebnis der Generatoren |
| Quellcode | 292 | rund 5 MB | siehe unten |
| Daten, Dokumente, Lizenzen, Sonstiges | Rest | klein | |
| **Versioniert gesamt** | **3.255** | **558,6 MB** | |
| Nicht versioniert | | 4,0 GB `Library`, 1,6 GB `Builds` | Zwischenspeicher und Builds |

### 2.3 Echter Quellcode

Zeilen gesamt und ohne Leerzeilen, gezählt im Arbeitsverzeichnis. Generierte Dateien, Metadaten, JSON und Pakete sind nicht enthalten.

| Bereich | Dateien | Zeilen | ohne Leerzeilen |
|---|---|---|---|
| `Unity/Assets/Nexus/Core` (Regeln, Netzkern) | 46 | 10.209 | 9.460 |
| `Unity/Assets/Nexus/Runtime` (Spiel, enthält auch den Testbot) | 109 | 23.329 | 22.112 |
| `Unity/Assets/Nexus/Editor` | 3 | 309 | 287 |
| `Unity/Assets/Nexus/Tests` | 6 | 1.224 | 1.144 |
| Shader und HLSL | 18 | 2.374 | 2.300 |
| `Art` (3D, Texturen, Animation, UI) | 66 | 18.140 | 16.747 |
| `Audio` | 16 | 4.103 | 3.491 |
| `Tools` | 19 | 2.072 | 1.899 |
| `Server` | 8 | 1.374 | 1.250 |
| `build.ps1` | 1 | 53 | 51 |
| **Summe** | **292** | **63.187** | **58.741** |

Zeilen sind hier ein schwaches Maß. Viele Zeilen enthalten mehrere Anweisungen und über 500 Zeichen. Das verkleinert die Zeilenzahl und ist zugleich eine technische Schuld.

**Generatoren und Werkzeuge:** 66 Python-Dateien in `Art`, davon 41 direkt ausführbar, 16 in `Audio`, davon 3 ausführbar (`Audio/build.py` erzeugt alle Klänge). In `Tools` liegen vier Werkzeuggruppen: Simulation (`sim`), Codeprüfung (`lint`), Shader-Vorschau (`preview`), Weltprüfung (`world`), dazu `nxm.py`.
**Spielsysteme:** 47, einzeln aufgeführt in Abschnitt 7.

### 2.4 Commits und Zeit

| Kennzahl | Wert |
|---|---|
| Commits für Nexus | 90 (`839abe9` bis `d376ef9`), davon 9 Merges |
| Erster und letzter Commit | 21.12.2026 22:38 UTC und 22.12.2026 16:14 UTC |
| Verstrichene Zeit | 17,6 Stunden |
| Summe aller Commit-Abstände bis 1 Stunde | 6,0 Stunden |
| Größte Lücken | 4,6 h, 3,4 h, 2,4 h, 1,2 h |
| Autoren laut Git | 87-mal „Claude“, 3-mal lokale Sitzung unter dem Git-Namen des Eigentümers |

Die **tatsächliche Arbeitszeit ist nicht belegt**. Belegbar ist nur eine Spanne: mindestens die 6,0 Stunden mit dichter Commit-Folge, höchstens 17,6 Stunden. Vor dem ersten Inhalts-Commit (`a6ac5c7`) liegt eine Lücke von 3,4 Stunden, in der wahrscheinlich bereits gearbeitet wurde. Das ist Rechnerlaufzeit einer KI, teils mit parallelen Arbeitsbereichen, und nicht mit Personenstunden vergleichbar.

### 2.5 Vor und nach der lokalen Unity-Installation

| | Vorher (Cloud, bis `5e7398d`) | Nachher (lokal, `65e0bc2`, `be75880`, `d376ef9`) |
|---|---|---|
| Dateien | 1.696 | +1.559, fast nur Metadaten und Unity-Einstellungen |
| Quellcode | praktisch alles | 33 Codedateien geändert, **+237 und −107 Zeilen** |
| Prüfung | Kompilierung gegen Unity-Bibliotheken, eigene Simulation, Blender-Vorschauen | echter Import, echter Windows-Build, 21 Testteile, Screenshots, Video, Zeitmessung |
| Ergebnis | Spiel vollständig geschrieben, nie in Unity gelaufen | Spiel läuft. Behoben: fehlender Assembly-Verweis (ohne ihn kompilierte nichts), Figuren fallen durch den Boden, Klettern und Greifhaken an Brüstungen, pinke Trümmer, dunkle Räume, fehlendes Metro-Gewölbe, überlappende Texte, Kamerafehler, Botfehler |

### 2.6 Arbeit durch Subagenten

- **Cloud-Phase, starke Indizien:** `Docs/V2.md` teilt die Arbeit in sieben Bereiche auf (lead, world, combat, story, net, render, ui) und verlangt Commits ohne Urheberzeile. 24 der 81 normalen Commits haben genau dieses Merkmal, dazu gibt es Merges mit Titeln wie „Merge combat area“ und „Merge online area“.
- Nach diesem Muster kamen aus getrennten Bereichen vor allem Stadt (`42fdbcc`, `3b174bb`, `c231027`, `c26aa5c` und weitere), Kampf (`8ccf757`, `913f8f1`, `64b9d3a`, `b720f3f`, `68853dd`), Geschichte, Online-Modus und Rendering. Wie viele Agenten es waren, ist nicht belegt.
- **Lokale Phase:** Installation, Fehlerbehebung und Testläufe liefen ohne Subagenten. Das Protokoll der lokalen Sitzung zeigt Agentenaufrufe erst für diesen Audit.
- **Dieser Audit:** drei Agenten, nur lesend.

---

## 3. Herkunft aller Assets

### 3.1 Kategorien

A = einzeln per Code geschrieben, B = eigener prozeduraler Generator, C = lokales Werkzeug (Blender, Python-Bibliotheken), D = externe KI-Generatoren, E = Unity oder offizielles Paket, F = externes Material, G = aus bestehendem Projekt, H = nicht eindeutig belegt.

„B + C“ heißt hier: Eigener Python-Code legt Form, Punkte und Maße fest. Blender (`bpy`) rechnet Kanten, Normalen und Vorschaubilder, scikit-image wandelt Distanzfelder in Netze um. Es wurden keine fertigen Modelle in Blender geladen.

### 3.2 Zusammensetzung der rund 500 MB

Gezählt über `Res/`: 1.296 Dateien, 499,41 MB. Das ist die Quelle der Spieldaten. Das Test-ZIP ist zufällig ähnlich groß (503 MB), der entpackte Build hat rund 1,1 GB.

| Kategorie | Dateien | MB | Herkunft |
|---|---|---|---|
| Menschen (21 Modelle, V2) | 21 | 124,79 | **F als Basis**, darauf B + C |
| Personentexturen, Kleidung | 330 | 52,49 | B, gemalt auf Netzen über der MakeHuman-Basis |
| Personentexturen, Haut, Kopf, Augen, Haar | 148 | 14,47 | B, auf der MakeHuman-Oberfläche |
| Exo-Anzüge (Halcyon, Basalt, je zwei Fassungen) | 4 | 15,34 | B + C, angepasst an den MakeHuman-Körper |
| Juno V1 (Archiv) | 1 | 3,79 | B + C, ohne MakeHuman |
| Gebäude | 70 | 66,20 | B + C |
| Boden, Straßen, Schienen, Gelände, Schlucht | 125 | 33,32 | B + C |
| Stadtausstattung und Objekte | 89 | 7,80 | B + C |
| Vegetation | 13 | 1,55 | B + C |
| Fernmodelle der Häuserblöcke | 64 | 1,17 | B, aus eigenen Modellen abgeleitet |
| Kreaturen, Begleiter, Truhe, Beute | 18 | 22,06 | B + C |
| Fahrzeuge und Flugobjekte | 13 | 32,74 | B + C |
| Waffen, Rakete, Granate, Geschütz | 16 | 12,64 | B + C |
| Materialtexturen (28 Sätze) | 84 | 86,71 | B (numpy, scipy, Pillow) |
| Musik | 13 | 12,56 | A und B |
| Effekte, Schleifen, Bedienklänge | 223 | 5,84 | B |
| Klangkatalog | 1 | 0,02 | B |
| Animationen | 1 | 2,37 | A und B |
| Welt-, Material-, Personen- und Sprachdaten | 33 | 1,13 | A und B |
| Icons, Gegenstandsbilder, Karte | 5 | 2,18 | A und B |
| Shader | 18 | 0,13 | A, rufen URP-Bibliotheken auf (E) |
| Schriften mit Lizenztexten | 6 | 0,12 | **F unverändert** |

**Nach Herkunft zusammengefasst**

| Herkunft | MB | Anteil an 499,4 MB |
|---|---|---|
| Eigene Generatoren und eigener Code, ohne fremde Vorlage | 292,2 | 58,5 % |
| Eigene Generatoren auf fremder CC0-Basis (MakeHuman) | 207,1 | 41,5 % |
| Fremd und unverändert (Schriften, Lizenztexte) | 0,1 | 0,02 % |
| Externe KI-Generatoren (D) | 0 gefunden | |
| Aus bestehendem Projekt (G) | 0 gefunden | |

Die Prozentwerte beziehen sich nur auf Dateigröße. Sie sagen nichts über Arbeitsaufwand oder Schöpfungshöhe. In den 207,1 MB steckt viel eigener Anteil (Kleidung, Haare, Rüstung, Gesichtsbemalung), er lässt sich nur nicht als Dateigröße trennen.

### 3.3 Herkunftsmatrix nach Inhalt

| Inhalt | Herkunft | Generator oder Quelle | Ergebnis | Fertig geladen oder selbst konstruiert? |
|---|---|---|---|---|
| Körper, Gesicht, Hände | **F** + B + C | `Art/human_data/makehuman_cc0.npz` über `Art/human.py`, `figure.py`, `people.py` | `Res/Models/heroes/*.nxm` | **fertiges Grundnetz**, verformt, verfeinert, an das eigene Skelett angepasst |
| Gesichtsausdrücke | **F** + B | Face Units von Mika Suominen (CC0) im selben Paket | 16 Formen je Figur, 42 im Editor | übernommen und umgerechnet |
| Skelett | A, Hautgewichte **F** + B | `Art/body.py`, `human.py` (`base_weights`) | 50 Knochen | Aufbau eigen, Gewichte aus MakeHuman umgerechnet |
| Charaktervarianten | B auf F | `Art/cast.py`, `people.py` | 5 Storyfiguren, 8 Passanten, 3 Truppentypen, Cindermail, 4 Editorkörper | Parameter und Outfits |
| Kleidung | B + C auf F | `Art/wardrobe.py`, `cloth.py` | in den Figurenmodellen | aus der Körperoberfläche geschnitten, mit Blenders Stofflöser drapiert |
| Haare | B | `Art/hair.py` | in den Figurenmodellen | selbst konstruiert (Haarkarten) |
| Rüstungen | B + C auf F | `Art/exosuit.py`, `plates.py`, `sdf.py` | `halcyon`, `basalt`, Teile von `cindermail`, `trooper_*` | Platten selbst konstruiert, Unterlage ist die Körperoberfläche |
| Waffen | B + C | `Art/weapons.py`, `kit.py` | `Res/Models/weapons/*.nxm` | selbst konstruiert |
| Gegner | B + C, Truppen auf F | `Art/creatures*.py`, `voxkit.py`, `people.py` | `Res/Models/creatures`, `Res/Models/heroes/trooper_*` | selbst konstruiert, Menschen siehe oben |
| Bosse | Mawgrid B + C, Postmeister B + C auf F | `Art/creatures.py`, `wardrobe.py`, `plates.py` | `mawgrid`, `mawgrid_air`, `cindermail` | selbst konstruiert, beim Postmeister fremde Körperbasis |
| Fahrzeuge | B + C | `Art/vehicles_*.py` | `Res/Models/vehicles` | selbst konstruiert |
| Flugobjekte | B + C | `Art/vehicles_flyers.py` | `flyer_pod`, `flyer_barge`, `skyship` | selbst konstruiert |
| Gebäude, Hochhäuser | B + C | `Art/city_houses.py`, `city_quarter.py`, `city_towers.py`, `city_works.py`, `city_places*.py` | 70 Modelle | selbst konstruiert |
| Fassaden, Fenster, Balkone, Dächer | B | `Art/city_lib.py`: `facade` (351), `window` (287), `balcony` (320), `curtain` (418), `_roof` in `city_quarter.py` (267) | in den Gebäuden | selbst konstruiert |
| Straßen, Plätze | B + C | `Art/city_streets.py`, `city_plan*.py`, `city_ground2.py` | `street_*`, `isle_*` | selbst konstruiert |
| Innenräume | B + C | `Art/city_places.py`, `city_places2.py`, `city_rooms.py` | in den Gebäuden, `undercroft`, `metro_*` | selbst konstruiert |
| Vegetation | B + C | `Art/city_nature.py` | 13 Modelle | selbst konstruiert |
| Landschaft, Terrain | B + C | `Art/city_nature.py`, `city_gorge.py`, `city_shore.py`, `city_land.py` | `terrain_wild`, `gorge_*`, `skyline_far` | selbst konstruiert, kein Unity-Terrain |
| Himmel, Wasser | A, Beleuchtungsfunktionen E | `Res/Shaders/Sky.shader`, `Water.shader`, `R/World/Look.cs` | zur Laufzeit berechnet | programmiert |
| Texturen | B | `Art/textures.py`, `city_mats.py`, `skin.py`, `cloth.py`, `wardrobe.py` | `Res/Textures` | berechnet aus Rauschen und Mustern, keine Fotos gefunden |
| Materialien | A | `Res/Data/materials.json` (145 Einträge) | zur Laufzeit gebaut | eigene Werte |
| Shader | A + E | `Res/Shaders` (15 Shader, 3 HLSL) | | eigener HLSL-Code auf URP-Bibliotheken |
| Animationen | A und B | `Art/anim.py`, `anim_combat.py` | `Res/Anims/heroes.bytes`, 112 Clips | Posen als Zahlen, keine Motion-Capture-Daten gefunden |
| Partikel, Explosionen, Rauch, Feuer, Lava | A + E | `R/Kit/Fx.cs`, `FxMore.cs`, `Fx.shader` | zur Laufzeit | Aussehen eigen, Partikelrechnung von Unity |
| Energieeffekte, Schilde | A | `R/Player/Powers*.cs`, `Fx.shader` | zur Laufzeit | programmiert |
| Benutzeroberfläche | A + E | `R/UI/*.cs` | zur Laufzeit aufgebaut | eigener Aufbau auf uGUI |
| Icons | A | `Art/ui/icons.py` | `Res/UI/icons.png` | mit Pillow gezeichnet |
| Gegenstandsbilder, Karte | B + C | `Art/ui/items.py`, `map.py` | `items.png`, `map.jpg` | aus eigenen Modellen gerendert |
| Soundeffekte | B | `Audio/sfx_*.py`, `dsp.py`, `synth.py` | 223 Dateien | synthetisiert, keine Samples gefunden |
| Musik | A und B | `Audio/music.py`, `parts.py`, `synth.py` | 13 Dateien | Noten im Code, synthetische Instrumente |
| Schriften | **F** | Jost, Barlow Condensed | `Res/UI/*.ttf` | unverändert übernommen |

### 3.4 Nicht vollständig belegt (H)

- **MakeHuman-Daten:** Laut `Art/human_data/README.md` stammen sie aus dem PyPI-Paket `anny` 0.6.2 (Ordner `data/mpfb2` und `data/faceunits01`). Das Originalarchiv und eine Prüfsumme liegen nicht im Repository.
- **Schriften:** Lizenztexte liegen bei, Downloadquelle und Version der Dateien sind nicht notiert.
- **Übereinstimmung von Generator und Datei:** Für jede Modellgruppe ist ein Generator vorhanden. Dass er heute genau die ausgelieferte Datei erzeugt, wurde nicht geprüft.

---

## 4. Code- und Systemübersicht, Vergleich mit Unity 6

### 4.1 Aufbau

| Baustein | Ort | Aufgabe |
|---|---|---|
| Regeln ohne Unity | `C/` | Gegenstände, Waffenrechnung, Talente, Missionen, Rätsel, Wirtschaft, Spielstand, Netzkern |
| Spiel | `R/` | alles wird beim Start aus Code aufgebaut, die Szene enthält nur ein Objekt |
| Import | `Unity/Assets/Nexus/Editor/NxmImporter.cs` | liest das eigene Modellformat `.nxm`, erzeugt Netz, Skinning, Detailstufen, Kollision |
| Einrichtung und Build | `Unity/Assets/Nexus/Editor/NexusSetup.cs`, `build.ps1` | erzeugt sieben URP-Profile, Szene, Builds |
| Server | `Server/` | eigener Spielserver mit Testclient |
| Werkzeuge | `Tools/` | Simulation, Codeprüfung, Vorschau, Weltprüfung |

### 4.2 Eigenleistung gegenüber Unity 6

| Bereich | Direkt von Unity | Eigene Leistung | Gäbe es ohne eigene Arbeit nicht |
|---|---|---|---|
| Rendering-Pipeline | URP 17.3, Forward und Forward+, SRP Batcher, STP, FSR | Profile per Code, dynamische Auflösung (`C/FrameGovernor.cs`, `R/Game/AutoQuality.cs`) | Automatik und Profile |
| Beleuchtung | Sonne, Punktlichter, Umgebungslicht, Reflexionssonde | Tageszeiten, sechs Wetterlagen, 13 Ortsstimmungen, Vorrat aus 24 wandernden Lampen | die gesamte Lichtstimmung |
| Schatten | Shadow Maps, Kaskaden, weiche Schatten | Kontaktschatten im Shader, Auswahl der Schattenwerfer | Kontaktschatten |
| Materialien | Material-System, PBR-Grundfunktionen | Verschleiß, Nässe, Pfützen, Aufbau-Effekt, acht animierte Sonderlacke | alle sichtbaren Oberflächen |
| Shader | Shaderbibliothek für BRDF, Licht, Schatten, Umgebungslicht | 2.374 Zeilen eigener HLSL-Code. **Das PBR-Modell ist keine Eigenentwicklung:** `NxPBR` baut `UniversalFragmentPBR` nach und ändert den Sonnenanteil | Haut, Haar, Auge, Stoff, Himmel, Wasser, Fensterräume, Effekte |
| Postprocessing | Bloom, ACES, Farbkorrektur, Vignette, chromatische Aberration, Bewegungsunschärfe, Tiefenschärfe, SSAO, TAA | Steuerung nach Treffern, Tempo, Ort; Lichtstrahlen-Shader | Lichtstrahlen, dynamische Steuerung |
| Physik | PhysX, Rigidbody, CharacterController, Raycasts | Fahrzeugfederung und Lenkung, Trümmer, Funkenabprall | Fahrverhalten |
| Kollisionen | MeshCollider, Boxen | vereinfachte Kollisionskörper aus den Generatoren | alle Kollisionsformen |
| Animationen | nur SkinnedMeshRenderer und Blendshapes | Clipformat, Abspieler, Überblendung, Oberkörper-Ebene, Fuß- und Hand-IK, Schalfeder, Mimik (`R/Kit/Rig.cs`, `Face.cs`) | das ganze Animationssystem |
| Partikelsysteme | `ParticleSystem` | sieben gemeinsame Systeme, 26 Muster in einem Shader, Flächeneffekte, Budgets | alle sichtbaren Effekte |
| Audio | AudioSource, 3D-Klang, Decoder | Stimmenvorrat, Varianten, Musik in zwei Ebenen, alle Klänge | alle Inhalte |
| Terrain | nicht benutzt | eigene Netze | Gelände |
| Navigation | nicht benutzt | eigene Pfade, Deckungspunkte, direkte Steuerung | Bewegung der Gegner und Passanten |
| Benutzeroberflächen | uGUI, Schriftdarstellung | gesamter Aufbau in `R/UI` | alle Bildschirme |
| Kamerasystem | Camera | Verfolgung, Kollision, Rückstoß, Erschütterung, Regie (`R/Player/Cam.cs`) | Kameraverhalten |
| Asset-Verwaltung | Importer, Resources | `.nxm`-Format, Streaming in Abschnitten (`R/World/Streamer.cs`) | Streaming |
| Optimierungen | LODGroup, Sichtkegel-Prüfung, SRP Batcher | Fernmodelle, Vorräte, gedrosselte Passanten, Schattenauswahl | |

**Was die sichtbare Qualität trägt:** Schatten, Bloom, Kantenglättung, Tonwerte und Grundbeleuchtung kommen von Unity. Formen, Oberflächen, Himmel, Wasser, Effekte und Bildaufbau kommen aus eigenen Generatoren und Shadern. Keiner der beiden Teile ergäbe allein das heutige Bild. Eine Prozentangabe wäre geschätzt und fehlt deshalb.

---

## 5. Technische Erklärung der Generatoren

### 5.1 Der gemeinsame Weg

1. Eigener Python-Code berechnet Punkte und Flächen: Umrisse, Drehkörper, Rohre, Profile, Distanzfelder oder Voxel (`Art/nx.py`, `kit.py`, `sdf.py`, `voxkit.py`, `vehicles_lib.py`, `city_lib.py`).
2. Blenders Python-Modul rundet Kanten ab, verschneidet Körper und berechnet gewichtete Normalen.
3. UVs entstehen per Kastenprojektion in Metern, über ein Streifenblatt für Kleinteile oder bei Menschen aus dem MakeHuman-Layout.
4. In die Eckpunktfarben kommen berechnete Umgebungsverdeckung, Kantenabrieb, Zufallswert und Leuchtmaske (`Art/nx.py`, `export`).
5. Das Ergebnis wird als `.nxm` gespeichert. Unity importiert es, Materialien weist das Spiel anhand von Namen zu.

| Frage | Antwort |
|---|---|
| Vertices, Flächen, UVs, Normalen vollständig per Code? | Vertices, Flächen, UVs ja. Normalen durch Blender aus der eigenen Geometrie. Bei Menschen sind Grundnetz und UVs fremd |
| Unity-Primitives? | nein. Das Spiel erzeugt nur kleine Effektflächen und Spielblöcke im Code |
| Aus geometrischen Teilen zusammengesetzt? | ja, der Normalfall bei Waffen, Fahrzeugen, Gebäuden |
| Fertige Modelle importiert? | nur das MakeHuman-Grundnetz |
| Rigging | eigenes Skelett, 50 Knochen. Hautgewichte von MakeHuman umgerechnet, bei Anzugplatten starr je Knochen |
| Zur Laufzeit erzeugt? | Effekte, Spielblöcke, fallende Blöcke, Oberfläche. Alle anderen Modelle sind vorab exportiert |
| Reproduzierbar? | Quellen und feste Zufallswerte sind da, **der Nachweis fehlt**, siehe 5.3 |
| Weitere hochwertige Varianten möglich? | ja, aber unterschiedlich leicht, siehe 5.4 |

### 5.2 Zehn Beispiele

Dreiecke gezählt aus den Modelldateien, Stufe 0 ist die feinste.

**1. Juno und Halcyon** (`Art/cast.py`, `human.py`, `figure.py`, `skin.py`, `hair.py`, `wardrobe.py`, `cloth.py`, `people.py`, `exosuit.py`)
- MakeHuman-Grundnetz mit Reglern für Alter, Statur und Gesicht formen, auf das eigene Skelett setzen, Kopf verfeinern.
- Haut, Augen und Lippen anhand der Oberflächenpositionen bemalen. Haare als Karten auf dem echten Kopf legen.
- Kleidung aus der Körperoberfläche schneiden, in Blender als Stoff fallen lassen, Nähte und Stoffmuster malen.
- Halcyon: Plattenumrisse auf dem Körper zeichnen, als Distanzfeld zu Schalen mit Fasen und Fugen machen, per Marching Cubes in Netze umwandeln, vereinfachen. Jede Platte ist ein eigenes Teil, deshalb funktioniert die Verwandlung.
- Juno: 147.304 / 57.976 Dreiecke, 50 Knochen, 16 Gesichtsformen. Halcyon: 193.008 Dreiecke, 107 Knoten, dazu eine reduzierte Datei mit 50.909.

**2. Waffe „Longshore“** (`Art/weapons.py:292`)
- Seitenumrisse in Millimetern, daraus Platten mit Fasen und Nuten. Schaft mit ausgeschnittenem Daumenloch, Lauf, Zweibein, Verschluss, Magazin, Zielfernrohr aus Drehkörpern und Rohren.
- Bewegliche Teile sind eigene Knoten, dazu Ansatzpunkte für Mündung, Hülsen und Hand. 20.746 Dreiecke.

**3. Colossus** (`Art/vehicles_colossus.py`, Hilfen in `vehicles_lib.py`)
- Weiche Hüllen aus Querschnitten, per Verschneidung ausgeschnittene Luke, Nuten und Vertiefungen, Einlagen aus Metall.
- Arme, Beine, Greifer, rotierende Kanone und Raketenkästen als getrennte Gelenkteile. 107.714 / 21.562 Dreiecke, 67 Knoten.

**4. Mawgrid** (`Art/creatures.py:9`, Verhalten `R/Enemies/Mawgrid.cs`)
- Körper als Voxelfeld mit 35 cm Raster, gefüllt nach mathematischen Körpern. Darauf ein Labyrinthmuster als Relief, Hörner entlang von Pfaden, ein Horn absichtlich gebrochen.
- Boden- und Flugform kommen aus derselben Funktion. 112.310 und 121.774 Dreiecke, kein Skelett. Beine, Hals und Kiefer bewegt Code.

**5. The Postmaster** (`Art/wardrobe.py:1251`, `plates.py:210`, Verhalten `R/Enemies/Postmaster*.cs`)
- MakeHuman-Körper von Aurel Vane, Unteranzug, darüber Brust-, Rücken-, Schulter-, Arm-, Bein- und Helmplatten aus dem Plattenwerkzeug der Exo-Anzüge.
- Dazu Ofenschlitz, Kessel mit zwei Schornsteinen, Siegel und Rockteile mit gemalten Brandkanten. 166.772 / 57.028 Dreiecke. Der Hammer ist ein eigenes Modell, die Bewegungen sind acht `boss_*`-Clips.

**6. Hochhaus „Spindle“** (`Art/city_towers.py:35`)
- Achteckiger Grundriss mit festen Maßen, Sockel, vier Eingänge, drei zurückgesetzte Schaftstufen. `curtain()` setzt Scheiben, Rippen und Brüstungen je Geschoss. Dachgarten auf 160 m, Spitze bis 222 m.
- Dieselbe Funktion läuft dreimal mit weniger Details: 21.181 / 10.549 / 1.103 Dreiecke, Kollision 851. **Individuell gebaut, kein parametrischer Turmgenerator.**

**7. Wohn- und Geschäftshaus `st_07`** (`Art/city_quarter.py:98` `house`, `city_lib.py`)
- Rund 35 Parameter: Maße, Geschosshöhen, Dachart, Balkone, Läden, Erker, Gauben, Material.
- `facade()` teilt Wände in Achsen, `window()` wählt den Fenstertyp, `opening()` baut die Laibung ohne Verschneidung, danach Rahmen, Sims, Balkon, Markise, Dach. 16.616 / 2.924 / 142 Dreiecke. **Parametrischer Generator, 26 Häuser stammen daraus.**

**8. Baum „Plane tree“** (`Art/city_nature.py:15`)
- Rekursiver Stamm mit zwei Astebenen und zufälliger Krümmung, Blätter als Karten mit erzeugter Zweigtextur. Fernstufen lassen Blätter weg und vergrößern den Rest. Wind im Shader. 3.948 / 492 / 68 Dreiecke.

**9. Explosion** (`R/Kit/Fx.cs`, `Explode`): siehe Abschnitt 8.2.

**10. Schildkuppel „Aegis / EMP“** (`R/Player/PowersTech.cs`, `Fx.shader` Modus 17)
- Eine im Code erzeugte Kugel mit Effektshader: Sechseckmuster aus Formeln, heller Rand nach Blickwinkel, laufende Welle beim Treffer, leuchtende Linie an Berührungsstellen mit der Umgebung aus dem Tiefenpuffer.
- Im Spiel nimmt sie Schaden auf und entlädt ihn. Ohne Textur und ohne Effektpaket.

### 5.3 Reproduzierbarkeit

| Befund | Beleg |
|---|---|
| Keine Beschreibung der Python-Umgebung, keine Paketversionen | keine `requirements.txt` oder Ähnliches im Repository |
| Benötigt werden `bpy`, numpy, scipy, shapely, scikit-image, fast_simplification, Pillow, embreex, ffmpeg | Importe in `Art`, `Audio`, `Tools` |
| Auf diesem PC ist im geprüften Python 3.14 davon nur Pillow vorhanden, Blender fehlt | geprüft, nicht installiert |
| Feste Linux-Pfade | `Docs/Contracts.md:8`, `Art/people.py:20`, `Art/exosuit.py:20`, `Art/nx.py:373` |
| Vorschau in zwei Skripten nutzt `os.fork`, das es unter Windows nicht gibt | `Art/exosuit.py`, `Art/people.py` |
| Kein Gesamtskript für alle Modelle, Reihenfolge nur teilweise beschrieben | `Art/` |
| `metro_passage.nxm` wurde lokal direkt gepatcht, der Generator dazu geändert, aber nicht ausgeführt | `be75880`: identische Verdeckungswerte trotz gedrehter Normalen |
| Mögliche Zufallsabweichung bei einem Wandmaterial der Fernstufe | `Art/city_lib.py:456`, Menge aus Zeichenketten |

Fazit zum Zeitpunkt des Audits: Quellen vollständig, Neuerzeugung plausibel, aber nicht bewiesen. Inzwischen wurde sie durchgeführt, siehe [Abschnitt 14.3](#143-neuerzeugung-aller-inhalte).

### 5.4 Wie leicht entstehen neue Varianten?

| Gut nutzbar | Mit Handarbeit | Kaum automatisch |
|---|---|---|
| Stadthäuser (ein Parametersatz), Menschen (Merkmale, Haare, Outfits), Bäume, Felsen, Texturen, Klangvarianten | Waffen und Fahrzeuge aus Bausteinen, Rüstungsplatten, Geschichten-Outfits | neue Türme, Sondergebäude, Bosse, Kampfanimationen |

Eine automatische Qualitätsprüfung für neue Modelle gibt es nicht. Gute Ergebnisse brauchen weiter jemanden, der Bilder ansieht und nachbessert.

---

## 6. Vollständiger Atelier-Katalog

### 6.1 Funktion

| Frage | Befund |
|---|---|
| Eigenentwicklung? | ja, `R/Play/Showroom.cs`, `ShowroomLab.cs`, Oberfläche in `R/UI/Screens.cs`. Keine Unity-Standardfunktion |
| Für Nexus spezifisch? | ja, eng verbunden mit Spielfigur, Kamera, Oberfläche, Spielstand |
| Erfassung der Inhalte | feste Listen in `Showroom.Fill()` |
| Neue Inhalte automatisch? | **nur teilweise:** Waffen und Nahkampf aus dem Katalog, Klänge aus `audio.json`, Animationen aus der Clipdatei, Explosionsarten. Figuren, Kreaturen, Fahrzeuge, Welt und übrige Effekte müssen eingetragen werden |
| Vollständig? | **nein, eine Auswahl**, siehe 6.2 |
| Licht | fünf Stimmungen: Studio, Dusk, Noon, Neon, Silhouette |
| Drehung und Wiedergabe | Drehteller mit Regler, alle 112 Clips an Figuren abspielbar, Effekte einzeln oder als Schleife, Klänge einzeln |
| Weitere Regler | sechs Lackierungen, Sonderlacke (6 von 8 Familien), Aura, Form, Exo-Anzug, Aufbau-Effekt, Energie |
| Qualitätsstufen | alle sieben umschaltbar |
| Direkter Modellvergleich | ja, zwei Modelle nebeneinander, dazu Drahtgitter, Texturraster, feste Detailstufe, Zählung von Dreiecken, Materialien, Knochen |
| Unabhängig testbar? | Animationen, Effekte und Klänge ja. Waffen werden gezeigt, dort aber nicht abgefeuert |
| Eigenständiges Werkzeug? | derzeit nicht. Das Konzept ist übertragbar, der Code müsste vom Spiel gelöst werden |
| Bekannte Schwäche | Ruckler beim Modellwechsel (p99 56,8 ms), Drahtgitter braucht Geometry Shader |

### 6.2 Umfang

| Kategorie | Einträge | Abdeckung |
|---|---|---|
| Characters | 21 | 20 von 26 Figurendateien und die lebende Spielfigur. Es fehlen vier Editorkörper (im Charaktereditor zu sehen) und zwei reduzierte Anzugfassungen |
| Arsenal | 16 | 16 von 16 Waffenmodellen |
| Creatures | 10 | 10 von 18. **Es fehlen Brass Hound, Fold Wraith**, Truhe und fünf Beutestücke |
| Vehicles | 13 | 13 von 13 |
| World | 22 | 22 von 297 Stadtmodellen |
| Effects | 13 | nur ein Teil. Blitz, Frost, Riss, Plasma, Linse, Rauch und Schildkuppel fehlen als eigene Einträge |
| Sound | 154 | alle 236 Dateien, Varianten zusammengefasst |
| **Gesamt** | **249** | der Test hat alle 249 fehlerfrei geöffnet (`Unity/Shots/show/report.txt`) |

### 6.3 Alle Einträge

**Characters (21):** Juno Varr live, Juno courier outfit, HALCYON exosuit, BASALT exosuit, Teo Marsh, Captain Ilse Rook, Aurel Vane, Ondra, CINDERMAIL suit, Syndicate trooper, Syndicate breaker, Syndicate scout, Citizen A bis H, Juno first version (archive).

**Arsenal (16):** Vesper, Lark, Lark Aurelia, Sirocco, Gravel, Longshore, Helix, Arclight, Triad, Tideblade, Twin Fangs, Gavel, Bulwark, Seeker missile, Grenade, Drone turret.

**Creatures (10):** Mawgrid, Mawgrid unfolded, Skitter, Lancer, Kite, Brute, Cinder Warden, Cinder Hornet, Motte, Motte 8-Bit.

**Vehicles (13):** Kestrel, Kestrel Rally, Sprinter kart, Bastion tank, Colossus frame, Sandpiper board, City sedan, City van, City taxi, City bus, Flyer pod, Flyer barge, Skyship.

**World (22):** Tower Sail, Tower Lantern, Tower Arbor, Ziggurat, Courtyard block, Atelier block, Town house, Market hall, Arcade hall, Fountain, Statue, Plane tree, Blossom tree, Ginkgo, Arcade cabinet, Workbench, Kiosk, Market stall, Street lamp, Monorail car, Portal gate, Supply crate.

**Effects (13):** Explosion Fire, Plasma, Pixel, Gold, Void, Landing shockwave, EMP, Daybreak finale, Gravity well, Weapon impacts 1 bis 3, Chain lightning.

**Sound (154)**
- Waffen und Treffer (39): shot_vesper, shot_lark, shot_sirocco, shot_gravel, shot_longshore, shot_helix, charge_arclight, shot_arclight, shot_triad, shot_cannon, shot_gatling, enemy_shot, reload_out, reload_in, reload_rack, dry, weapon_swap, weapon_form, hit_metal, hit_pixel, hit_shield, hit_crit, hit_confirm, kill_confirm, ricochet, casing, swing, swing_heavy, blade_hit, parry, block, hammer_slam, blade_on, blade_loop, shield_throw, shield_catch, boom_small, boom_big, shockwave.
- Fähigkeiten und Anzug (31): dash, shield_up, shield_down, missiles, beam_start, beam_loop, beam_end, emp, gravity_well, time_slow_in, time_slow_out, chain, teleport, heal, ultimate_charge, ultimate_blast, suit_on, suit_off, helmet_close, overdrive_on, ascend_on, ascend_loop, servo, thruster_start, thruster_loop, thruster_boost, wind_loop, sonic_boom, land_heavy, land_soft, cloth.
- Schritte (4): step_stone, step_grass, step_metal, step_suit.
- Fahrzeuge (14): engine_low, engine_mid, engine_high, skid_loop, turbo, horn, door_car, crash, tank_loop, tank_tracks_loop, mech_step, mech_servo_loop, hover_loop, traffic_loop.
- Kreaturen (13): px_spawn, px_step, px_chirp, px_death, boss_roar, boss_step, boss_bite, boss_beam, boss_hurt, boss_death, bot_alert, bot_death, motte_chirp.
- Welt und Spiel (25): portal_open, portal_loop, city_loop, wild_loop, voxel_loop, water_loop, rain_loop, thunder, crate_break, glass_break, chest_open, pickup, pickup_rare, coin, craft, buy, sell, equip, block_place, block_break, checkpoint, race_tick, race_go, platform_pad, ring_boost.
- Oberfläche und Automat (15): ui_move, ui_click, ui_back, ui_open, ui_close, ui_objective, ui_reward, ui_levelup, ui_error, arc_blip, arc_eat, arc_hit, arc_win, arc_lose, arc_level.
- Musik (13): explore_base, explore_top, combat_base, combat_top, boss_base, boss_top, race_loop, arcade_loop, voxel_music, menu_loop, stinger_victory, stinger_anomaly, stinger_suit.

---

## 7. Gameplay-Funktionsmatrix

**Lesehilfe:** „Getestet“ meint den Testbot im echten Windows-Build. Das belegt, dass der Ablauf funktioniert, nicht dass er Spaß macht oder ausgewogen ist. *Bot-Hilfe* bedeutet: unverwundbare Figur, unbegrenzte Energie oder eingespielte Ausrüstung.

| Nr. | System | Status | Testteil und Einschränkung | Datei |
|---|---|---|---|---|
| 1 | Charaktereditor | Implementiert und getestet | `person`. Nur Aussehen | `C/PersonLook.cs`, `R/UI/ScreensPerson.cs` |
| 2 | Charaktervarianten | Implementiert und getestet | `person` | `Art/cast.py`, `R/Kit/Persona.cs` |
| 3 | Verwandlung (4 Formen, 2 Anzüge) | Implementiert und getestet | `opening`, `arms`, `show`, `chapter4` | `R/Player/Hero.cs`, `Suit.cs` |
| 4 | Laufen, Sprint, Rutschen, Schleichen | Implementiert und getestet | `moves` | `R/Player/HeroMotor.cs` |
| 5 | Springen, Doppelsprung | Implementiert und getestet | `moves` | wie oben |
| 6 | Wandlauf (bis 1,5 s), Klettern | Implementiert und getestet | `moves` | wie oben, `HeroMoves.cs` |
| 7 | Greifhaken | Implementiert und getestet | `moves` | `R/Player/HeroMoves.cs` |
| 8 | Flug | Implementiert und getestet | `opening`, `districts` | `R/Player/HeroMotor.cs` |
| 9 | Nahkampf, Parade | Implementiert und getestet | `powers`, `arms`, Bot-Hilfe | `R/Player/Blade.cs` |
| 10 | Fernkampf, Waffen | Implementiert und getestet | `arms`, Bot-Hilfe | `R/Player/Arsenal.cs`, `C/Gunplay.cs` |
| 11 | Vier Startkräfte, Ultimate | Implementiert und getestet | `powers`, `arms` | `R/Player/Powers*.cs` |
| 12 | Elf weitere Kräfte | **Code getestet, für Spieler unerreichbar** | `powers` nur mit eingespielten Talenten | `C/Skills.cs`, `R/UI/Screens.cs:131` |
| 13 | Fahrzeuge (5) | Implementiert und getestet | `arms`, `city`, `chapter2` | `R/Vehicles/Vehicle.cs` |
| 14 | Gegner-KI, Kreaturen | Implementiert und getestet | `modes`, `troops`, `play` | `R/Enemies/Foe.cs`, `Beasts.cs` |
| 15 | Truppen im Verband | Implementiert und getestet | `troops`, teils verwundbar | `R/Enemies/Troops.cs`, `Squad.cs` |
| 16 | Boss Mawgrid | Implementiert, teilweise getestet | `opening`, nur unverwundbar | `R/Enemies/Mawgrid.cs` |
| 17 | Boss Postmeister | Implementiert und getestet | `postmaster`: verwundbarer Bot gewinnt 3 von 3 | `R/Enemies/Postmaster*.cs` |
| 18 | Schleichen | Implementiert, teilweise getestet | `troops`, `chapter3`. Bot wird hinter Wachen gesetzt. Zwei getrennte Systeme | `C/Gunplay.cs`, `R/Story/Troops.cs` |
| 19 | Hauptgeschichte (Akt 1) | Implementiert und getestet | `opening`, `chapter2` bis `6`, `replay`, überwiegend Bot-Hilfe | `C/CampaignScript.cs`, `R/Story/Director.cs` |
| 20 | Nebengeschichten (4) | Implementiert und getestet | `sidequests`, Bot-Hilfe | `R/Story/SideStories.cs` |
| 21 | Quests, Kontrollpunkte, Wiederholung | Implementiert und getestet | `chapter2`, `4`, `6`, `replay` | `C/Campaign.cs` |
| 22 | Entscheidungen (11) | Implementiert und getestet | `replay`. Folgen meist Texte und Platzierungen | `R/Story/CityEvents.cs` |
| 23 | Rätsel (3 Arten) | Implementiert und getestet | `chapter4`, `chapter5` | `C/CampaignPuzzles.cs` |
| 24 | Stadtereignisse (3) | Implementiert und getestet | `sidequests` | `R/Story/CityEvents.cs` |
| 25 | Inventar, Ausrüstung | Implementiert und getestet | `menus` | `R/UI/Screens.cs`, `C/Profile.cs` |
| 26 | Werkbank | Implementiert und getestet | `menus` | wie oben |
| 27 | Fortschritt: Stufen | Implementiert und getestet | `play` | `C/Profile.cs` |
| 28 | Fortschritt: Talente | **9 von 27 nutzbar** | Fehler, Abschnitt 11.1 | `R/UI/Screens.cs:131` |
| 29 | Wirtschaft, Markt | Implementiert und getestet | `menus` | `C/Profile.cs` |
| 30 | NPCs, Passanten | Implementiert, teilweise getestet | `districts` (44 Personen in der Nähe). Kein persönlicher Tagesablauf | `R/World/Crowd.cs` |
| 31 | Verkehr, Boote, Vögel | Visuelle Demonstration | keine eigene Prüfung gefunden, keine Ampellogik | `R/World/Traffic.cs`, `Wildlife.cs` |
| 32 | Interaktionen, Türen, Aufzüge | Implementiert und getestet | `districts` | `R/World/Movers.cs` |
| 33 | Metro | Implementiert, teilweise getestet | `districts`. Ortswechsel mit Überblendung, keine Zugfahrt | `R/World/Movers.cs` |
| 34 | Spielstände | Implementiert, teilweise getestet | Speichern geprüft, Wiederherstellung aus der Sicherung nicht. Ein Spielstandplatz | `R/Game/Game.cs`, `C/Profile.cs` |
| 35 | Mehrspieler, 5 Modi | Implementiert, teilweise getestet | nur Simulation und lokale Prozesse, nie im Windows-Build, nie über ein echtes Netz | `C/Net`, `R/Net`, `Server` |
| 36 | Netzfunktionen: Konten, Freunde, Handel, Auktionen | Implementiert, teilweise getestet | wie oben | wie oben |
| 37 | Koop-Wellenmodus | Implementiert, teilweise getestet | bis 4 Personen, nur online | `C/Net/Modes.cs` |
| 38 | Koop-Kampagne, offene Online-Welt | **Nicht vorhanden** | | |
| 39 | Rennen, Parcours, Arena, Spielautomat | Implementiert und getestet | `play`, Arena mit unverwundbarer Figur | `R/Play` |
| 40 | Blockbau, Kreativinsel | Implementiert und getestet | `play`, `modes` | `R/Play/VoxelZone.cs` |
| 41 | Training | Implementiert und getestet | `modes`. Verspricht alle Kräfte, bietet sie nicht | `R/Play/FreePlay.cs` |
| 42 | Begleiter Motte | Implementiert, teilweise getestet | keine eigene Prüfung gefunden | `R/Player/Pet.cs` |
| 43 | Atelier | Visuelle Demonstration, getestet | `show` | `R/Play/Showroom.cs` |
| 44 | Wetter, Tageszeit | Implementiert und getestet | `look`. Der Mond fehlt, Abschnitt 11.1 | `R/World/Look.cs`, `Air.cs` |
| 45 | Tagebuch, Karte, Einstellungen, Bedienhilfen | Implementiert, teilweise getestet | `menus`, `modes` | `R/UI`, `R/Game/Access.cs` |
| 46 | Controller, Touch, Tastenbelegung | Implementiert, **ungetestet** | kein Gerät | `R/Game/Controls.cs` |
| 47 | Schwierigkeit „Fold“ | **Platzhalter:** Daten vorhanden, im Menü nicht wählbar | Test prüft nur die Freigabe | `R/Story/Director.cs:75`, `R/UI/Screens.cs:64` |

Ebenfalls nicht vorhanden: Schwimmen, steuerbare Fluggeräte, Sprachausgabe, Fotomodus in der Stadt, zerstörbare Gebäude, Akt 2.

### 7.1 Tatsächliche Anzahlen

| Inhalt | Anzahl | Bemerkung |
|---|---|---|
| Spielbare Figuren | 2 | Juno oder eine selbst gestaltete Person, spielerisch gleich |
| Formen, Exo-Anzüge | 4, 2 | |
| Figurenmodelle | 26 Dateien | davon 21 Menschen V2, 1 Archiv, 4 Anzugdateien |
| Sprechende benannte Figuren | 16 | eigene Modelle haben 5 Personen, die übrigen sind umgefärbte Passanten oder Wiederverwendungen |
| Passantenkörper | 8 | |
| Reguläre Gegnerarten | 12 | Skitter, Lancer, Kite, Brute, Warden, Hornet, Brass Hound, Fold Wraith, Trooper, Breacher, Marksman, Engineer |
| Eliteeigenschaften | 5 | Plated, Charged, Mending, Swift, Volatile |
| Bosse | 2 | je drei Phasen |
| Schusswaffen | 9 | darunter eine verbesserte Fassung und eine Waffe mit drei Betriebsarten |
| Nahkampfwaffen | 4 | |
| Fahrbare Fahrzeuge | 5 | Kestrel, Sprinter, Bastion, Colossus, Sandpiper |
| Aktive Kräfte | 15 | **4 im Spiel erreichbar** |
| Weitere Fähigkeiten | 6 | Granate, Zeitlupe, Ultimate, Overdrive, Energieform, Dash |
| Talente | 27 | **9 im Spiel erlernbar** |
| Kapitel, Schritte | 6, 29 | ein Akt |
| Nebengeschichten, Schritte | 4, 14 | |
| Stadtereignisse | 3 | |
| Offline-Aktivitäten | 13 | |
| Online-Modi, Arenen | 5, 3 | |
| Gegenstände | 65 | 29 rein kosmetisch, 5 Trophäen |
| Deutsche Übersetzungen | 1.396 Einträge | Geschichte vollständig. Nach Stichwortabgleich fehlen rund 330 von 1.470 Texten, vor allem Gegenstände, Atelier, Werkbank, Markt |

### 7.2 Welt- und Stadtgenerierung

| Merkmal | Befund (gezählt aus `Res/Data/layout.json` und Modelldateien) |
|---|---|
| Größe | rund 0,94 km² Bodenfläche auf etwa 1,23 × 1,15 km mit Wasser. Fernkulisse und Meer sind nicht begehbar |
| Regionen | 6 Stadtgebiete (Kern, Lanternhill Old Town, Station Quarter, Saltgate, The Works, Observatory Quarter), 2 Landschaften (Tamarind Heights, Sunder Gorge). Getrennte Orte: Undercroft, Metrohalle, Blockterrassen, Atelier |
| Platzierte Objekte | 9.257 aus 277 Modellen |
| Gebäude | rund 860 aus 68 Modellen, jedes im Mittel 12,6-mal |
| Davon parametrische Stadthäuser | 592 aus 26 Entwürfen, dazu 96 Häuser aus 4 Entwürfen |
| Vegetation | 2.088 Bäume aus nur 4 Baummodellen, 2.125 weitere Pflanzen |
| Varianten | Hausparameter, Farbwechsel beim Platzieren (326 Fälle), Drehung und Größe |
| Wege | 78 Pfade: 58 Fußwege, 9 Verkehr, 4 Flieger, 3 Boote, 2 Bahnen, je 1 Rennen und Verfolgung |
| Straßen | Verläufe von Hand als Koordinaten, Flächen und Bordsteine per Code |
| Innenräume | rund 12 Gebäude ohne Ladebildschirm begehbar, etwa 1,4 %. Hinter allen anderen Fenstern liegen nur per Shader vorgetäuschte Zimmer |
| Kollision | eigene vereinfachte Netze für Gebäude, Boden nutzt das sichtbare Netz |
| Detailstufen | bis zu 3 je Modell, 64 Fernmodelle ganzer Blöcke |
| Streaming | ja, Gebäude je nach Stufe bis 210 bis 520 m, hohe Gebäude bis 900 m (`R/World/Streamer.cs`) |
| Verdeckungsprüfung | **nicht vorhanden** |
| Wiederverwendung | Netze und Materialien werden geteilt, SRP Batcher aktiv, keine zusammengefassten Netze |

**Stammen die detaillierten Gebäude vollständig aus eigenen Generatoren?** Ja, nach allem, was das Repository zeigt. Für jedes platzierte Gebäude gibt es projekteigenen Code. Die Einschränkung: Nur die Stadthäuser sind echte parametrische Generatoren. Türme, Hallen und Sondergebäude sind einzeln in Code gebaut, und Blender rechnet Kanten und Normalen.

---

## 8. Grafik, VFX und Animation

### 8.1 Techniken

| Technik | Umsetzung | Herkunft |
|---|---|---|
| PBR | Metall/Glätte-Modell in allen Oberflächenshadern | URP-Funktionen, eigene Anpassung |
| Normalmaps | 28 Materialsätze, Personentexturen | eigene Texturen |
| Reflexionen | eine mitlaufende Reflexionssonde, Bildschirmreflexion nur im Wasser | Unity, Wasser eigen |
| Bloom, SSAO, Tonwerte, Unschärfen | Volume per Code, SSAO ab High | Unity, eigene Werte |
| Nebel, Bodendunst, Wolkenschatten | in den eigenen Shadern | eigen |
| Himmel | Verläufe, Sterne, zwei flache Wolkenschichten, nicht volumetrisch | eigen |
| Transparenz | Glas, Hologramm, Durchblick durch Hindernisse vor der Kamera | eigen |
| Feuer, Rauch | Partikel als Flächen mit berechnetem Muster, keine Flüssigkeitssimulation | Muster eigen, Partikel Unity |
| Lava, glühender Boden | Risse im Brandfleck, siehe 8.2. Keine Lavasimulation | eigen |
| Energiegeschosse | Lichtfläche und Spur, eigene Flugrechnung (`R/Combat/Bolt.cs`) | eigen, Spur Unity |
| Schildkuppeln | Kugel mit Modus 17 | eigen |
| Bodenmarkierungen | Ringe und Flächen knapp über dem Boden, keine projizierten Decals | eigen |
| Flugspuren | TrailRenderer und Flammenkegel (`R/Player/Suit.cs`) | gemischt |
| Zerstörung | bis 90 physikalische Trümmer, Roboter zerfallen in bis zu 7 Teile. Gebäude bleiben ganz | Physik Unity |
| Kamera | Erschütterung aus Rauschen, Sichtfeld nach Tempo, Rückstoß | eigen |

Effektpakete wurden nicht benutzt. Es gibt keine Effektbilder und keine Flipbooks. Alle Muster entstehen in `Fx.shader` aus Rauschfunktionen in 26 Modi.

### 8.2 So entsteht eine große Explosion

`Fx.Explode(pos, r, style)` in `R/Kit/Fx.cs`. `r` ist der Radius in Metern.

1. **Blitz:** Lichtfläche 0,14 s, ein Punktlicht 0,42 s, eine glühende Hülle wächst in 0,30 s auf rund `r`.
2. **Druckwelle:** Eine Kugel verzerrt in 0,38 s das Bild dahinter.
3. **Feuer:** `8 + 2r` große und `5 + r` kleinere Feuerpartikel, 0,45 und 0,75 s. Plasma, Pixel und Void nutzen andere Körper.
4. **Rauch:** `6 + 1,6r` Partikel über 1,9 s, bei großen Explosionen eine zweite aufsteigende Wolke über 3,2 s. Der Shader beleuchtet jede Fläche wie eine Kugel und lässt innen Glut stehen.
5. **Funken:** schnelle Streifen, langsame Glut, Lichtpunkte.
6. **Boden:** Ring, Staub, Steinsplitter und ein Brandfleck mit 14 s Lebensdauer.
7. **Wirkung:** Kameraerschütterung nach Entfernung, Klang nach Größe.

**Die glühende Bodenfläche** ist eine flache, zufällig gedrehte Fläche 3 cm über dem Boden (Modus 15). Rauschen bestimmt den Ruß. Wo der Rauschwert nahe 0,5 liegt, entstehen Risse. Sie leuchten viermal so hell wie die Grundfarbe und verlöschen nach rund 45 % der Zeit, also nach gut 6 Sekunden. Den Lichtschein erzeugt Unitys Bloom. Die Risse beleuchten ihre Umgebung nicht.

### 8.3 Animationen

| Frage | Befund |
|---|---|
| Anzahl | 112 Clips, 5.362 Bilder, 174,9 s, 43 Schleifen. 53 aus `Art/anim.py`, 59 aus `anim_combat.py` |
| Erstellung | Posen als Zahlen in Python, Zwei-Knochen-IK, Kurven und Sinus-Gangzyklen, danach gespeichert |
| Externe Clips, Motion Capture | keine gefunden |
| Skelett | die Clips steuern 28 Knochen, die Figuren haben mit Fingern und Augen 50 |
| Übergänge | Überblendung, angeglichene Schrittphase, getrennter Oberkörper, Einzelaktionen |
| Kampf und Flug | eigene Clips für Kombos, Finisher, Parade, Zauber, Deckung, Schweben, Fliegen, Boost, Sturzflug |
| Mimik | 9 Stimmungen, Blinzeln, Augenbewegung. **Sprechen wählt zufällige Mundformen, keine Lippensynchronisation** |
| Kleidung | in Blender drapiert und eingebacken, im Spiel keine Stoffsimulation. Nur der Schal schwingt |
| Physik | Trümmer ja. Kein Ragdoll, Menschen fallen per Clip |
| IK | Füße mit Hüftabsenkung, linke Hand an der Waffe. Füße richten sich nicht an Schrägen aus |
| Kreaturen | per Code bewegt, ohne Clips |
| Von Unity | nur Skinning und Blendshapes, kein Mecanim |

---

## 9. Performance und Tests

### 9.1 Zwei verschiedene Testwelten

| | Simulation | Echter Unity-Build |
|---|---|---|
| Ort | `Tools/sim` | `NexusAscension.exe -nexus-walk` |
| Technik | echter Spielcode mit nachgebauten Unity-Klassen und vereinfachter Physik | echte Engine, D3D12, echte Bilder |
| Findet | Abstürze, hängende Aufträge, unerreichbare Orte | zusätzlich Physik, Import, Shader, Leistung, Aussehen |
| Lauf | in der CI bei jedem Push, 22 Teile mit Online-Modus | lokal, 21 Teile ohne Online-Modus |
| Stand | letzter CI-Lauf bestanden. Von 34 Läufen: 20 erfolgreich, 12 fehlgeschlagen, 2 abgebrochen | 519 Prüfungen bestanden |

Der CI-Schritt für echte Unity-Builds wurde im geprüften letzten Lauf übersprungen, weil keine Lizenzdaten hinterlegt sind. Die 94 NUnit-Tests sind vorhanden. Die Dokumentation nennt sie bestanden, ein Ergebnisprotokoll liegt nicht vor, und in Unity wurden sie lokal nicht ausgeführt.

### 9.2 Aufbau des Testbots

- **Steuerung:** Der Bot in `R/Dev/Walkthrough*.cs` drückt dieselben virtuellen Tasten wie ein Spieler, zielt über die Kamera und findet Knöpfe über ihre englische Beschriftung.
- **Prüfung:** `Check(Text, Bedingung)` schreibt PASS oder FAIL. Bei Fehlern kommen Position, Form, Auftrag und Gegnerzahl dazu. Jede Unity-Fehlermeldung zählt als Fehler.
- **Bilder und Messung:** Screenshots an festen Stellen, Bildzeiten mit Median, p95 und p99, Zeit von Hauptprozess und Grafikkarte, Speicher.
- **Reproduzierbar:** Jeder Teil startet einzeln mit eigenem Testspielstand. Zufall bleibt teilweise, Einzelergebnisse schwanken.
- **Ablauf:** `build.ps1 -Test` baut, startet alle Teile nacheinander oder mit `-Jobs` parallel. Im Parallelbetrieb gelten die Prüfungen, die Zeiten nicht.
- **Video:** Aufnahme mit ffmpeg über ein nicht versioniertes Hilfsskript außerhalb des Repositorys. Ergebnis: `Unity/Shots/video/nexus_gameplay.mp4`, 91,5 s, ohne Ton. Eine feste Videofunktion im Projekt gibt es nicht.

### 9.3 Die 21 Testteile

| Teil | Prüfungen | Teil | Prüfungen | Teil | Prüfungen |
|---|---|---|---|---|---|
| opening | 13 | arms | 38 | menus | 11 |
| chapter2 | 15 | moves | 27 | show | 7 |
| chapter3 | 15 | powers | 31 | person | 14 |
| chapter4 | 29 | troops | 20 | modes | 30 |
| chapter5 | 9 | postmaster | 3 | look | 55 |
| chapter6 | 13 | city | 4 | sidequests | 55 |
| play | 10 | districts | 41 | replay | 79 |

Summe **519 bestanden, 0 fehlgeschlagen, 0 Fehlermeldungen**.

**Wichtige Einschränkungen**

- **Nicht alle Ergebnisse gelten für den letzten Stand.** Nach der letzten Kamera- und Shaderänderung (`d376ef9`) liefen nur **sechs Teile** erneut: opening, show, look, replay, districts, chapter5. Die übrigen 15 bestanden mit früheren Builds.
- Der letzte vollständige Durchlauf (68,2 Minuten) hatte zwei Fehler, in `troops` und `postmaster`. Ursache waren Schwächen der Tests, nicht des Spiels. Beide Teile bestanden nach der Korrektur.
- `replay` spielt Kapitel ein zweites Mal. 519 sind also nicht 519 verschiedene Eigenschaften.
- Viele Teile nutzen Bot-Hilfe (Abschnitt 7).

### 9.4 Fehler, die die Prüfungen nicht gemeldet haben

Gefunden wurden sie nur durch Ansehen von Screenshots und Video:

| Fehler | Gefunden in |
|---|---|
| pinke Trümmer (fehlendes Material) | Screenshot |
| zu dunkle Räume, unsichtbares Metro-Gewölbe | Screenshots |
| überlappende Ergebnistexte und Markierungen | Screenshots |
| Editorfiguren von hinten und überbelichtet | Screenshots |
| türkises Leuchten einer ausgeblendeten Figur | Screenshot |
| Säule verdeckt Mawgrid im Atelier | Screenshot |
| Kamera steckt im Mawgrid, Kampf kaum sichtbar | Video |

**Warum:** Die Prüfungen fragen Spielzustände ab, nicht das Bild. „Effekt ist sichtbar“ heißt dort nur, dass ein Objekt existiert. Der Audit hat zwei weitere Lücken gezeigt: Die unerreichbaren Talente und der fehlende Mond sind trotz grüner Tests im Spiel.

### 9.5 Gemessene Leistung

Windows 11, GeForce RTX 5060 (8 GB), 12 logische Prozessoren, 1920 × 1080, Ultra, D3D12, ohne V-Sync, ein Lauf je Teil. Werte aus Einzelläufen, Zeiten in Millisekunden.

| Teil | Median | p95 | p99 | Ø FPS | Hauptprozess | Grafikkarte | RAM MiB |
|---|---|---|---|---|---|---|---|
| opening | 9,8 | 17,2 | 20,4 | 98,9 | 7,3 | 4,2 | 616 |
| chapter2 | 7,0 | 16,0 | 20,0 | 121,9 | 5,5 | 3,9 | 584 |
| chapter3 | 7,9 | 18,3 | 21,7 | 107,9 | 7,2 | 3,9 | 580 |
| chapter4 | 3,8 | 5,9 | 9,9 | 244,0 | 3,0 | 2,3 | 586 |
| chapter5 | 8,9 | 16,6 | 21,3 | 107,2 | 7,6 | 3,9 | 601 |
| chapter6 | 9,0 | 15,1 | 18,2 | 107,4 | 7,5 | 3,8 | 592 |
| sidequests | 8,4 | 15,4 | 20,1 | 111,4 | 7,0 | 4,3 | 604 |
| replay | 5,9 | 11,8 | 16,9 | 159,4 | 5,1 | 3,4 | 608 |
| arms | 8,5 | 13,2 | 19,9 | 112,8 | 7,5 | 4,5 | 588 |
| moves | 8,5 | 11,0 | 15,1 | 116,9 | 6,3 | 4,0 | 567 |
| powers | 8,4 | 10,2 | 15,6 | 116,5 | 6,7 | 4,3 | 573 |
| troops | 8,9 | 16,2 | 22,4 | 102,0 | 6,7 | 4,5 | 580 |
| postmaster | 11,8 | 18,3 | 21,8 | 87,7 | 8,7 | 4,1 | 597 |
| city | 4,5 | 10,4 | 14,1 | 183,7 | 3,6 | 2,6 | 576 |
| districts | 6,2 | 14,8 | 19,2 | 139,3 | 5,4 | 3,6 | 566 |
| play | 7,4 | 11,6 | 17,4 | 132,3 | 5,8 | 4,2 | 594 |
| modes | 4,8 | 8,8 | 13,1 | 191,1 | 3,4 | 4,0 | 557 |
| person | 4,3 | 11,4 | 15,8 | 164,3 | 4,3 | 2,9 | 681 |
| show (Atelier) | 4,4 | 7,1 | **56,8** | 182,7 | 3,6 | 3,0 | 600 |
| look (wechselt alle Stufen) | 9,1 | 12,3 | 22,5 | 70,8 | nicht notiert | nicht notiert | nicht notiert |
| menus (Stufe Extreme) | 8,5 | 24,0 | 35,8 | 94,2 | nicht notiert | nicht notiert | nicht notiert |

| Weitere Größe | Wert |
|---|---|
| Begrenzung | Hauptprozessor: In 18 von 19 Teilen mit beiden Werten braucht der Hauptprozess länger als die Grafikkarte |
| Zeichenaufrufe, Dreiecke | Einzelmessung bei 800 × 600, Ultra: 10.513 Aufrufe, 3,32 Mio. Dreiecke |
| Build, ZIP | 1,1 GB, 503 MB |
| Nicht gemessen | belegter Grafikspeicher, Ladezeiten, Zahl aktiver Objekte, Shaderkosten einzeln, Dauerlauf, Temperatur |

**Bewertung:** 60 Bilder je Sekunde hält das Spiel auf diesem PC meistens. In 15 der 21 Teile liegt p99 über 16,7 ms. Die Grafikkarte wartet dabei meist auf den Hauptprozessor. Schwächere Prozessoren sind deshalb das größte Risiko. Figuren mit 109.000 bis 193.000 Dreiecken in der Nahstufe sind für Handys zu schwer.

### 9.6 Die sieben Grafikprofile

Quelle `R/Game/Profiles.cs`.

| Einstellung | Very Low | Low | Medium | High | Ultra | Extreme | Cinematic |
|---|---|---|---|---|---|---|---|
| Megapixel vor Hochskalierung | 0,75 | 1,3 | 2,1 | 3 | 3,7 | 5,6 | voll |
| Hochskalierung | linear | FSR | FSR | STP | STP | STP | STP |
| Kantenglättung | keine | FXAA | SMAA, 2×MSAA | TAA | TAA | TAA | TAA |
| Detailfaktor | 0,55 | 0,7 | 1 | 1,4 | 1,8 | 2,4 | 3,2 |
| Schattenweite in m | 35 | 60 | 110 | 170 | 230 | 300 | 380 |
| Schattenkarte, Kaskaden | 512, 1 | 1024, 1 | 2048, 2 | 2048, 4 | 4096, 4 | 4096, 4 | 8192, 4 |
| SSAO | nein | nein | nein | halb | ja | ja | ja |
| Kontaktschatten, Schritte | 0 | 0 | 0 | 6 | 8 | 11 | 16 |
| Lichtstrahlen, Schritte | 0 | 0 | 0 | 8 | 12 | 18 | 28 |
| Reflexionssonde | keine | keine | 64 | 128 | 128 | 256 | 512 |
| Partikelgrenze | 700 | 1.200 | 2.200 | 3.600 | 5.000 | 7.000 | 9.000 |
| Vegetation | 0,35 | 0,55 | 0,8 | 1 | 1 | 1 | 1 |
| Bewegungs- und Tiefenunschärfe | nein | nein | nein | ja | ja | ja | ja |
| Passanten höchstens | 10 | 10 | 18 | 30 | 44 | 56 | 56 |

Bei 1920 × 1080 rendert das Spiel ab Medium in voller Auflösung. Very Low nutzt 1155 × 650, Low 1520 × 855 (gemessen in `look`). Zwei Schalter wirken weniger als ihr Name sagt: `Lamps` wird für die Stadtlampen ignoriert, und `LampShadows` hat dort keine schattenwerfenden Lampen.

### 9.7 Plattformen

| Plattform | Stand | Ausgangslage |
|---|---|---|
| Windows | **gebaut und getestet** auf einem PC | andere Hardware ungeprüft |
| Linux | theoretisch | Buildfunktion vorhanden, nie ausgeführt. Der Spielcode lief unter Linux nur in der Simulation |
| Steam Deck | theoretisch | hängt an Linux oder Proton. Prozessorlast und Controller sind die offenen Punkte |
| macOS | theoretisch | keine Buildfunktion, benötigt einen Mac. Drahtgitteransicht entfällt |
| Android | theoretisch | Buildfunktion vorhanden, nie gebaut. Größe, Dreiecke und Speicher sprechen gegen einen schnellen Port |
| iOS | theoretisch | keine Buildfunktion |
| Browser | theoretisch | Buildfunktion vorhanden, nie gebaut. Rund 500 MB Daten sind für den Browser kaum geeignet, eigener UDP-Netzcode läuft dort nicht |
| Konsolen | nicht vorbereitet | Entwicklerzugang, Hardware und Zertifizierung nötig |

---

## 10. Externe Abhängigkeiten und Lizenzen

Dies ist eine technische Übersicht, keine Rechtsberatung.

| Bestandteil | Wo | Lizenz | Im Spiel enthalten? | Zu beachten |
|---|---|---|---|---|
| Unity 6000.3.31f1 | Engine | Unity-Bedingungen | ja | Tarifgrenzen vor Verkauf prüfen. Startbild ist aktiv |
| URP 17.3.0, Input System 1.20.2, uGUI 2.0.0 | `Unity/Packages/manifest.json` | Unity-Paketlizenzen | ja | |
| Test Framework 1.6.0 | wie oben | Unity | nur Entwicklung | |
| MakeHuman-Grundnetz und Formen | `Art/human_data` | CC0 1.0, Text liegt bei | abgeleitet ja | keine Namenspflicht |
| Face Units, Mika Suominen | wie oben | CC0 1.0 laut `README.md` | abgeleitet ja | wie oben |
| Jost | `Res/UI` | SIL OFL 1.1 | ja | Lizenztext beilegen, nicht einzeln verkaufen |
| Barlow Condensed | `Res/UI` | SIL OFL 1.1 | ja | wie oben |
| Blender als `bpy` | Generatoren | GPL | nein | betrifft das Werkzeug, nicht die erzeugten Dateien |
| numpy, scipy, shapely, scikit-image, fast_simplification, Pillow, embreex, vulkan | Generatoren, Werkzeuge | im Repository nicht dokumentiert | nein | Versionen und Lizenzen vor Weitergabe der Werkzeuge erfassen |
| ffmpeg | Audio, Video | LGPL oder GPL je nach Build | nein | |

Für das Projekt selbst ist **keine Lizenzdatei** vorhanden.

**Zwei Angaben sollten berichtigt werden**

1. Der Text unter „About“ im Spiel (`R/UI/Screens.cs:87`) sagt, alle Modelle seien für dieses Projekt gemacht. Er verschweigt die MakeHuman-Basis.
2. `README.md` nennt MakeHuman, bezeichnet aber alles Übrige als eigen oder gemeinfrei. Die Schriften sind frei lizenziert, nicht gemeinfrei. Außerdem beschreibt es die drei Kraftwege ohne den Hinweis, dass die meisten Kräfte nicht erreichbar sind.

---

## 11. Bekannte Einschränkungen und ehrliche Bewertung

### 11.1 Im Audit neu gefundene Fehler

Während des Audits nicht behoben, weil Änderungen am Spiel ausgeschlossen waren. Was danach geschah, steht in [Abschnitt 14](#14-nachtrag-stand-version-023).

| Schwere | Fehler | Beleg |
|---|---|---|
| **Hoch** | **18 von 27 Talenten nicht erlernbar.** Der Talentbildschirm zeigt nur die ersten neun Einträge und ist die einzige Stelle, die Talente freischaltet. Auch die vier Kraftplätze lassen sich nirgends belegen. 11 von 15 Kräften sind damit unerreichbar | `R/UI/Screens.cs:131`, `C/Skills.cs:22`, `C/Skills.cs:141` (`Assign` wird nur vom Testbot aufgerufen) |
| Mittel | **Schwierigkeit „Fold“ nicht wählbar**, obwohl sie nach Kapitel 6 freigeschaltet wird | `R/UI/Screens.cs:64`, `R/Story/Director.cs:75` |
| Mittel | Training verspricht alle Kräfte, übernimmt aber nur den Spielstand | `R/Game/Game.cs:58` |
| Niedrig | **Der Mond wird nie gezeichnet.** Der Shader erwartet eine Mondkennung, das Spiel übergibt immer 0 | `R/World/Look.cs:414`, `Res/Shaders/Sky.shader:39` |
| Niedrig | `Lamps` und `LampShadows` in den Profilen ohne volle Wirkung | `R/World/Streamer.cs:307` |
| Niedrig | Zusammengesetzte Texte wie „Level 5 · 2 skill points“ können nie übersetzt werden | `R/UI/Screens.cs:129` |

### 11.2 Antworten auf die Bewertungsfragen

**Größte eigene Leistung:** die durchgehende Produktionskette. Aus Code entstehen Modelle, Texturen, Animationen und Klänge, daraus baut das Spiel eine zusammenhängende Stadt, und ein Bot spielt das Ergebnis im echten Build durch.

**Was schon vorhanden war:** Unity mit URP, PhysX, Partikeln und Skinning, Blender und die Python-Bibliotheken, das MakeHuman-Grundnetz, zwei Schriften. Aus den eigenen früheren Projekten des Repositorys nichts Nachweisbares.

**Vollständig neu programmiert:** Generatoren, Modellformat und Import, Shaderaussehen, Effekte, Animationssystem, Bewegung, Kampf, Gegner, Geschichte, Oberfläche, Streaming, Server und Netzcode, Simulation und Testbot. „Neu“ bedeutet geschrieben für dieses Projekt, nicht neu erfundene Verfahren. Marching Cubes, Distanzfelder oder Zwei-Knochen-IK sind bekannte Methoden.

**Von außen übernommen:** siehe Abschnitt 10. Inhaltlich prägend ist nur MakeHuman.

**Stammen die sichtbaren 3D-Inhalte überwiegend aus eigenem Code?** Ja. Von 434 Modelldateien enthalten 21 einen fremden Körper, 4 Anzugdateien sind an ihn angepasst. 409 Dateien haben keine gefundene fremde Vorlage. Das ist eine Zählung von Dateien, nicht von Bildfläche: Bei Nahaufnahmen von Menschen ist die fremde Basis sehr präsent.

**Wäre das in Godot 4.8 möglich gewesen?** Zum größten Teil. Die Generatoren sind unabhängig von der Engine, und Terrain, Mecanim, NavMesh oder VFX Graph nutzt das Projekt ohnehin nicht. Eigene Shader, Partikel, Skelette, Detailstufen und automatisierte Läufe bietet auch Godot 4. Neu geschrieben werden müssten Shader und Laufzeit. Ob Leistung und Bild gleich wären, wurde nicht getestet.

**Wo Unity hier tatsächlich hilft:** SRP Batcher bei über 10.000 Zeichenaufrufen, Hochskalierung mit STP, ausgereifte PBR- und Schattenfunktionen, fertige Bildeffekte, Buildwege für viele Plattformen. Der letzte Vorteil ist bisher nur für Windows genutzt.

**Technische Schulden**

- sehr lange Zeilen mit vielen Anweisungen, schwer zu lesen und zu prüfen
- keine beschriebene Umgebung für die Generatoren, kein Gesamtskript, ein direkt gepatchtes Modell
- alle Inhalte in `Resources`, kein Entladen, keine nachladbaren Pakete
- keine Verdeckungsprüfung, hohe Zahl an Zeichenaufrufen, Engpass Hauptprozessor
- zwei getrennte Schleichsysteme, uneinheitliche Übersetzungswege
- Tests, die Spielerwege umgehen, indem sie Zustände einspielen

**Noch nicht produktionsreif:** Talentsystem, Online-Modus samt Server und Handel, Übersetzung, Touch und Controller, Leistung auf schwächerer Hardware, Spielbalance, Klang (nie von einem Menschen beurteilt), alle Plattformen außer Windows.

**Abstand zu einem veröffentlichungsfähigen Spiel.** Statt einer Prozentzahl die offenen Schritte:

| Schritt | Stand |
|---|---|
| Alle Systeme für Spieler erreichbar | offen, Fehler bekannt |
| Vollständiger Durchgang durch mehrere Menschen | nie erfolgt |
| Ausgewogene Schwierigkeit | unbekannt. Hinweis: Der einfache Bot gewann alle drei Duelle gegen den Postmeister und fiel dabei nie unter 69 % |
| Gleichmäßige Bildqualität | uneinheitlich. Türme im Zentrum sind deutlich detaillierter als viele Altstadthäuser |
| Leistung auf Zielhardware | ein PC gemessen |
| Deutsche Fassung | Geschichte ja, Menüs unvollständig |
| Sprachausgabe | nicht vorhanden |
| Umfang | ein Akt |
| Rechtliches, Datenschutz für Online | offen |

Eine kleine Windows-Vorabversion ohne Online-Modus ist das realistischste nächste Ziel. Ein marktreifes Spiel ist deutlich weiter entfernt.

**Grenzen der Methode**

- Sehr stark bei harten Oberflächen, Architektur, Varianten und Konsistenz. Schwächer bei Menschen, ausdrucksstarker Animation, organischen Formen und individueller Handschrift.
- Jede neue Kategorie braucht zuerst ein Werkzeug, Einzelstücke sind teuer.
- Automatische Tests ersetzen weder Augen noch Spieler. Das zeigen Abschnitt 9.4 und 11.1.
- Hohe Geschwindigkeit erzeugt viel Code, den noch kein Mensch gründlich geprüft hat.

**Lehren für künftige Spiele**

1. Früh in der echten Engine testen. Hier zeigte sich erst beim ersten Import, dass das Spiel nicht kompilierte.
2. Tests müssen denselben Weg gehen wie Spieler, besonders beim Freischalten.
3. Zu jedem Testlauf gehören Bilder, die jemand ansieht.
4. Umgebung und Gesamtskript der Generatoren gehören von Anfang an ins Repository.
5. Herkunft und Lizenz bei jedem fremden Teil sofort notieren, auch im Spiel selbst.
6. Erst weniger Systeme fertigstellen, dann erweitern.

---

## 12. Übertragbarkeit auf Loot Launch, Destroy All und Abyssal

Die drei Projekte wurden nicht geöffnet und nicht verändert. Die Einschätzung stützt sich nur auf die Eigenschaften des Nexus-Codes. Ob Stil und Datenformate passen, muss dort geprüft werden.

| Baustein | Direkt nutzbar | Methode übertragbar | Für Godot neu zu schreiben |
|---|---|---|---|
| Modellgeneratoren (`nx.py`, `kit.py`, `sdf.py`, `voxkit.py`) | ja, Python und Blender | | Ausgabe als glTF statt `.nxm`, oder ein `.nxm`-Import |
| Charaktererzeugung | ja, einschließlich CC0-Basis | | Import von Skelett und Gesichtsformen |
| Rüstungen | ja | | |
| Waffen | ja | | Ansatzpunkte verknüpfen |
| Gebäude | ja | | Platzierung, Streaming |
| Texturen | ja, fertige PNG-Sätze | | Kanäle der `_M`-Texturen zuordnen |
| Klänge und Musik | ja, fertige OGG-Dateien und Generatoren | | Musiksteuerung |
| Materialsystem | Werte aus `materials.json` | benannte Materialbibliothek | Shader in Godots Shadersprache |
| Animationen | Generatoren und Clipdaten | | Umwandlung in Godot-Animationen oder eigener Abspieler |
| Effekte | | Aufbau in Schichten, Budgets, Rauschformeln | Partikel und Shader |
| Atelier | | ja, Konzept und Funktionsliste | Szene und Oberfläche |
| Automatische Spieltests | | ja: virtuelle Eingabe, benannte Prüfungen, Bericht | Bot je Spiel. Eine nachgebaute Engine ist unnötig, da Godot ohne Fenster laufen kann |
| Visuelle Kontrolle | | ja: feste Kamerapunkte, Bilder ansehen, Vorher/Nachher | Aufnahmecode |
| Screenshot- und Videowerkzeuge | ffmpeg-Ablauf | ja | Aufnahme über Godot |
| Leistungsmessung | | ja: Median, p95, p99, getrennt nach Prozessor und Grafikkarte | Messpunkte |
| Regeln in `C/` | C#-Dateien ohne Unity-Bezug, falls ein Projekt Godot mit .NET nutzt | sonst als Vorlage | bei GDScript neu |

Reihenfolge mit dem besten Verhältnis von Nutzen zu Aufwand: zuerst Generatorumgebung festschreiben und glTF-Ausgabe ergänzen, dann Testbot mit Bericht, danach ein kleines Atelier, zuletzt Shader und Effekte.

---

## 13. Dateipfade und Belege

| Thema | Beleg |
|---|---|
| Git-Bereich | `839abe9` bis `d376ef9`. Erster Inhalt `a6ac5c7`, letzter Cloud-Commit `5e7398d`, erster Unity-Lauf `65e0bc2` |
| Aufteilung der Arbeit | `Docs/V2.md`, `Docs/Contracts.md` |
| Archiv V1 | `Docs/v1/README.md`, `Docs/v1/manifest.sha256`, Commit `84736d1` |
| Fremde Körperdaten | `Art/human_data/README.md`, `LICENSE.md`, `makehuman_cc0.npz`, `Art/human_pack.py` |
| Schriftlizenzen | `Res/UI/OFL-jost.txt`, `OFL-barlow-condensed.txt` |
| Modellformat | `Art/nx.py` (`export`), `Tools/nxm.py`, `Unity/Assets/Nexus/Editor/NxmImporter.cs` |
| Figuren | `Art/people.py`, `cast.py`, `human.py`, `figure.py`, `wardrobe.py`, `cloth.py`, `hair.py`, `skin.py`, `exosuit.py`, `plates.py` |
| Waffen, Fahrzeuge, Kreaturen | `Art/weapons.py`, `vehicles_*.py`, `creatures*.py` |
| Stadt | `Art/city_*.py`, `Res/Data/layout.json`, `R/World/World.cs`, `Streamer.cs` |
| Texturen, Materialien | `Art/textures.py`, `city_mats.py`, `Res/Data/materials.json` |
| Klang | `Audio/build.py`, `dsp.py`, `synth.py`, `music.py`, `sfx_*.py`, `Res/Audio/audio.json` |
| Animation | `Art/anim.py`, `anim_combat.py`, `Res/Anims/heroes.bytes`, `R/Kit/Rig.cs`, `Face.cs` |
| Shader, Effekte | `Res/Shaders`, `R/Kit/Fx.cs`, `FxMore.cs` |
| Grafikprofile | `R/Game/Profiles.cs`, `Unity/Assets/Nexus/Editor/NexusSetup.cs`, `Unity/Assets/Nexus/Generated` |
| Atelier | `R/Play/Showroom.cs`, `ShowroomLab.cs`, `R/UI/Screens.cs` |
| Tests | `R/Dev/Walkthrough*.cs`, `Unity/Assets/Nexus/Tests`, `Tools/sim`, `Server/test.py`, `build.ps1`, `.github/workflows/nexus-unity.yml` |
| Testergebnisse | `Unity/Shots/<Teil>/report.txt` und Screenshots, lokal, nicht versioniert |
| Pakete | `Unity/Packages/manifest.json` |

### 13.1 Berechnungsgrundlagen

| Zahl | Rechenweg |
|---|---|
| 499,41 MB, Kategorien | Dateigrößen unter `Res/` ohne `.meta`, zugeordnet nach Ordner und Dateinamen, 1 MB = 1.048.576 Byte |
| 58,5 % und 41,5 % | 292,2 und 207,1 geteilt durch 499,4. Zur zweiten Gruppe zählen Menschen V2, Personentexturen und Exo-Anzüge |
| Dreiecke | Indexzahl geteilt durch 3 je Detailstufe aus den `.nxm`-Dateien, ohne Kollisionsnetze |
| Quellzeilen | Zeilen der Dateien im Arbeitsverzeichnis, zweite Spalte ohne Leerzeilen |
| 6,0 Stunden | Summe aller Abstände aufeinanderfolgender Commits, die höchstens eine Stunde betragen |
| 0 übernommene Dateien | Schnittmenge der Git-Blob-Hashes vor `839abe9` und in `project-nexus` bei `d376ef9` |
| Texte ohne Übersetzung | Abgleich von Texten aus dem Code mit `Res/Data/loc/de_*.json`. Näherung, einzelne Wörter wurden nicht gezählt |
| 12,6 Wiederholungen je Gebäudemodell | rund 860 platzierte Gebäude geteilt durch 68 Modelle |

### 13.2 Offen geblieben

- ob eine Neuerzeugung die ausgelieferten Dateien ergibt
- genaue Arbeitszeit und Zahl der Subagenten in der Cloud-Phase
- Ergebnisprotokolle der 94 Unit-Tests und von `Server/test.py`
- Grafikspeicher, Ladezeiten, Zahl aktiver Objekte
- Verhalten auf jeder Hardware außer dem Test-PC
- Eindruck auf menschliche Spieler

---

## 14. Nachtrag, Stand Version 0.2.3

Stand 23. Dezember 2026. Die Abschnitte 1 bis 13 beschreiben weiterhin den geprüften Stand `d376ef9`. Dieser Abschnitt sagt, was sich seither geändert hat.

### 14.1 Fehler aus Abschnitt 11.1

| Fehler | Stand | Nachweis |
|---|---|---|
| Talente und Kräfte unerreichbar | behoben. Vier Seiten zeigen alle 27 Talente, alle 15 Kräfte lassen sich auf die vier Plätze legen | Testteil „powers“ lernt und belegt alles mit echten Klicks |
| „Fold“ nicht wählbar | behoben. Erscheint nach Kapitel 6, das Spiel weist darauf hin | „chapter6“, „menus“ |
| Training ohne alle Kräfte | behoben | „modes“ |
| Mond fehlt | behoben | „look“, Screenshots `moon_*` |
| „Level 5 · 2 skill points“ nicht übersetzbar | behoben. Andere zusammengesetzte Texte können noch betroffen sein | `R/UI/ScreensSkills.cs` |
| `Lamps` und `LampShadows` ohne volle Wirkung | **offen** | |

### 14.2 Weitere behobene Fehler

| Fehler | Ursache und Lösung |
|---|---|
| Schwarze Plattformen in Kapitel 4, ebenso Böden in Zoll, Metro und Bahnhof | Große Flächen bekamen beim Export volle Eckenschatten. Der Import korrigiert das, die Modelldateien blieben unverändert. Ein Unit-Test prüft alle Modelle |
| Angaben im Menü „About“ | nennt jetzt MakeHuman, Mika Suominen, beide Schriften und die Werkzeuge |
| Zeilen im Ergebnisbildschirm liefen ineinander | lange Antworten stehen kleiner. Jedes Kapitel prüft den Abstand |
| Fehlermeldung, wenn ein Schildträger ohne Schild rammt | Zugriff auf den schon entfernten Schild. Fiel erst im Abschlusslauf auf, steckte aber schon im geprüften Stand. Der neue Test löste den Fehler vor der Korrektur aus und läuft danach sauber |

### 14.3 Neuerzeugung aller Inhalte

In einem getrennten Ordner wurden 1.262 Dateien neu erzeugt und verglichen: 625 bitgleich, 274 mit gleichem Inhalt, 349 gleichwertig, 11 abweichend. 3 Dateien erzeugt kein Skript mehr. Damit sind 98,9 % reproduzierbar. Messregeln, Abweichungen und Einrichtung stehen in [PRODUCTION_PIPELINE.md](PRODUCTION_PIPELINE.md). Dort steht auch, dass 84 Stadtmodelle aus älteren Ständen der Skripte stammen.

Die Punkte aus Abschnitt 5.3 zu Paketversionen, Linux-Pfaden, `os.fork` und Gesamtskript sind erledigt. Welche Paketversionen ursprünglich benutzt wurden, bleibt unbekannt.

Von den ausgelieferten Inhalten unter `Resources` wurde nur die Übersetzungsdatei `de_core.json` ergänzt.

### 14.4 Abschlussprüfung

| Prüfung | Ergebnis |
|---|---|
| Unit-Tests in Unity | 101 von 101 bestanden |
| 21 Testteile auf demselben Windows-Build 0.2.3 | 572 Prüfungen bestanden, 0 fehlgeschlagen, 0 Fehlermeldungen |
| Build vor und nach dem Lauf | Prüfsummen gleich |
| Bildzeiten, einzeln gemessen | im Rahmen der üblichen Schwankung wie vorher, siehe README |
| Screenshots | Übersichten aller Teile durchgesehen, die geänderten Stellen in Version 0.2.3 noch einmal |

Vorher waren es 519 Prüfungen. Zwei frühere Abschlussläufe wurden verworfen, weil danach noch Fehler behoben wurden.

### 14.5 Weiterhin offen

- Das Bild `UI/items.png` zeigt im Inventar noch die Anzüge der Version 1. Eine aktuelle Fassung lässt sich erzeugen, das Original blieb unangetastet.
- Drei ungenutzte Bilder `juno_shirt_*` liegen noch im Projekt.
- Einige senkrechte Flächen sind sehr dunkel.
- Deutsch ist weiter unvollständig.
- Die Ausgabe als glTF wurde in Blender geprüft, nicht in Godot. Animationen gibt sie noch nicht aus.
- Kein Mensch hat das Spiel ganz durchgespielt oder die Klänge beurteilt.
