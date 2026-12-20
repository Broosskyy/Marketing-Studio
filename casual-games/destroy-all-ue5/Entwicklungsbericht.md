# DESTROY ALL · Port Azure
Prototyp 0.3 · Einzelspieler · Zielversion Unreal Engine 5.5

## Spielen
Die Datei **DESTROY ALL.html** herunterladen und in einem aktuellen Browser mit WebGL 2 und WebAssembly öffnen. Alle benötigten Dateien sind eingebettet. Keine Verbindung zu einem Server erforderlich. Wenn der Browser lokale HTML-Dateien sperrt, das Verzeichnis mit `python3 -m http.server 8765 --bind 127.0.0.1` lokal bereitstellen und im Browser `http://127.0.0.1:8765/DESTROY%20ALL.html` aufrufen.

| Eingabe | Funktion |
|---|---|
| WASD | Laufen relativ zur Kamera |
| Links ziehen | Mech unabhängig umkreisen |
| Rechts ziehen | Blick und Mech gemeinsam drehen |
| Beide Maustasten | Vorwärts laufen und steuern |
| Mausrad | Abstand von 5 bis 24 Metern |
| X | Automatische Drohnenabwehr ein- und ausschalten |
| C | Browserkamera hinter dem Mech zentrieren |
| Linksklick / F halten | Einzelschuss / Dauerfeuer in Blickrichtung des Mechs |
| 1 / 2 | Pulskanone / Raketen ab Stufe 2 |
| Leertaste / Q | Rammen / Druckwelle |
| E | 12 Splitter für Reparatur und dauerhaft mehr Schaden sowie Tempo im laufenden Einsatz |
| P | Pause und Fortsetzen |
| Enter | Beginnen oder nach Sieg bzw. Niederlage neu starten |

**Kampf** – AUTO feuert selbständig auf sichtbare Drohnen. Manuelles Feuer hat Vorrang. Das Radar zeigt Gegner in Rot und das Missionsziel in Gelb. Das erste Upgrade schaltet den Kettenblitz der Pulskanone frei. Bis zum dritten Upgrade kommt jeweils ein weiteres Ziel hinzu.

**Mobil im Browser** – AUTO ist anfangs aktiv. Links mit dem Stick laufen, rechts über die Szene wischen und mit zwei Fingern den Abstand ändern. FEUER gedrückt halten. Die Schaltfläche für den Waffenwechsel ist ab Stufe 2 verfügbar. Bei Bedarf unter Einstellungen „Leistung priorisieren“ wählen. Zum Aufwerten das Splittersymbol links antippen. Querformat bietet mehr Übersicht. Manche mobile Dateivorschauen führen kein JavaScript aus. In diesem Fall ist ein lokaler Webserver im eigenen Netz erforderlich.

**Einstiegstipp** – Vom Startpunkt auf die roten Fässer links neben der gelben Limousine feuern. Explosionen greifen auf Fahrzeuge, Fassaden und Reaktoren über. Für eine Zehnerkette gibt es einmalig 40 Schildpunkte und 60 XP. Der türkisfarbene Ring zeigt den Schild. Splitter werden im Umkreis von sieben Metern angezogen. Ein Stufenaufstieg repariert den Mech und erhöht acht Sekunden lang die Feuerrate.

## Änderungen in 0.3
Als Referenz dienten World Eater und die Kampfeffekte aus Destroy Everything im Branch `claude/serene-tesla-m4znho` (c240850). Der Prototyp kombiniert die eigene 3D-Kamera mit dynamischem Abstand, automatischer Zielwahl, Combo-Anzeigen und Kettenblitzen. Die Zielwahl berücksichtigt Hindernisse. Die Blitze springen über höchstens acht Meter.

Die Browserdarstellung hat eigene Erweiterungen. `Test/sentinel.js` animiert die Gelenke und den Waffenrückstoß. `district.js` erzeugt Ladenfronten, Skyline und Straßenbelag. `optics.js` berechnet die Spiegelungen und Lichtüberstrahlung. `feedback.js` steuert Radar, Kameradämpfung, Leuchtspuren und Trefferpausen. Diese Details wurden im Browser entwickelt. Die native UE-Fassung verwendet ihre eigene Darstellung und teilt die C++-Simulation, den dynamischen Kameraabstand und die Kampflogik.

## Umsetzung
Die 102 Meter breite Insel hat 16 Blöcke mit Geschäften, Parkflächen, Fahrzeugen und drei Reaktoren. Der Mech kann Straßen folgen oder Gebäude abtragen, um direkte Wege zu öffnen. Drohnen verfolgen ihn, Zivilisten fliehen und nach 26 Sekunden kommt die erste Verstärkung. Der letzte Reaktor ruft den Wächter. Eine Mission mit zwei Phasen, eine Ketten-Challenge und fünf Upgrade-Stufen sind enthalten. Fortschritt gilt pro Einsatz.

Der Spielkern in `Source/DestroyAll/City.h` verarbeitet Eingaben, Kollisionen, Beschuss, Beute und Zustandswechsel. Eine eigene vereinfachte Physik berechnet Flugbahnen, Schwerkraft, Rückprall und zeitversetzte Explosionen. Gebäude verlieren Stockwerke. Es gibt keine Chaos-Fraktur, keine Trümmerstapel, keine begehbaren Innenräume und keinen fließenden Fahrzeugverkehr. Straßen, Hafenkräne und Untergrund bleiben intakt.

Der Mech trägt mehrteilige Panzerplatten und einen ringförmigen Energiekern. Profiles.h erzeugt die Dreiecke für Panzerung, Fahrgastzellen und Palmblätter. Die Kameralogik in City.h blendet verdeckende Türme, Reaktoren, Laternen und Palmen bis auf den Sockel aus. Die vertikale Neigung beeinflusst den Blick, die Waffen feuern horizontal. Im Browser berechnet ein Shader Asphaltkörnung, feuchte Oberflächen, Fensterfarben und Himmelsverlauf. Die HTML-Version nutzt Three.js r160 (MIT, Lizenz in Test/LICENSE), Web Audio und den zu WebAssembly übersetzten C++-Kern. Unreal nutzt instanzierte Engine-Meshes, dynamische Materialien, Licht, eine frei drehbare Verfolgerkamera, Canvas-HUD und synthetisierte PCM-Effekte. Die Darstellung unterscheidet sich, insbesondere bei den abgerundeten Formen und dem Menü. Keine gekauften Inhalte oder externen KI-Generatoren.

## Unreal starten
Auf einem Rechner mit UE 5.5 und C++-Toolchain für Unreal die Projektdateien für `DestroyAll.uproject` generieren, das Ziel `DestroyAllEditor` in Development Editor kompilieren, das Projekt öffnen und **Play** starten. Das Projekt verwendet die Engine-Map Entry. Die Stadt wird erst zur Laufzeit erstellt, weshalb Content leer ist. Im UE-Menü mit Enter starten, P pausiert und O öffnet die Optionen. Pfeiltasten ändern Lautstärke und Kameraabstand.

**Prüfgrenze** – In der Arbeitsumgebung fehlten UnrealEditor und UnrealBuildTool. Das UE-Modul konnte weder kompiliert noch gestartet oder paketiert werden. Insbesondere Engine-API, Farbparameter, Belichtung, Ton und Performance sind dort ungeprüft. Der spielbare Teststand und alle Screenshots stammen aus Chromium. Das Ausgangsprojekt wurde nicht verändert. Der GitHub-Branch enthält Quellcode und Teststand. Es gibt eine private Cloud-Vorschau.

## Tests und Ausbau
- Kamera und Touch-Bedienung im Chromium-Testprofil, einschließlich Mehrfingergesten. Die Tests simulieren mobile Eingaben. Die Bildrate auf echten Smartphones, mobile Safari und die nativen Android- und iOS-Eingaben im UE-Quellcode sind ungeprüft. Die Cloud nutzt Software-Rendering und war bei hochauflösenden Aufnahmen langsam.
- `python Test/browser_check.py` verwendet Playwright und Chromium mit kontrollierter Bildfolge für reproduzierbare Screenshots bei 1120 × 660, 844 × 390 und 390 × 844. Die Bilder sind kein Leistungstest. Klangqualität nicht akustisch beurteilt.
- `node Test/run.js` spielt einen vollständigen Lauf mit festen Eingaben im WebAssembly-Kern. Zusätzlich im Browser ausgeführt. Sieg bei 3 Reaktoren, 60 zerstörten Objekten, 6 Gegnern inklusive Wächter und Stufe 7. Der optimierte Lauf dauert rund 20 Simulationssekunden. Kein Langzeit-Balancing.
- `g++ -std=c++20 -O1 -fsanitize=address,undefined Test/check.cpp -o checkcore && ./checkcore` prüft unter anderem Niederlage, Neustart und 90.000 Simulationsschritte. In der Cloud war LeakSanitizer wegen ptrace deaktiviert. Ein Fehler beim erneuten Erzeugen des Wächters und eine Sichtbehinderung im Hauptmenü wurden behoben.
- Zum Neubau der HTML-Datei mit Zig 0.13 und Python 3 im Suchpfad `sh Test/build.sh` ausführen.
- Der vom Renderer getrennte Kern verwendet Eingabebits, einen reproduzierbaren Startwert und begrenzte Objektpools. Für Multiplayer müssen die aktuell lokal im HUD aufgerufene Simulation auf den Server verlagert, Spielerzustände getrennt und Eingaben, Objekt-IDs und Zustandsänderungen repliziert werden. Es gibt noch keinen Netzwerkmodus, keine Controllersteuerung und keine geprüften Konsolen-Builds.
