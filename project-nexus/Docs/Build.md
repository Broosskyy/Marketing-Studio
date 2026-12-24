# Bauen und testen

## Auf einem Windows-PC

Voraussetzung ist Unity 6000.3.31f1 mit aktivierter Lizenz im Unity Hub (Unity Personal genügt). Unity muss für diese Befehle geschlossen sein.

```powershell
cd project-nexus
powershell -ExecutionPolicy Bypass -File build.ps1            # Windows
powershell -ExecutionPolicy Bypass -File build.ps1 -Android   # zusätzlich APK
powershell -ExecutionPolicy Bypass -File build.ps1 -Web       # zusätzlich Browser
powershell -ExecutionPolicy Bypass -File build.ps1 -Test      # danach automatischer Testlauf
```

Die Ergebnisse liegen in `Unity/Builds`, die Protokolle in `Unity/Logs`. Der erste Lauf dauert länger, weil Unity alle Modelle und Texturen importiert. Dasselbe geht im Editor über das Menü `Nexus`.

`-Test` startet den fertigen Build für jeden der 21 Testteile einmal mit gespielter Eingabe. Danach enthält `Unity/Shots/<Teil>` echte Screenshots und eine `report.txt` mit Grafikkarte, Bildzeiten, Speicher und allen bestandenen oder gescheiterten Prüfungen. Der Testlauf benutzt einen eigenen Spielstand.

Der ganze Testlauf dauert rund 70 Minuten. Monitor und Fenster dabei in Ruhe lassen. Einzelne Teile gehen schneller:

```powershell
powershell -ExecutionPolicy Bypass -File build.ps1 -Test -SkipBuild -Parts 'city,look'          # nur diese Teile, ohne neuen Build
powershell -ExecutionPolicy Bypass -File build.ps1 -Test -SkipBuild -Jobs 3                     # drei Teile gleichzeitig
```

Mit `-Jobs` über 1 ist die Bildrate auf 60 begrenzt. Die Prüfungen gelten dann, die Bildzeiten nicht.

Sechs Prüf- und Messteile laufen nur, wenn man sie nennt. Sie schreiben Tabellen und Bilder nach `Unity/Shots/<Teil>`:

| Teil | Misst |
|---|---|
| `gait` | wie weit die Füße in jeder Gangart rutschen |
| `grips` | Lage jeder Waffe in den Händen, dazu Nahaufnahmen |
| `light` | Helligkeit an 29 Orten zu fünf Tageszeiten, Wirkung des Helligkeitsreglers |
| `reel` | Filmbilder aller Bewegungen von zwei Seiten, mehrere tausend Dateien |
| `texts` | jede Ansicht in jeder Sprache: abgeschnittene, überlappende, zu kleine und unübersetzte Texte |
| `pad` | alle Menüs mit einem nachgebildeten Controller: erreichbar, sichtbar, Zurück, Schieberegler |

`texts` versteht zusätzlich `-nexus-lang de` (nur eine Sprache), `-nexus-size 2560x1080` (Fenstergröße), `-nexus-textsize 0..2` und `-nexus-texts menus` (nur ein Abschnitt: `menus`, `items`, `hud`, `talk`, `person`, `atelier`).

`-nexus-words` zählt nebenbei jede Sekunde die sichtbaren und neuen Wörter (`words.csv`).

Der fertige Build versteht im Testmodus (`-nexus-walk`) außerdem `-nexus-level 0..6` (Grafikstufe), `-nexus-cap <Bilder pro Sekunde>`, `-nexus-panel` (Leistungsanzeige) und `-nexus-lang de`. Ohne Angabe spielt der Bot auf Englisch, weil er Knöpfe an ihrer Beschriftung erkennt.

Gelaufen ist das Skript bisher auf einem PC mit Windows 11 und GeForce RTX 5060, nur für Windows. `-Android` und `-Web` sind ungetestet. `-Android` braucht zusätzlich Unitys Modul „Android Build Support“, NDK r27c unter `.pipeline/ndk`, das Android SDK und ein JDK 17, siehe [ANDROID_BUILD_AND_MOBILE.md](OverhaulV2/ANDROID_BUILD_AND_MOBILE.md).

## Unit-Tests in Unity

101 Tests für Spielregeln und Modelle, rund zwei Minuten. Unity muss dafür geschlossen sein. Das Ergebnis steht in `Unity/Logs/unit-tests.xml`.

```powershell
& "C:\Program Files\Unity\Hub\Editor\6000.3.31f1\Editor\Unity.exe" -batchmode -projectPath "$PWD\Unity" -runTests -testPlatform EditMode -testResults "$PWD\Unity\Logs\unit-tests.xml" -logFile "$PWD\Unity\Logs\unit-tests.log" | Out-Null
```

Vier davon brauchen die echte Engine, weil sie die importierten Modelle prüfen (Ordner `TestsUnity`): Kein Modell darf einen schwarz gebackenen Boden haben, und der Import darf andere Schatten nicht verändern.

## Inhalte neu erzeugen

Modelle, Texturen und Klänge entstehen ohne Unity. Einrichtung, Reihenfolge und Vergleich mit den ausgelieferten Dateien stehen in [PRODUCTION_PIPELINE.md](PRODUCTION_PIPELINE.md).

## Ohne Unity-Lizenz

| Befehl | Prüft | Braucht |
|---|---|---|
| `sh Tools/sim/run.sh` | den kompletten Spielablauf in der Simulation | .NET SDK 8 |
| `python3 Server/test.py` | Online-Modus mit getrennten Server- und Clientprozessen | .NET SDK |
| `python3 Tools/lint/check.py` | Kompilierung gegen die echten Unity-Bibliotheken, 97 Tests. Auf Windows mit Smart App Control wird das selbst gebaute Testprogramm gesperrt, dann die Tests in Unity laufen lassen | entpackten Unity-Editor (`UNITY_DATA`), Paketreferenzen (`UNITY_REFS`) |
| `python3 Tools/lint/shaders.py` | alle Shader | wie oben, dazu DXC |
| `python3 Tools/lint/names.py` | Namen von Modellen, Klängen, Knoten | Python |
| `python3 Tools/loc_check.py` | Übersetzungen: jeder Text im Quelltext, zwei Sekunden, siehe [GLOSSAR.md](OverhaulV2/GLOSSAR.md) | Python |

Was die Simulation kann und was nicht, steht in [Tools/sim/README.md](../Tools/sim/README.md).

## GitHub Actions

`.github/workflows/nexus-unity.yml` lässt bei jedem Push die Simulation laufen. Builds für Windows, Android und Browser starten nur, wenn die Secrets `UNITY_EMAIL`, `UNITY_PASSWORD` und `UNITY_LICENSE` (oder `UNITY_SERIAL`) gesetzt sind. Dieser Teil ist noch nie gelaufen. Zugangsdaten gehören nur in die Secrets, nie ins Repository.

## Bekannte Risiken

- Mehrere Gebäude nutzen 12 bis 31 Materialien und kosten entsprechend viele Zeichenaufrufe. Einige Modelle liegen über dem geplanten Dreiecksbudget (Mawgrid 112.000, Colossus 108.000, Kestrel Rally 92.000). Vor allem auf Android kann das bremsen.
- Der Browser-Build ist groß: Die Spieldaten umfassen im Repository rund 500 MB. Online-Spiele sind im Browser nicht möglich.
- Das Android-Profil ist nicht auf einem Gerät geprüft.
- Die größere Stadt braucht an der ungünstigsten Stelle (Bahnhofsplatz) nach der Schätzung aus den Dateien rund 3300 Zeichenaufrufe. Verdeckte Gebäude werden noch nicht ausgelassen.
