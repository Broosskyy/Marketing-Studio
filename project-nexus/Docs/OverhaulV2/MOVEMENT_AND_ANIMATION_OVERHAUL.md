# Bewegung und Animation

**Höchste Priorität in Phase 1.** Grundlage: Messung im echten Windows-Build, rund 1.330 Filmbilder je Kamera und Durchsicht des Codes. Vorher-Video: `Unity/Shots/video/bewegung_vorher_0.2.3.mp4` (liegt nur lokal, 32 MB).

<!-- 0.3 -->
## Ergebnis in 0.3

Derselbe Prüfteil, dieselbe Strecke, dieselbe Rechenweise wie bei der Messung von 0.2.3. Verglichen wird nach **Tempo**: Ein halb gedrückter Stick bedeutet heute ein anderes Tempo als damals.

| Bewegung | Tempo m/s, Juno | Juno 0.2.3 | Juno 0.3 | HALCYON 0.2.3 | HALCYON 0.3 | BASALT 0.2.3 | BASALT 0.3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ganz langsam gehen | 0,3 / 0,3 | 75 % | 10 % | 58 % | 11 % | 63 % | 9 % |
| gehen | 1,3 / 1,3 | 18 % | 10 % | 22 % | 7 % | 21 % | 3 % |
| schnell gehen | – / 2,6 | – | 2 % | – | 2 % | – | 4 % |
| laufen | 5,2 / 5,2 | 17 % | 2 % | 9 % | 2 % | 8 % | 4 % |
| sprinten | 8,6 / 8,6 | 3 % | 1 % | 9 % | 1 % | 9 % | 2 % |
| schleichen | 2,4 / 2,4 | 48 % | 6 % | 48 % | 9 % | 49 % | 5 % |
| zielen, vorwärts | 3,4 / 3,4 | 41 % | 2 % | 41 % | 2 % | 41 % | 3 % |
| zielen, schräg vor | 3,3 / 3,4 | 72 % | 2 % | 72 % | 3 % | 72 % | 4 % |
| zielen, nach rechts | 3,4 / 3,4 | 116 % | 3 % | 116 % | 3 % | 116 % | 2 % |
| zielen, nach links | 3,4 / 3,4 | 116 % | 3 % | 116 % | 2 % | 116 % | 2 % |
| zielen, schräg zurück | 3,3 / 3,4 | 71 % | 1 % | 71 % | 1 % | 71 % | 1 % |
| zielen, rückwärts | 3,4 / 3,4 | 36 % | 1 % | 35 % | 2 % | 35 % | 1 % |

- **Der mittlere von 33 Messwerten sinkt von 48,1 auf 2,4 %**, der schlechteste von 116,3 auf 10,9 %.
- Die alte Rechenweise zählt das Abrollen des Fußes mit. Deshalb bleibt beim Gehen ein Rest. Eine genauere, die Ferse, Ballen und Zehen einzeln verfolgt, kommt beim Gehen auf 0,9 % (Juno).
- **Drei verschiedene Gangarten:** Schritte je Minute beim Laufen: Juno 184, HALCYON 178, BASALT 156. Beim Sprinten: Juno 221, HALCYON 225, BASALT 195. Vorher liefen HALCYON und BASALT gleich schnell und hoben die Füße gleich hoch.
- Rohdaten: [vorher](daten/gait_vorher.csv), [0.3](daten/gait_0.3.csv).

**Noch nicht gut, vom Prüfteil `stride` gemessen:**

- **Füße tauchten in unebenen Boden ein, nach 0.3.1 behoben:** Bis dahin Juno 2,7 cm, HALCYON 3,5 cm, zwei Passanten- und Gegnerkörper 2,5 cm und BASALT auf Treppen 2,0 cm. Jetzt prüft jedes Bein am Ende Ferse, Ballen und Zehen gegen den Boden und hebt den Fuß genau so weit an. Alle Szenen bleiben unter dem erlaubten Zentimeter, die Füße rutschen dabei nicht mehr als vorher.
- **Beinruck beim schnellen Wechsel des Tempos:** Der Unterschenkel dreht bei BASALT kurz mit 3242 Grad je Sekunde, bei einem Passanten mit 2984. Beim normalen Laufen und Sprinten sind es höchstens 2584 und 2230.
- **HALCYON federt noch nicht deutlich genug:** Beim Laufen ist er 42 % der Zeit in der Luft, BASALT 38 %. Geplant waren mindestens 5 Prozentpunkte Abstand.

**Von keinem Menschen beurteilt:** ob es sich gut anfühlt.
<!-- /0.3 -->

## Dein Eindruck stimmt, und man kann ihn messen

„Fuß rutscht“ heißt: So schnell bewegt sich der aufgesetzte Fuß über den Boden. Bei einem Menschen ist das nahe null.

| Bewegung (Juno) | Tempo m/s | Fuß rutscht m/s | Anteil |
|---|---:|---:|---:|
| Sehr langsam gehen | 0,33 | 0,24 | 75 % |
| Gehen | 1,30 | 0,23 | 18 % |
| Laufen | 5,20 | 0,88 | 17 % |
| Sprinten | 8,60 | 0,27 | 3 % |
| Schleichen | 2,40 | 1,15 | 48 % |
| Zielen, vorwärts | 3,40 | 1,39 | 41 % |
| Zielen, rückwärts | 3,40 | 1,21 | 36 % |
| Zielen, schräg | 3,33 | 2,39 | 72 % |
| **Zielen, seitwärts** | 3,40 | **3,95** | **116 %** |

Beim Seitwärtsgehen laufen die Beine nach vorn, während die Figur zur Seite gleitet. Deshalb rutscht der Fuß sogar schneller als die Figur. Im Kampf ist das die häufigste Bewegung.

HALCYON und BASALT liefern fast dieselben Zahlen: Der schwere Anzug läuft gleich schnell und hebt die Füße gleich hoch wie der leichte. Vollständige Tabelle: [gait_vorher.csv](daten/gait_vorher.csv).

## Was die Filmbilder zeigen

| Bewegung | Befund | Rang |
|---|---|---|
| Seitwärts, schräg | keine eigenen Schritte vorhanden | A |
| Umdrehen um 180° | Figur dreht mit geschlossenen Beinen wie auf einem Teller, in zwei bis drei Bildern bei 30 Bildern je Sekunde | A |
| Anhalten aus dem Sprint | bleibt ohne Bremsschritt stehen | A |
| Loslaufen | kein Abstoß, kein Vorlehnen | B |
| Springen, Landen | steife Haltung in der Luft, kaum Gewicht bei der Landung | B |
| Schleichen | sehr tiefe Hocke, zu schnell für die Schritte | B |
| Schweben, Abheben | Körper steht starr in der Luft, Arme und Beine reagieren nicht auf die Richtung | B |
| Treppen, Hänge | Füße passen sich nur im Stand an und nie an die Neigung | B |
| Waffe | verschwindet beim Laufen, siehe [WEAPON_GRIP_AUDIT.md](WEAPON_GRIP_AUDIT.md) | A |
| Schwimmen | gibt es nicht | C |

Außerdem hat das Messteil 348 Gelenksprünge über 40° von Bild zu Bild gezählt, vor allem im Sprint und beim Drehschlag. Ein Teil ist normale schnelle Bewegung, deshalb ist die Zahl ein Vergleichswert und kein Fehlerzähler.

**Nicht gefilmt und offen:** Klettern, Wandlauf, Greifhaken, Einsteigen in Fahrzeuge, Trefferreaktionen, Niederlage und Aufstehen. Dafür bekommt das Filmteil im ersten Paket neue Szenen.

## Technik heute

- 28 Gelenke, 112 Bewegungen, aus Python-Generatoren (`Art/anim.py`, `Art/anim_combat.py`). Alle Menschen, Anzüge und menschlichen Gegner teilen sie.
- Mischung entlang **einer** Achse: Gehen, Laufen, Sprinten, dazu Rückwärtslaufen. Seitwärts fehlt.
- Fußanpassung nur unter 1,5 m/s. Drehung durch einfaches Annähern des Winkels.
- Die eigentliche Fortbewegung (Beschleunigung, Sprungnachsicht, Kanten, Klettern) ist solide und reagiert schnell. **Die Steuerung ist nicht das Problem, sondern was der Körper daraus macht.**

## Welche Technik lohnt sich?

| Verfahren | Urteil |
|---|---|
| Mischung in zwei Achsen (vor/zurück, links/rechts) | **ja, zuerst.** Acht Richtungen für Gehen und Laufen |
| Abgleich der Schrittphase | **ja.** Clips tragen Fußkontakte, Mischung hält linken und rechten Fuß zusammen |
| Schrittlänge anpassen | **ja.** Statt nur das Abspieltempo zu ändern |
| Festhalten des Standfußes | **ja,** in jeder Geschwindigkeit, mit Bodenneigung |
| Drehen am Ort, Anlaufen, Bremsen | **ja,** eigene kurze Bewegungen |
| Ebenen (Oberkörper getrennt) | vorhanden, wird sauberer getrennt |
| Zielen über Wirbelsäule, Schulter, Arm | **ja,** ersetzt das Verdrehen der Waffe in der Hand |
| Bewegung aus der Animation (Root Motion) | nur bei Rollen, Klettern, Finishern. Sonst leidet die direkte Steuerung und später das Netz |
| Federn für Kleidung, Haare, Kopf, Waffe | ja, sparsam |
| Aufgenommene Bewegungen (Motion Capture) | **größter Qualitätssprung für Gehen und Laufen.** Der Generator stößt hier an seine Grenze. Braucht Aufnahmen mit klarer Lizenz, also deine Entscheidung. Ohne sie geht es auch, nur mit mehr Handarbeit |
| Unitys Mecanim statt eigenem System | nein. Das eigene System ist klein, läuft auch im Server-Test und spart keinen Clip ein |

## Arbeitspakete

| Paket | Inhalt | Umfang |
|---|---|---|
| M1 | Bewegungskern nach `Core/Motion`, zuerst mit **identischem** Verhalten. Test: gleiche Eingaben ergeben gleiche Bahn | L |
| M2 | Acht Richtungen, Schrittphase, Schrittlänge, Standfuß | L |
| M3 | Anlaufen, Bremsen, Drehen am Ort, Richtungswechsel mit Schulterneigung | M |
| M4 | Zielhaltung und Griff-System, zusammen mit den Waffen | L |
| M5 | Sprung, Landung nach Fallhöhe, Schleichen, Rolle, Klettern | M |
| M6 | Fliegen: Abheben, Schweben, Kurvenlage, Bremsen, Landen, Luftkampf | M |
| M7 | Bewegungsprofile: leicht, mittel, schwer. BASALT bekommt eigenen Gang | M |
| M8 | Treffer, Niederlage, Aufstehen, Fahrzeugeinstieg, Fähigkeiten, Verwandlung | M |
| M9 | Bewegungssätze für neue Skelettfamilien (Phase 3) | je Familie L |

S, M, L sind Größen im Vergleich zueinander, keine Zeitangaben.

## Bewegungsprofile

| Profil | Schritt | Beschleunigung | Drehen | Landung |
|---|---|---|---|---|
| leicht (Juno, Assassine) | kurz, federnd | schnell | auf dem Ballen | leise, rollt ab |
| mittel (HALCYON) | lang, sicher | mittel | ein Zwischenschritt | Knie federn |
| schwer (BASALT, Ritterin) | breit, über die Ferse | langsam, dafür kaum zu stoppen | zwei Schritte | Boden reagiert |
| Golem | Last wandert von Seite zu Seite | sehr langsam | stampft herum | Druckwelle |
| schwebend (Magie, Energie) | kein Schritt | weich, mit Nachlauf | Stoff folgt später | senkt sich ab |

## Abnahme

| Wert | Heute | Ziel |
|---|---:|---:|
| Rutschen Gehen, Laufen, Sprinten | 3 bis 18 % | höchstens 5 % |
| Rutschen beim Zielen, alle Richtungen | 36 bis 116 % | höchstens 8 % |
| Rutschen Schleichen | 48 % | höchstens 8 % |
| Fuß im Boden | bis 8 cm (Messpunkt am Knöchel, Nullpunkt noch zu eichen) | höchstens 1 cm |
| Reaktion auf Eingabe | wird im ersten Paket gemessen | nicht langsamer als vorher |

Danach entsteht das Nachher-Video mit **derselben** Kamerafahrt. Erst dein Urteil schließt die Phase ab: „fühlt sich gut an“ kann kein Messteil bestätigen.
