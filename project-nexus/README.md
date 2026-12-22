# Nexus Ascension

Spielbarer Ausschnitt eines Open-World-Actionspiels in Unity 6 (URP, C#). Schauplatz ist die Hafenstadt Meridian, Hauptfigur ist die Kurierin Juno Varr mit dem Exoanzug HALCYON. Figuren, Modelle, Texturen, Geräusche und Musik sind für dieses Projekt entstanden.

**Stand: Der Code ist gegen Unity 6000.3.31f1 kompiliert und in einer eigenen Simulation durchgespielt. In Unity selbst lief das Projekt noch nicht.** Es gibt deshalb noch keinen Build, keine echten Screenshots und keine gemessene Bildrate. Alle Bilder in `Docs/previews` sind Blender-Vorschauen der Modelle.

## Starten

1. Im Unity Hub Unity **6000.3.31f1** installieren. Für Android zusätzlich „Android Build Support“ mit SDK, NDK und OpenJDK wählen.
2. Im Hub „Add project from disk“ wählen und den Ordner `project-nexus/Unity` öffnen. Beim ersten Öffnen legt das Projekt Szene, Grafikprofile und Einstellungen selbst an.
3. Die Szene `Assets/Nexus/Nexus.unity` öffnen und Play drücken. Falls sie fehlt: Menü `Nexus > Prepare project`.

Builds, automatischer Testlauf und CI stehen in [Docs/Build.md](Docs/Build.md).

## Steuerung

| Aktion | Tastatur und Maus | Controller |
|---|---|---|
| Laufen, umsehen | WASD, Maus | Sticks |
| Springen, in der Luft: fliegen | Leertaste, F | A, linker Stick |
| Sprint oder Boost, Rolle, sinken | Shift, Alt, Strg | LB, B, rechter Stick |
| Schießen, zielen | linke, rechte Maustaste | RT, LT |
| Nahkampf, blocken, nachladen, Waffe wechseln | V, C, R, Tab | X, RB, unten, Y |
| Waffenmodus umschalten (Triad) | G | links |
| Fähigkeiten 1 bis 4, Ultimate | 1 bis 4, Q | LB + X, Y, B, unten; LB + RB |
| Granate, Heilung, Zeitlupe | 5, H, B | LB + LT, LB + links, nicht belegt |
| Anzug, Overdrive, Energieform | Z, X, T | rechts, LB + rechts, LB + oben |
| Benutzen, Ziel erfassen | E, mittlere Maustaste | oben, LB + rechter Stick |
| Inventar, Karte, Pause | I, M, Esc | Select, Start |

Richtungen in der Controllerspalte meinen das Steuerkreuz. Alle Tasten lassen sich in den Einstellungen umbelegen. Auf Touchgeräten erscheint eine Bildschirmsteuerung.

## Inhalt

- **Auftakt:** Hochhausdach, Anzug anlegen, Sprung, Flug, Riss über dem Platz, Pixelwesen, Landeschlag, Bosskampf in drei Phasen, Belohnung.
- **Stadt:** Turm, Plätze, Straßen mit Verkehr und Passanten, Dächer, vier begehbare Orte (Werkstatt, Spielhalle, Markt, Atelier) und ein Naturgebiet.
- **Kampf:** 9 Schusswaffen, 4 Nahkampfwaffen, 4 Fähigkeiten, Granate, Ultimate, zwei Anzüge, Overdrive und Energieform.
- **Fahrzeuge:** Kestrel mit Schwebemodus, Kart, Panzer, Mech, Hoverboard.
- **Aktivitäten:** Rennen, Kletterparcours, Arena, spielbarer Spielautomat, Voxel-Terrassen mit Abbau, Bau und Handwerk.
- **Wirtschaft:** Beute, Verkauf mit nachgebenden Preisen, Kauf, Herstellung, sichtbare Ausrüstung. Kein Echtgeld.
- **Atelier:** Alle Modelle, Lackierungen, Effekte, Geräusche und Animationen zum Ansehen, dazu ein Entwicklermodus.

## Was geprüft ist

| Bereich | Stand |
|---|---|
| Spielregeln (Inventar, Handel, Herstellung, Voxel, Speicherstand, Spielautomat) | umgesetzt, 24 automatische Tests bestanden |
| Spielablauf mit Bots (Auftakt, Stadt, Aktivitäten, Waffen, Menüs, Atelier) | umgesetzt, in der Simulation bestanden, in Unity ungetestet |
| Grafik, Schatten, Effekte, Licht in Innenräumen | umgesetzt, Shader kompilieren, Aussehen in Unity ungeprüft |
| Geräusche und Musik | umgesetzt, nie angehört |
| Touch und Controller | umgesetzt, ohne Gerät ungetestet |
| Leistung und Grafikprofile | umgesetzt, nicht gemessen |
| Windows, Android, Browser | Buildskripte vorhanden, noch nie gebaut |
| Mehrspieler | nicht umgesetzt |

Den Boss besiegt der Bot in der Simulation auch ohne Unverwundbarkeit: drei von drei Läufen, ohne Niederlage, in 95 bis 149 Sekunden. Der Arenatest läuft mit unverwundbarer Figur. Wie schwer sich beides für Menschen anfühlt, ist offen.

## Aufbau

- `Unity/Assets/Nexus/Core`: Spielregeln ohne Unity-Abhängigkeit
- `Unity/Assets/Nexus/Runtime`: das Spiel, komplett aus Code aufgebaut, die Stadt kommt aus `Resources/Data/layout.json`
- `Unity/Assets/Nexus/Editor`: Import der `.nxm`-Modelle, Projekteinrichtung, Builds
- `Art`, `Audio`: Skripte, die Modelle, Texturen, Animationen und Klänge erzeugen
- `Tools`: Codeprüfung und Simulation
