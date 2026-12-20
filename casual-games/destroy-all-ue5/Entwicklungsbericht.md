# DESTROY ALL · Port Azure
Prototyp 0.1 · Einzelspieler · Zielversion Unreal Engine 5.5

## Spielen
Die Datei **DESTROY ALL.html** herunterladen und in einem aktuellen Desktop-Browser mit WebGL 2 und WebAssembly öffnen. Alle benötigten Dateien sind eingebettet. Keine Verbindung zu einem Server erforderlich. Wenn der Browser lokale HTML-Dateien sperrt, das Verzeichnis mit `python3 -m http.server 8765 --bind 127.0.0.1` lokal bereitstellen und im Browser `http://127.0.0.1:8765/DESTROY%20ALL.html` aufrufen.

| Eingabe | Funktion |
|---|---|
| WASD und Maus | Laufen und unabhängig zielen |
| Linke Maustaste | Dauerfeuer |
| 1 / 2 | Pulskanone / Raketen ab Stufe 2 |
| Leertaste / Q | Rammen / Druckwelle |
| E | 12 Splitter für Reparatur und dauerhaft mehr Schaden sowie Tempo im laufenden Einsatz |
| P | Pause und Fortsetzen |
| Enter | Beginnen oder nach Sieg bzw. Niederlage neu starten |

**Einstiegstipp**: Vom Startpunkt auf die roten Fässer links neben der gelben Limousine feuern. Explosionen greifen auf Fahrzeuge, Fassaden und Reaktoren über. Für eine Zehnerkette gibt es einmalig 40 Schildpunkte und 60 XP. Der türkisfarbene Ring zeigt den Schild. Splitter werden im Umkreis von sieben Metern angezogen. Ein Stufenaufstieg repariert den Mech und erhöht acht Sekunden lang die Feuerrate.

## Umsetzung
Die 102 Meter breite Insel hat 16 Blöcke mit Geschäften, Parkflächen, Fahrzeugen und drei Reaktoren. Der Mech kann Straßen folgen oder Gebäude abtragen, um direkte Wege zu öffnen. Drohnen verfolgen ihn, Zivilisten fliehen und nach 26 Sekunden kommt die erste Verstärkung. Der letzte Reaktor ruft den Wächter. Eine Mission mit zwei Phasen, eine Ketten-Challenge und fünf Upgrade-Stufen sind enthalten. Fortschritt gilt pro Einsatz.

Der Spielkern in `Source/DestroyAll/City.h` verarbeitet Eingaben, Kollisionen, Beschuss, Beute und Zustandswechsel. Eine eigene vereinfachte Physik berechnet Flugbahnen, Schwerkraft, Rückprall und zeitversetzte Explosionen. Gebäude verlieren Stockwerke. Es gibt keine Chaos-Fraktur, keine Trümmerstapel, keine begehbaren Innenräume und keinen fließenden Fahrzeugverkehr. Straßen, Hafenkräne und Untergrund bleiben intakt.

Die Modelle entstehen aus prozedural angeordneten, farbigen Bauteilen. Die HTML-Version nutzt Three.js r160 (MIT, Lizenz in Test/LICENSE), Web Audio und den zu WebAssembly übersetzten C++-Kern. Unreal nutzt instanzierte Engine-Meshes, dynamische Materialien, Licht, eine erhöhte Kamera, Canvas-HUD und synthetisierte PCM-Effekte. Die Darstellung unterscheidet sich, insbesondere bei den abgerundeten Formen und dem Menü. Keine gekauften Inhalte oder externen KI-Generatoren.

## Unreal starten
Auf einem Rechner mit UE 5.5 und C++-Toolchain für Unreal die Projektdateien für `DestroyAll.uproject` generieren, das Ziel `DestroyAllEditor` in Development Editor kompilieren, das Projekt öffnen und **Play** starten. Das Projekt verwendet die Engine-Map Entry. Die Stadt wird erst zur Laufzeit erstellt, weshalb Content leer ist. Im UE-Menü mit Enter starten, P pausiert und O öffnet die Optionen. Pfeiltasten ändern Lautstärke und Kameraabstand.

**Prüfgrenze**: In der Arbeitsumgebung fehlten UnrealEditor, UnrealBuildTool und das ursprüngliche Projekt. Das UE-Modul konnte weder kompiliert noch gestartet oder paketiert werden. Insbesondere Engine-API, Farbparameter, Belichtung, Ton und Performance sind dort ungeprüft. Der spielbare Teststand und alle Screenshots stammen aus Chromium. Das Ausgangsprojekt wurde nicht verändert. Keine Veröffentlichung.

## Tests und Ausbau
- Chromium mit 1366 × 768. Die lokale Dateinavigation war gesperrt, daher wurde der Inhalt der HTML-Datei direkt in eine Testseite geladen. Start, Mausfeuer, Impuls, Pause, Optionen und Neustart wurden automatisiert ausgeführt. Bilder unter Screenshots. Klangqualität nicht akustisch beurteilt.
- `node Test/run.js` spielt einen vollständigen Lauf mit festen Eingaben im WebAssembly-Kern. Zusätzlich im Browser ausgeführt. Sieg bei 3 Reaktoren, 61 zerstörten Objekten, 6 Gegnern inklusive Wächter und Stufe 7. Der optimierte Lauf dauert rund 20 Simulationssekunden. Kein Langzeit-Balancing.
- `g++ -std=c++20 -O1 -fsanitize=address,undefined Test/check.cpp -o checkcore && ./checkcore` prüft unter anderem Niederlage, Neustart und 90.000 Simulationsschritte. In der Cloud war LeakSanitizer wegen ptrace deaktiviert. Ein Fehler beim erneuten Erzeugen des Wächters und eine Sichtbehinderung im Hauptmenü wurden behoben.
- Zum Neubau der HTML-Datei mit Zig 0.13 und Python 3 im Suchpfad `sh Test/build.sh` ausführen.
- Der vom Renderer getrennte Kern verwendet Eingabebits, einen reproduzierbaren Startwert und begrenzte Objektpools. Für Multiplayer müssen die aktuell lokal im HUD aufgerufene Simulation auf den Server verlagert, Spielerzustände getrennt und Eingaben, Objekt-IDs und Zustandsänderungen repliziert werden. Es gibt noch keinen Netzwerkmodus, keine Controller- oder Touchsteuerung und keine geprüften Konsolen-Builds.
