# Nexus Ascension

Open-World-Actionspiel in Unity 6 (URP, C#), Version 0.2. Schauplatz ist die Hafenstadt Meridian, Hauptfigur ist die Kurierin Juno Varr mit dem Exoanzug HALCYON. Alle Inhalte sind für dieses Projekt entstanden oder gemeinfrei: Die Körper der Menschen bauen auf dem Grundmodell von MakeHuman (CC0) auf.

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
- **Bedienhilfen:** Deutsch und Englisch, Zielhilfe, Umschalten statt Halten, ruhige Lichteffekte, Farbsätze, Untertitel.

Was erst geplant ist, steht getrennt davon im [Masterplan](Docs/Masterplan.md).

## Was geprüft ist

„Simulation“ meint das eigene Programm in `Tools/sim`. Es führt den echten Spielcode mit vereinfachter Physik aus und ersetzt keinen Lauf in Unity.

| Bereich | Umgesetzt | Geprüft |
|---|---|---|
| Spielregeln, Wirtschaft, Rätsel, Netzkern | ja | 94 automatische Tests bestanden |
| Geschichte, Akt 1 mit Nebengeschichten und zweitem Durchgang | ja | Simulation: Kapitel 1 bis 6 (94 Prüfungen), Nebengeschichten (55), Wiederholung (78) |
| Kampf, Bewegung, Kräfte, Truppen, Postmeister | ja | Simulation: 119 Prüfungen |
| Stadt, Innenräume, Aktivitäten, Menüs, Modi, Figuren, Effekte | ja | Simulation: 172 Prüfungen |
| Online-Modus | fünf Modi, Konten, Handel | Simulation: 41 Prüfungen. Dazu getrennte Server- und Clientprozesse auf einem Rechner mit künstlicher Verzögerung und Paketverlust, Absturztest. Nie über ein echtes Netz |
| Shader | ja | 680 Stufen kompiliert, Aussehen in Unity ungeprüft |
| Geräusche und Musik | ja | nie angehört. Gesprochene Dialoge fehlen, es gibt Untertitel und Lippenbewegung |
| Touch und Controller | ja, Touch nicht im Online-Modus | ohne Gerät ungetestet |
| Leistung und Grafikprofile | ja | **nicht gemessen** |
| Builds für Windows, Android, Browser | Skripte vorhanden | **noch nie gebaut** |
| Koop-Kampagne, offene Online-Welt, Konsolen | nein | siehe Masterplan |

Wie schwer und wie lang sich das Spiel für Menschen anfühlt, ist offen. In den Tests spielen Bots, teils mit unverwundbarer Figur.

## Vorher und nachher

Blender-Vorschauen, keine Spielbilder: [Juno](Docs/previews/v2/figuren_v1_v2_juno.jpg), [Passanten](Docs/previews/v2/figuren_v1_v2_passanten.jpg), [HALCYON](Docs/previews/v2/anzug_v1_v2_halcyon.jpg), [BASALT](Docs/previews/v2/anzug_v1_v2_basalt.jpg), [Verwandlung](Docs/previews/v2/verwandlung_v2_halcyon.jpg), [Waffen](Docs/previews/v2/waffen_v2_hersteller.jpg), [Truppen](Docs/previews/v2/figuren_v2_syndikat.jpg), [Stadt](Docs/previews/v2/world_blender_v1_city_left_v2_city_right_aerial.jpg). V1 ist in [Docs/v1](Docs/v1/README.md) archiviert.

## Aufbau

- `Unity/Assets/Nexus/Core`: Spielregeln ohne Unity-Abhängigkeit
- `Unity/Assets/Nexus/Runtime`: das Spiel, komplett aus Code aufgebaut, die Stadt kommt aus `Resources/Data/layout.json`
- `Unity/Assets/Nexus/Editor`: Import der `.nxm`-Modelle, Projekteinrichtung, Builds
- `Art`, `Audio`: Skripte, die Modelle, Texturen, Animationen und Klänge erzeugen
- `Server`: Spielserver und Testclients für den Online-Modus
- `Tools`: Codeprüfung und Simulation
