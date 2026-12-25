# Nexus Ascension

Open-World-Actionspiel in Unity 6 (URP, C#), Version 0.3.2. Schauplatz ist die Hafenstadt Meridian, Hauptfigur ist die Kurierin Juno Varr mit dem Exoanzug HALCYON. Modelle, Texturen, Klänge und Musik entstehen mit eigenen Skripten. Fremd sind drei Dinge: das Körpermodell von MakeHuman und die Gesichtsausdrücke von Mika Suominen (beide CC0) als Grundlage aller Menschen und Anzüge sowie die Schriften Jost und Barlow Condensed (SIL Open Font License).

**Stand Dezember 2026: Das Spiel läuft in Unity 6000.3.31f1 und als Windows-Build.** Ein Testbot spielt 70 Prüfteile darin durch, macht echte Screenshots und misst Bildzeiten (siehe [Gemessene Bildzeiten](#gemessene-bildzeiten)). Von Menschen ist es noch nicht durchgespielt. Was 0.3.0 gebracht hat und was fehlt, steht im [Ergebnis von Phase 1](Docs/OverhaulV2/PHASE_1_ERGEBNIS.md). Alle Bilder in `Docs/previews` sind weiterhin Blender-Vorschauen der Modelle, echte Spielbilder erzeugt `build.ps1 -Test` in `Unity/Shots`.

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
| Greifhaken, Schulterseite, Waffe betrachten | Feststelltaste, O, Y | nicht belegt |
| Inventar, Karte, Pause | I, M, Esc | Select, Start |

Richtungen in der Controllerspalte meinen das Steuerkreuz. Alle Tasten lassen sich in den Einstellungen umbelegen. Auf Touchgeräten erscheint eine Bildschirmsteuerung.

## Inhalt

- **Geschichte:** Akt 1 mit sechs Kapiteln, Gesprächen, Entscheidungen mit Folgen, Kontrollpunkten, Nebengeschichten und Tagebuch. Einzelheiten in [Docs/Story.md](Docs/Story.md).
- **Stadt:** Altstadt, Bahnhofsviertel, Technikviertel, Werkviertel, Hafen, Vororte, die Schlucht Sunder Gorge und die Zisterne unter der Altstadt. Begehbare Gebäude, Metro, Tagesablauf der Leute, Verkehr, Boote, Vögel.
- **Figuren:** neue Menschen mit Gesicht, Mimik, Haaren und Händen, dazu ein Charaktereditor.
- **Kampf:** Schuss- und Nahkampfwaffen, Parade, lautloses Ausschalten, Greifhaken, drei Kraftwege (Technik, innere Energie, Mystik), zwei Anzüge, Overdrive und Energieform.
- **Gegner:** Truppen des Cinder Syndicate, die in Gruppen vorgehen und sich ergeben können, Kreaturen, Drohnen, zwei Bosse mit je drei Phasen.
- **Online:** fünf Modi auf einem eigenen Server, der Treffer, Punkte und Handel selbst berechnet. Einzelheiten und Grenzen in [Docs/Online.md](Docs/Online.md).
- **Weitere Modi:** Training, Kreativinsel, Spielautomat, Rennen, Parcours, Arena, Sammlung, Atelier. Übersicht mit Wirtschaft in [Docs/Modi_und_Wirtschaft.md](Docs/Modi_und_Wirtschaft.md).
- **Fahrzeuge:** Kestrel mit Schwebemodus, Kart, Panzer, Mech, Hoverboard.
- **Bedienhilfen:** Deutsch und Englisch, drei Schriftgrößen, Hilfe zum Nachlesen im Pausenmenü, Zielhilfe, Umschalten statt Halten, ruhige Lichteffekte, Farbsätze, Untertitel.

Was erst geplant ist, steht getrennt davon: der aktuelle Vorschlag im [Masterplan für 0.3](Docs/OverhaulV2/MASTERPLAN.md), ältere Pläne in [Docs/Masterplan.md](Docs/Masterplan.md).

## Was geprüft ist

„Unity“ meint den fertigen Windows-Build, gespielt vom Testbot auf einem PC (Windows 11, GeForce RTX 5060): 1.656 von 1.678 Prüfungen in 70 Teilen bestanden, alle auf demselben unveränderten Build 0.3.1. Für 0.3.2 liefen die 24 betroffenen Teile und die ganze Kampagne neu: [Rohdaten 0.3.2](Docs/OverhaulV2/daten/pruefung_0.3.2/LIESMICH.md). Was nicht bestanden ist, steht in den [offenen Punkten](Docs/OverhaulV2/OFFENE_PUNKTE.md), die Berichte von 0.3.1 in den [Rohdaten](Docs/OverhaulV2/daten/pruefung_0.3.1/LIESMICH.md). „Simulation“ meint das eigene Programm in `Tools/sim`, das den Spielcode mit vereinfachter Physik ausführt.

| Bereich | Umgesetzt | Geprüft |
|---|---|---|
| Spielregeln, Wirtschaft, Rätsel, Netzkern | ja | 278 automatische Tests in Unity bestanden, darunter Prüfungen der Modelle |
| Geschichte, Akt 1 mit Nebengeschichten und zweitem Durchgang | ja | Unity: Kapitel 1 bis 6 (104 Prüfungen), Nebengeschichten (59), Wiederholung (89), dazu die Kapitel 2 bis 6 am Stück mit Niederlagen und Kontrollpunkten (184) |
| Kampf, Bewegung, Kräfte, Truppen, Postmeister | ja | Unity: alle 241 Prüfungen bestanden. Das Duell mit dem Postmeister gewinnt ein verwundbarer Bot |
| Bewegung, Waffenhaltung, Kamera, Licht | ja | Unity: gemessen, 22 Prüfungen verfehlen den Grenzwert. Vergleiche: [Bewegung](Docs/OverhaulV2/MOVEMENT_AND_ANIMATION_OVERHAUL.md), [Waffen](Docs/OverhaulV2/WEAPON_GRIP_AUDIT.md), [Licht](Docs/OverhaulV2/LIGHTING_AND_GRAPHICS_OVERHAUL.md), [Kamera](Docs/OverhaulV2/CORE_GAMEPLAY_QUALITY.md) |
| Stadt, Innenräume, Aktivitäten, Menüs, Modi, Figuren | ja | Unity: alle Prüfungen bestanden, Talente und Kräfte dabei mit echten Klicks in den Menüs |
| Sieben Versuche für fremde Wesen, Fähigkeiten, Welten und Materie | nur im Atelier, kein fertiger Inhalt | Unity: alle 167 Prüfungen bestanden. [Ergebnisse](Docs/OverhaulV2/MULTIVERSE_PILOT_PROJECTS.md) |
| Online-Modus | fünf Modi, Konten, Handel | Unity: 41 Prüfungen auf einem Rechner. Dazu getrennte Server- und Clientprozesse auf einem Rechner mit künstlicher Verzögerung und Paketverlust, Absturztest. Nie über ein echtes Netz |
| Shader | ja | in Unity kompiliert, Aussehen anhand der Screenshots geprüft |
| Geräusche und Musik | ja | von keinem Menschen angehört. Technisch geprüft: Schritte passen zu den Füßen, nichts ist übersteuert. Gesprochene Dialoge fehlen, es gibt Untertitel und Lippenbewegung |
| Touch und Controller | ja | auf dem PC nachgestellt, 112 Prüfungen für Touch. Mit echtem Handy oder Controller ungetestet |
| Leistung und Grafikprofile | ja | alle sieben Stufen auf einem PC gemessen. Schwächere Grafikkarten, Laptops und Handys: nicht gemessen |
| Übersetzung | Deutsch und Englisch vollständig | Quelltext: kein Text ohne Eintrag (`Tools/loc_check.py`). Unity: Prüfteil `texts` liest alle Menüs, Anzeigen und Dialoge in beiden Sprachen. Von Menschen noch nicht gelesen |
| Windows-Build | ja | gebaut und gespielt |
| Builds für Android und Browser | Skripte vorhanden | **noch nie gebaut** |
| Koop-Kampagne, offene Online-Welt, Konsolen | nein | siehe Masterplan |

Wie schwer und wie lang sich das Spiel für Menschen anfühlt, ist offen. In den Tests spielen Bots, teils mit unverwundbarer Figur.

## Gemessene Bildzeiten

Windows-Build von Version 0.3.0, 1920 × 1080, Stufe Ultra, ohne V-Sync, GeForce RTX 5060, sonst lief nichts am PC. „p99“ heißt: 99 von 100 Bildern waren schneller fertig. Bei mehreren Läufen steht hier der mittlere.

| Bereich | Läufe | Median | p95 | p99 |
|---|---|---|---|---|
| Stadt | 3 | 4,6 ms | 10,0 ms | 14,9 ms |
| Orte und Innenräume | 3 | 6,2 ms | 14,6 ms | 19,4 ms |
| Eröffnung mit Flug und Boss Mawgrid | 3 | 9,1 ms | 16,7 ms | 20,9 ms |
| Waffen, Fähigkeiten, Fahrzeuge | 1 | 8,6 ms | 10,2 ms | 18,2 ms |
| Truppenkampf | 1 | 8,8 ms | 12,2 ms | 18,2 ms |
| Duell mit dem Postmeister | 1 | 10,4 ms | 15,1 ms | 19,3 ms |
| Kapitel 3 | 1 | 7,6 ms | 18,7 ms | 22,5 ms |
| Atelier, Laden neuer Modelle | 3 | 4,3 ms | 7,0 ms | 82,4 ms |

Auf der Stufe Hoch bleiben in Stadt, Innenräumen und Eröffnung 95 von 100 Bildern unter 12 ms und 99 von 100 unter 16 ms, das reicht für 60 Bilder pro Sekunde (16,7 ms). Auf Ultra fallen einzelne Bilder darunter. Gebremst wird vom Hauptprozessor, nicht von der Grafikkarte. Beim Wechsel der Modelle im Atelier ruckelt es sichtbar. Den Vergleich mit 0.2.4 und alle Stufen zeigt [Kerngefühl und Leistung](Docs/OverhaulV2/CORE_GAMEPLAY_QUALITY.md#leistung).

## Vorher und nachher

Blender-Vorschauen, keine Spielbilder: [Juno](Docs/previews/v2/figuren_v1_v2_juno.jpg), [Passanten](Docs/previews/v2/figuren_v1_v2_passanten.jpg), [HALCYON](Docs/previews/v2/anzug_v1_v2_halcyon.jpg), [BASALT](Docs/previews/v2/anzug_v1_v2_basalt.jpg), [Verwandlung](Docs/previews/v2/verwandlung_v2_halcyon.jpg), [Waffen](Docs/previews/v2/waffen_v2_hersteller.jpg), [Truppen](Docs/previews/v2/figuren_v2_syndikat.jpg), [Stadt](Docs/previews/v2/world_blender_v1_city_left_v2_city_right_aerial.jpg). V1 ist in [Docs/v1](Docs/v1/README.md) archiviert.

## Aufbau

- `Unity/Assets/Nexus/Core`: Spielregeln ohne Unity-Abhängigkeit
- `Unity/Assets/Nexus/Runtime`: das Spiel, komplett aus Code aufgebaut, die Stadt kommt aus `Resources/Data/layout.json`
- `Unity/Assets/Nexus/Editor`: Import der `.nxm`-Modelle, Projekteinrichtung, Builds
- `Art`, `Audio`: Skripte, die Modelle, Texturen, Animationen und Klänge erzeugen. Anleitung und Einrichtung in [Docs/PRODUCTION_PIPELINE.md](Docs/PRODUCTION_PIPELINE.md), Nutzung in anderen Spielen und Engines in [Docs/ENGINE_REUSE.md](Docs/ENGINE_REUSE.md)
- `Server`: Spielserver und Testclients für den Online-Modus
- `Tools`: Codeprüfung, Simulation, Neuerzeugung aller Inhalte zum Vergleich (`rebuild.py`) und Ausgabe als glTF (`nxm2glb.py`)
