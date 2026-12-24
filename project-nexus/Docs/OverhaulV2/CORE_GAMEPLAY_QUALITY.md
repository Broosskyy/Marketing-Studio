# Qualität des Kernspiels

Dieses Dokument ordnet die Baustellen der Phase 1 und behandelt Kamera, Steuerung, Kampf, Oberfläche, Klang und Fahrzeuge. Eigene Dokumente: [Bewegung](MOVEMENT_AND_ANIMATION_OVERHAUL.md), [Waffen](WEAPON_GRIP_AUDIT.md), [Licht](LIGHTING_AND_GRAPHICS_OVERHAUL.md), [Einstieg](NEW_PLAYER_EXPERIENCE.md).

## Die wichtigsten Qualitätsprobleme, nach Wirkung geordnet

| Rang | Problem | Nachweis | Wo gelöst |
|---:|---|---|---|
| 1 | Seitwärts und schräg gleiten die Figuren | 72 bis 116 % Rutschen | M2 |
| 2 | Nacht, Bahnsteig und Kuppel nahezu schwarz | Helligkeit 5 bis 20 von 255 | L1, L2 |
| 3 | Eröffnung mit zehn Schritten in rund zwei Minuten | Ablauf, Leselast | N1 bis N3 |
| 4 | Waffe schräg in der Hand, linke Hand daneben, beim Laufen unsichtbar | 396 Messungen und Nahaufnahmen | M4 |
| 5 | Kein Gewicht: Drehen wie auf dem Teller, kein Bremsen | Filmstreifen | M3 |
| 6 | Alle Körper bewegen sich gleich | HALCYON und BASALT messgleich | M7, danach Phase 3 |
| 7 | Hilfen nennen feste Tasten, auch wenn sie umbelegt sind. **Behoben** | `Vehicle.cs`, `Parkour.cs`, `VoxelZone.cs` | U2 |
| 8 | Zwei getrennte Bewegungsprogramme für Kampagne und Online | Code | M1 |

Die Reihenfolge der Arbeit folgt nicht genau dem Rang: M1 kommt zuerst, weil sonst alles andere doppelt gebaut wird.

## Kamera

**Vorhanden und gut:** eine Kamera mit Betriebsarten für Fuß, Flug, Fahrzeug, Atelier und Foto; Ausweichen vor Wänden; Schulterwechsel; Abstand abhängig von Tempo, Flug und Boss; Figur wird ausgeblendet, wenn die Kamera zu nah ist; Regler für Empfindlichkeit, Sichtfeld, Wackeln und Bewegungsunschärfe; Zielhilfe für Controller.

| Paket | Inhalt | Umfang |
|---|---|---|
| C1 | Einstellungen: Abstand (nah, mittel, weit), Empfindlichkeit getrennt für Zielen und Controller, Stärke der Zielhilfe, Totzone, Mitte halten | S |
| C2 | Kamera-Profil je Körper: Höhe, Abstand, Schulterversatz. Voraussetzung für Golem und Fuchs | M |
| C3 | Bosse: Rahmen für Held **und** Gegner, Kamera nie im Bosskörper. Heute gibt es eine Sonderregel nur für Mawgrid | M |
| C4 | Enge Räume: Sichtfeld statt Abstand ändern, Hindernisse vor der Figur ausblenden | M |
| C5 | Prüfteil *camera*: fährt alle Räume ab und meldet Kamera in Wand, in Figur, in Boss, Sprünge über 0,5 m je Bild, verdeckte Figur | M |

C5 kommt vor C2 bis C4, damit es Vorher-Werte gibt. Ob die Kamera heute in Bosse eindringt, ist **noch nicht gemessen**.

## Kampf

**Vorhanden:** Kombos, Block und Parade, Ausweichen, Schwachstellen, vier Trupprollen mit Rufen und Flankieren, Boss mit Phasen, Trefferzahlen, kurze Trefferpausen.

| Baustein | Schwäche | Ziel |
|---|---|---|
| Treffer | Gegner blitzen ganz weiß auf und zeigen wenig Körperreaktion | Reaktion nach Richtung und Wucht, Aufblitzen nur am Treffpunkt |
| Hammer | wirkt leicht | Ausholen, Beschleunigung, Nachschwung, zweite Hand |
| Ankündigung | je Gegner anders | gemeinsame Sprache aus Haltung, Klang und Farbe |
| Effekte | fast alles groß, hell und türkis oder orange | drei Größen, siehe unten |
| Gegner | vier Menschenrollen, Rasterwesen, Bosse | je Region drei neue mit eigener Bewegung |

**Bossregel:** Jeder Boss hat eine Frage, die man verstehen muss, nicht nur Lebenspunkte. Mawgrid: Wo steht er? Vane: Wann pariere ich? Brückenzoll: Worauf stehe ich? Höchstens drei Phasen, jede Phase nimmt eine Sicherheit weg.

## Effekte

| Stufe | Anteil | Beispiele |
|---|---|---|
| klein | 70 % | Funke, Staub, Kerbe, Atem in der Kälte |
| mittel | 25 % | Fähigkeit, Zauberzeichen, Mündungsfeuer |
| groß | 5 % | ultimative Form, Bossphase |

Familien unterscheiden sich durch **Form und Bewegung**, nicht nur durch Farbe: Feuer steigt und reißt, Eis wächst kantig, Natur rankt, Licht zeichnet Linien, Schatten fließt nach unten, Technik rastet ein, Heilung sinkt langsam herab. Die vorhandenen Explosionen bleiben.

## Klang und Musik

Vorhanden sind 223 Geräusche und 13 Musikstücke, alle im Code erzeugt. **Bisher hat sie kein Mensch planmäßig beurteilt, und ich kann das nicht ersetzen.** Vorschlag: Eine Hörprobe im Atelier mit Bewertung von 1 bis 5 je Klang. Du bewertest rund 150 Klanggruppen in kleinen Portionen, und nur die schlechten werden neu gemacht.

Danach: Schritte nach Untergrund und Gewicht, Rüstungsgeräusche, Raumhall je Gebäude, Musik in vier Lagen (ruhig, angespannt, Kampf, Boss) mit Übergang im Takt, erstes Stück für Harrenmark. Sprachausgabe erst nach Kostenfreigabe.

## Oberfläche

| Paket | Inhalt | Umfang |
|---|---|---|
| U1 | Anzeigen treten zurück, wenn nichts passiert, und kommen mit dem ersten Schuss, Treffer oder Tastendruck zurück. Einstellung *Ruhig* oder *Immer alle*. **Umgesetzt**, eine dritte Stufe fehlt | M |
| U2 | Alle Tastennamen aus der Belegung, richtig für Tastatur, Controller und Berührung. **Umgesetzt:** Im Text steht `[jump]`, gezeichnet wird das Tastenbild. Auf Touchgeräten fehlen noch Symbole für sechs Aktionen, deren Hinweise entfallen dort | S |
| U3 | Hilfe im Pausenmenü, neun Seiten, jederzeit lesbar. **Umgesetzt**, eine Suche und Einträge nach Fortschritt fehlen | M |
| U4 | Übersicht der Formen, Ausrüstung am Körper, Vergleich | M, mit Phase 3 |
| U5 | Prüfteile `texts` und `pad`. **Umgesetzt**, Ergebnisse unten | M |

**Lesbarkeit.** Schrift vor der Spielwelt hat einen dunklen Rand. Hinter Ziel, Meldung, Untertitel, Leben, Munition, Tempo, Ort, Entfernung und den Namen im Atelier liegt dunkles Glas in der Größe des Textes. Die Schriftgröße gibt es in drei Stufen, sie wirkt in allen Menüs, Anzeigen und Untertiteln. Passt eine Übersetzung nicht, wird die Schrift etwas kleiner, höchstens um ein Viertel.

**Menüs mit dem Controller.** Nach jeder Wahl wird die Ansicht neu gezeichnet. Die Markierung bleibt jetzt auf demselben Element, und Listen rollen mit. B und Esc schließen immer nur eine Sache: erst die Rückfrage, dann das Menü. Das Atelier ließ sich vorher mit Esc gar nicht verlassen. Die Seite *Tasten* nennt die Knöpfe jetzt genauso wie die Hinweise.

**Meldungen in Menüs.** Sätze wie „Nicht genug Credits“ oder „Zuerst Riposte lernen“ gehörten zur Spielanzeige, und die ist in Menüs aus. Man klickte, und es passierte scheinbar nichts, der Satz kam erst nach dem Schließen. Meldungen haben jetzt eine eigene Ebene und stehen in Menüs oben in der Mitte.

## Fahrzeuge und Fortbewegung

Vorhanden: Kestrel in zwei Fassungen, Sprinter-Kart, Bastion (Panzer), Colossus (Riesengestell), Schwebebrett, ein Rennmodus. Fahrzeuge bleiben bis Phase 4 unverändert, mit Ausnahme der Tastenhinweise.

Danach in dieser Reihenfolge: **Pferd** (Skelett V, Harrenmark), **Motorrad**, Fähre und Segelboot, Greif. Rennen in zwei Tonlagen: *Straße* mit Fahrgefühl und *Kirmes* mit Gegenständen. Schaden zeigt sich in drei Zuständen statt durch freie Verformung.

## Leistung

Letzte vollständige Messung auf RTX 5060 mit 0.2.3 (Median / 95 % / 99 % in ms): Stadt 4,6 / 11,0 / 15,1, Viertel 6,0 / 14,4 / 18,7, Eröffnung 7,6 / 18,2 / 21,5, Atelier 4,0 / 6,8 / **56,2**.

**Sind alle Profil-Einstellungen wirksam? Nein, zwei nicht:**

| Einstellung | Befund |
|---|---|
| `Lamps` (Anzahl der Lampen) | Der Lampenvorrat liest eine feste Reihe 4 / 8 / 14 / 20 / 24 in `Streamer.cs` und nicht das Profil |
| `LampShadows` | schaltet nur die Möglichkeit ein, aber keine Lampe wirft je Schatten |

Behoben wird das mit L3, weil dann ohnehin die Lampen neu geordnet werden. Dazu gehört ein Test, der jede Einstellung umstellt und eine messbare Änderung verlangt.

Der Ruckler im Atelier (99 % bei 56 ms) entsteht beim Wechsel des Modells. Vermutete Ursache ist das Laden im selben Bild, das wird vor der Änderung belegt.
