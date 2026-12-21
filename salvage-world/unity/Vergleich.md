# Prüfbericht zum Engine-Vergleich

**Eine Rangfolge ist derzeit nicht belastbar.** Nur für Godot liegen Laufprotokolle von Salvage World vor. Die neue Unity-Fassung wurde auf C#- und Datenebene geprüft. Der verfügbare Unreal-Code behandelt ein anderes Spiel.

## Quellen und Abgrenzung

- [Godot-Stand d52a47f](https://github.com/Broosskyy/Marketing-Studio/tree/d52a47fa7cf6d2b2f601227500b6929fbe5adacf/salvage-world) ist die Grundlage für den neuen Branch. Gelesen wurden unter anderem main.gd, actors/scout.gd, actors/drone.gd, actors/rig.gd, world/salvage.tres, die Testroute und benchmark.gd. Die [dritte Messrunde](../benchmarks/godot/Runde-3.md) nennt b3c6f3b als geprüften Spielcode.
- Unter den 46 untersuchten Branches von Marketing-Studio fand sich eine Unreal-Projektdatei. [Destroy All · Port Azure, d0937f7](https://github.com/Broosskyy/Marketing-Studio/tree/d0937f7bb11a90eb35fd0f70dfd3042ac60ff31f/casual-games/destroy-all-ue5) zielt auf UE 5.5. Port.cpp, City.h und der Entwicklungsbericht betreffen einen Mech und Stadtzerstörung. Die dortige APK verpackt den Browser-Client als WebView. Die vorhandenen Bilder stammen aus Chromium. Der Bericht bestätigt, dass das native Modul ungeprüft ist. Die Suche in den PR-Titeln und Tags ergab keine zusätzliche Salvage-World-Fassung.
- Unity liegt eigenständig unter salvage-world/unity. Kein anderer Projektordner wurde geändert. Die vorhandenen Schriften und die Warentabelle wurden übernommen. Die Geometrie wurde neu entwickelt.

## Was tatsächlich geprüft wurde

| Bereich | Ergebnis |
|---|---|
| Regelcode | .NET 8.0.428, 134 bestandene Assertions. Enthalten sind Kapazität, Tragelimits, Abbruch und Abschluss der Sicherung, Lager, Verkauf, Schaden, Fähigkeiten und Abklingzeiten. |
| C#-API | Roslyn mit C# 9 und .NET Standard 2.1, Kompilierung des Spielcodes gegen Linux-Player-Referenzen sowie des Spiel- und Editorcodes gegen Editor-Referenzen von 6000.3.31f1. Input System 1.14.2 aus dem Unity-Paket als lokale Referenz kompiliert, ohne die interne InputForUI-Anbindung. Das prüft C#-Signaturen. Unity-Import, Pipeline-Erzeugung, Shader-Varianten und IL2CPP sind offen. |
| Projektdateien | 51 eindeutige Asset-GUIDs einschließlich Zuordnung von Build-Szene und Startskript. 26 Meshes, 49.848 Dreiecke im gesamten Katalog einschließlich LOD-Varianten. Positionen, Dateilängen, Indizes und Dreiecksflächen geprüft. Alle elf Namen und Preise stimmen mit Godot überein. |
| Modellprobe | [Pilotin und Ausrüstung](Proof/Pilotin-Blender.png) und [Gebäude](Proof/Dorf-Blender.png) mit Blender 4.3.2 aus denselben Mesh-Dateien gerendert. Keine Unity-Aufnahmen. |
| Hosting | Vier echte lokale HTTP-Antworten mit Testdaten für WASM, Daten, Framework und Loader. MIME-Typen und Gzip geprüft. Kein Unity-WebGL-Start und kein Android-Browsertest. |
| Unity-Player | Keine Ingame-Bilder, kein Build, kein Geräte- oder Controller-Test, keine FPS, Framezeiten, Speicher-, Ladezeit- oder Größenmessung. |

Beim Start standen auf dem Cloud-Rechner 7,5 GiB frei. Kein Unity Hub, aktivierter Editor, WebGL-Modul oder Android Build Support war vorhanden. Es gab eine Java-21-Laufzeit ohne javac, kein Android SDK, NDK oder adb. Der [Unity-Katalog](https://services.api.unity.com/unity/editor/release/v1/releases?limit=1&platform=LINUX&version=6000.3) nannte für Linux 6000.3.31f1, Revision 52445af23368, als installierte Größe 8.423.792.640 Byte für den Editor, 5.845.196.800 Byte für WebGL und 4.253.835.674 Byte für Android. Zusammen sind das rund 17,25 GiB vor Projektcache und zusätzlichen Tools. Das sind Installationsgrößen. Aus dem offiziellen Archiv wurden die Referenzen und Teile der Paketquellen separat ausgelesen. Unity Personal erfordert bei entsprechender Berechtigung die [Aktivierung über Unity Hub](https://docs.unity3d.com/6000.0/Documentation/Manual/LicenseActivationMethods.html). Es stand kein aktivierter Build-Rechner bereit. Kein kostenpflichtiger Dienst wurde gestartet.

## Vorhandene Messdaten von Godot

Die Werte sind aus den 18 bereits vorhandenen JSON-Dateien unter [linux-headless](../benchmarks/godot/linux-headless) als Mediane dreier Läufe je Fall nachgerechnet. Godot 4.8, High, Debian 13, AMD EPYC 9V74, drei sichtbare CPUs, Kontingent von zwei Kernen, 8 GiB. Headless ohne gerenderte Bilder, 301 Intervalle, fester Simulationsschritt 1/60 s. Die Startzeit endet beim Szenenaufbau.

| Last | Anzahl | Mittleres Intervall in ms | P99 in ms | Max. RSS in MiB | Aufbau in ms |
|---|---:|---:|---:|---:|---:|
| Drohnen | 10 | 1,30 | 5,25 | 166,5 | 1300 |
| Drohnen | 50 | 3,68 | 12,65 | 169,3 | 1805 |
| Drohnen | 100 | 7,50 | 17,67 | 172,6 | 1113 |
| Kisten | 10 | 0,72 | 2,46 | 166,3 | 1117 |
| Kisten | 50 | 0,95 | 3,04 | 168,0 | 1447 |
| Kisten | 100 | 2,44 | 7,84 | 169,2 | 1301 |

Der vorhandene Bericht nennt für die Windows-EXE 104.756.592 Byte und für das ZIP 37.759.657 Byte. Die Godot-Aufnahmen entstanden mit Software-Vulkan unter Linux. Die CPU-Intervalle ergeben keine Grafik-FPS. Für Unreal und Unity fehlen vergleichbare Messdaten.

## Spielregeln und technische Einordnung

| Kriterium | Godot | Unity-Implementierung | Unreal-Fund |
|---|---|---|---|
| Kern | Hafen, Fundstücke, Kern, Extraktion, Handel | Gleiche Preise, zwölf Plätze, 1,6 s halten, Verlust bei Niederlage. Zwei zusätzliche Innenraumfunde und zerlegbare Kisten | Mech, Kettenreaktionen und Upgrades. Abweichender Spielablauf |
| Kampf | Fern- und Nahdrohnen, Schuss, Klinge, Impuls, Reparatur | Mechanische Wespen und Krabben, Karabiner und Haken. 24 bzw. 42 Schaden, Impuls 28, Reparatur 45. Einfachere lokale Hindernissteuerung | Puls, Raketen, Prisma und Spezialfähigkeiten |
| Charakter und Animation | Skriptgesteuertes Rig | Mehrteilige Pilotin, Kleidung, Kompass, Werkzeug und Brille. Gelenkrotationen für Schritt, Sprung, Fall, Landung, Greifen und Angriff. Kein geskinntes Animator-Rig mit Blend Trees | Mech mit Panzerplatten |
| Welt und Beleuchtung | Forward+, Jolt, prozedurales Delta mit Stadt und Hafen | 240 × 240 m Gelände einschließlich Küste, sechs Häuser aus drei Entwürfen, offene Innenräume, Windpumpe, Obsthaine, bewegtes Wasser, Nebel, Tageslauf und Regen. Materialfarben pro Vertex, prozedurale Pinselstruktur, Glanzmodell und Wolken | Instanzierte Stadt, Richtungslicht und SkyLight im Quellcode |
| Pipeline und Aufwand | Kleine Skript- und Mesh-Bibliothek, dokumentierter Windows-Export | Eigener Geometrie-Generator, binäre Meshes, Laufzeitaufbau, URP- und Plattformkonfiguration. Größerer Integrationsaufwand beim ersten Import zu erwarten | C++-Modul und separate Browser-Pipeline. Zusätzliche Pflege für zwei Renderer zu erwarten |
| Plattformen | Windows-Teststand. Web und Android benötigen eigene Exporte und passende Render-Einstellungen | WebGL mit Gzip, Android IL2CPP ARM64 im Querformat und Linux als Buildziele eingerichtet. Geräteverträglichkeit offen | UE 5.5 hat keinen regulären WebGL-Export. Ein nativer Android-Build müsste separat paketiert werden |
| Skalierung | Vier Profile, LOD und Dichte | Drei URP-Profile, LOD-Gruppen, Instancing-fähige Materialien, SRP Batcher, asynchrones Laden der Modelle | Instanzierte Meshes im Code. Keine Vergleichswerte |
| Multiplayer | Einzelspieler. Godot stellt Netzwerk-APIs bereit | Einzelspieler. Sitzungslogik ist getrennt, serverseitige Autorität, Replikation und Latenzausgleich fehlen | Unreal bietet Replikation, hier ohne Nachweis eines Netzwerktests |

Die Aussagen zu Entwicklungsaufwand, Portierung und Multiplayer sind technische Einschätzungen. Ein fairer Zeitvergleich erfordert identische Aufgaben und eine gemeinsame Erfassung einschließlich Import- und Korrekturzeit. Keine der Fassungen belegt skalierbare Mehrspielerleistung.

## Noch ausstehende Abnahme

| Unity-Profil | Startziel | Render-Skalierung | MSAA | Schatten | Wiesenanteil |
|---|---|---:|---:|---|---:|
| Low | WebGL | 78 % | aus | aus | etwa 1/3 |
| Medium | Android | 94 % | 2× | weich, 46 m | etwa 1/2 |
| High | Desktop | 100 % | 4× | weich, 88 m | vollständig |

Alle drei Profile verwenden dieselben Figuren und Gebäude. Die Materialtechnik verwendet eigenes HLSL. Handgemalte Textursets, ein eigener Postprocessing-Stack, gebackene Verdeckung und die gestalterische Endabnahme stehen aus. Die kleine dynamische Region verwendet MeshCollider und asynchrone Resources. Terrain, Addressables und Shader Graph wurden nicht eingesetzt. Die Tragelast folgt der Figur mit Kollisionsabfrage. Das freie Starrkörperverhalten des Godot-Kerns und das automatische Überklettern von Kisten fehlen.

Für eine Messrunde zuerst die Laufroute und den Kerntransport im echten Player prüfen. Dann pro Gerät und Profil bei gleicher Auflösung, Kameraposition, Bildbegrenzung und ohne VSync drei Durchgänge ausführen. Tools/measure.sh fordert 1920 × 1080 an und legt pro Aufruf ein eigenes Verzeichnis an. Die Unity-Lastfälle spiegeln die Z-Achse der Godot-Aufstellung, nutzen ein festes Sichtfeld von 62 Grad und 10, 50 oder 100 Akteure. Hinterlegt sind ein Physikschritt von 1/60 s, sechs Sekunden Vorlauf und 30 Sekunden Bildintervalle pro Szene. Gegner-Kollision, Wegfindung, Gelände und Geometrie unterscheiden sich. Für Aussagen über reine Engine-Kosten wäre zusätzlich eine identische Kontrollszene nötig.

Der Bericht speichert Rohintervalle, P99, mittlere FPS, 1%-Low als Kehrwert des mittleren langsamsten Prozents und unter Linux das höchste abgetastete Prozess-RSS. Unity reservierter Speicher wird getrennt ausgewiesen. Im Headless-Modus markiert −1 fehlende Grafik-FPS. Der Startzähler endet beim Aufbau. Für Browser und Mobilgerät separat Download, Zeit zum ersten steuerbaren Bild, Speicher, Erwärmung und Eingabelatenz erfassen. Erst die Ingame-Aufnahmen aus diesen Läufen erlauben einen visuellen Vergleich.
