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

`-Test` startet den fertigen Build für jeden der 20 Testteile einmal mit gespielter Eingabe. Danach enthält `Unity/Shots/<Teil>` echte Screenshots und eine `report.txt` mit Grafikkarte, Bildzeiten, Speicher und allen bestandenen oder gescheiterten Prüfungen. Der Testlauf benutzt einen eigenen Spielstand.

Das Skript ist noch nicht auf einem PC gelaufen.

## Ohne Unity-Lizenz

| Befehl | Prüft | Braucht |
|---|---|---|
| `sh Tools/sim/run.sh` | den kompletten Spielablauf in der Simulation | .NET SDK 8 |
| `python3 Server/test.py` | Online-Modus mit getrennten Server- und Clientprozessen | .NET SDK |
| `python3 Tools/lint/check.py` | Kompilierung gegen die echten Unity-Bibliotheken, 94 Tests | entpackten Unity-Editor (`UNITY_DATA`), Paketreferenzen (`UNITY_REFS`) |
| `python3 Tools/lint/shaders.py` | alle Shader | wie oben, dazu DXC |
| `python3 Tools/lint/names.py` | Namen von Modellen, Klängen, Knoten | Python |

Was die Simulation kann und was nicht, steht in [Tools/sim/README.md](../Tools/sim/README.md).

## GitHub Actions

`.github/workflows/nexus-unity.yml` lässt bei jedem Push die Simulation laufen. Builds für Windows, Android und Browser starten nur, wenn die Secrets `UNITY_EMAIL`, `UNITY_PASSWORD` und `UNITY_LICENSE` (oder `UNITY_SERIAL`) gesetzt sind. Dieser Teil ist noch nie gelaufen. Zugangsdaten gehören nur in die Secrets, nie ins Repository.

## Bekannte Risiken

- Mehrere Gebäude nutzen 12 bis 31 Materialien und kosten entsprechend viele Zeichenaufrufe. Einige Modelle liegen über dem geplanten Dreiecksbudget (Mawgrid 112.000, Colossus 108.000, Kestrel Rally 92.000). Vor allem auf Android kann das bremsen.
- Der Browser-Build ist groß: Die Spieldaten umfassen im Repository rund 450 MB. Online-Spiele sind im Browser nicht möglich.
- Das Android-Profil ist nicht auf einem Gerät geprüft.
- Die größere Stadt braucht an der ungünstigsten Stelle (Bahnhofsplatz) nach der Schätzung aus den Dateien rund 3300 Zeichenaufrufe. Verdeckte Gebäude werden noch nicht ausgelassen.
