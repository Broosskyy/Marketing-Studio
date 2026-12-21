# SALVAGE WORLD
**Explore. Salvage. Rebuild.**

> Auf diesem Branch liegt der Visual Overhaul **Gezeitenmark**. Einstieg, Touch-Bedienung sowie Web- und Android-Build sind im [Gezeitenmark-Bericht](../benchmarks/godot/gezeitenmark/README.md) dokumentiert. Die Windows-Exportanleitung unten stammt aus dem Delta-Prototyp und gilt für den archivierten Stand `d52a47f`.

Einzelspieler-Prototyp für den Enginevergleich. Godot 4.8 stable mit Forward+ und Jolt. Diese Fassung liegt innerhalb von Marketing-Studio unter `salvage-world/godot`. Alle Werkzeuge werden aus diesem Verzeichnis gestartet. Benchmark-Protokolle und Screenshots liegen in `../benchmarks/godot`.

## Erste Expedition

Unter Windows x64 das Release-Archiv komplett entpacken und **SalvageWorld.exe** starten. Die unsignierte Anwendung enthält die Spieldaten. Ein aktueller Vulkan-Treiber wird empfohlen. Alternativ die Datei `project.godot` in Godot 4.8 öffnen, den Import abwarten und F5 drücken.

1. Im Hafen die Option **Expedition starten** wählen. Das türkisfarbene Bodenfeld links ist der Rückkehrpunkt. Rechts steht das Handelsterminal.
2. Unter der Wimpelkette nach Norden laufen. Mit E einen kleinen Leuchtbehälter aufnehmen. Jederzeit mit der Beute zurückkehren oder weiter zum gelben Marker vorrücken.
3. Vor dem Pumpwerk die Drohnen ausschalten. Der gelb eingefasste Kern liegt an der Kreuzung. Beim Tragen bleiben Waffen und Sprint gesperrt. Zum Kämpfen die Last absetzen.
4. Zum türkisfarbenen Feld zurückkehren. E dort 1,6 Sekunden halten. Das Lager bleibt bei einer Niederlage erhalten, die mitgeführte Beute geht verloren. Nach der Extraktion startet im Hafen ein neuer Lauf.
5. Am Terminal rechts mit E das Lager öffnen und gesicherte Ware verkaufen. Lager und Guthaben gelten für die aktuelle Sitzung.

## Bedienung

| Aktion | Maus und Tastatur | Gamepad |
|---|---|---|
| Bewegen, sprinten | WASD, Umschalt halten | linker Stick, L3 halten |
| Kamera, Zoom | Maus, Rad | rechter Stick, R3 halten und vertikal bewegen |
| Springen, niedrige Kiste überwinden | Leertaste in Laufrichtung | A |
| Ausweichen, rutschen | Alt, Strg | B, RB |
| Schultermodus, Seite | V, C | Steuerkreuz oben, unten |
| Zielen, feuern oder schlagen | rechte, linke Maustaste | LT, RT |
| Waffe, Zielbindung | Q, F | Y, R3 |
| Impuls, Reparatur | 1, 2 | LB, Steuerkreuz links |
| Aufnehmen, absetzen | E, G | X, Steuerkreuz rechts |
| Inventar, Pause | Tab, Esc | View, Start |
| Menü | Pfeiltasten und Enter oder Maus | Steuerkreuz und A |

Grafik und Kamera lassen sich im Haupt- und Pausenmenü ändern. R3 ohne Zoombewegung schaltet beim Loslassen die Zielbindung um. Die Belegung wurde ohne physisches Gamepad entwickelt.

## Reproduktion

- `godot --headless --import` importiert Ressourcen und Schriften. Die Spielwelt wird bei jedem Start mit Seed 401 aufgebaut.
- `godot --headless --fixed-fps 60 -s tests/traverse.gd`, `godot --headless --fixed-fps 60 -s tests/loop.gd` und `godot --headless --fixed-fps 60 -s tests/route.gd` prüfen Bewegung und Spielablauf.
- `godot --resolution 1280x720 --fixed-fps 60 -s tests/photos.gd` schreibt fünf PNGs nach `user://` oder ins vorhandene Verzeichnis der Umgebungsvariable `SALVAGE_SHOTS`. Dazu ist eine Grafikausgabe erforderlich.
- `GODOT=/pfad/zu/godot tools/build.sh` importiert, testet und exportiert. Benötigt die passenden offiziellen 4.8-stable-Exportvorlagen. Direkt unter Windows nach dem Import `godot --headless --export-release "Windows Desktop" build/SalvageWorld.exe` mit vorhandenem build-Ordner ausführen.
- `tools/headless.sh` erzeugt die sechs CPU-Läufe unter Linux. Vorherige JSON-Dateien mit gleichen Namen werden überschrieben. Unter Windows im entpackten Release-Ordner `./benchmark.ps1 -Executable ./SalvageWorld.exe` mit PowerShell aufrufen. Das Skript startet High und Ultra für jeweils sechs Fälle. Die Anwendung schreibt in den Ordner results. Siehe Runde 3 für die Methodik.

## Aufbau und Lizenzen

Die Szenen main.tscn und actors/scout.tscn trennen Spielablauf und Spielfigur. world/kit.gd generiert farbige Dreiecksnetze. world/delta.gd verwaltet Gelände, Instanzen, Navigation und Beleuchtung. world/salvage.tres definiert Namen und Preise. Die Skripte für Rig, Steuerung, Drohnen, Oberfläche und Messung sind getrennt. Geometrie, Shader und synthetische Geräusche wurden für dieses Projekt erstellt. Es wurden keine vorhandenen Spielinhalte importiert.

Barlow SemiBold und Barlow Condensed ExtraBold Italic von Jeremy Tribby aus dem [Google-Fonts-Archiv](https://github.com/google/fonts/tree/main/ofl/barlow) und [Barlow Condensed](https://github.com/google/fonts/tree/main/ofl/barlowcondensed), SIL Open Font License 1.1. Lizenztexte stehen in ui/*OFL.txt. Godot steht unter der MIT-Lizenz. Hinweise zur Engine und zu eingebundenen Komponenten liegen in licenses/. Kein Einsatz kostenpflichtiger Dienste. Git LFS ist für künftige .blend-, .glb- und .wav-Dateien im Godot-Unterordner vorgesehen. Aktuell sind keine LFS-Objekte erforderlich.
