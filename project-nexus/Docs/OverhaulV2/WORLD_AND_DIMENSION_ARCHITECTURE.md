# Welten und Dimensionen: wie verschiedene Gesetze zusammenhängen

Stand 24. Dezember 2026. Zeichen ① bis ⑦ wie im [Masterplan](MASTERPLAN.md). Welche Welten es geben soll, steht in [WORLD_AND_REGION_CONCEPTS.md](WORLD_AND_REGION_CONCEPTS.md), Räume und Rechte über das Netz in [MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md](MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md), Bauen und Zerstören in [WORLD_CREATION_AND_DESTRUCTION.md](WORLD_CREATION_AND_DESTRUCTION.md). Hier steht, **womit das technisch geht und was davon gelaufen ist.**

**Lesehilfe:** *gemessen* heißt: im gebauten Spiel auf diesem PC (Ryzen 5 5500, 12 Threads, RTX 5060, 1920 × 1080, Stufe Ultra) gelaufen, während andere Arbeiten mitliefen. Bildzeiten sind deshalb eher zu hoch als zu niedrig. *überlegt* heißt: begründet, aber nicht ausprobiert. Auf einem Handy ist **nichts** davon gelaufen.

## Kurzfassung

1. **Eine Welt ist ein Datensatz**: Boden, Gesetze, Eigentum, Übergänge. Kein eigener Spielmodus und kein eigener Programmteil.
2. **Ein Wesen reist mit allem, was es ist.** Pilot C ging mit derselben Juno durch Stadt, Klotzinsel und einen runden Kleinplaneten mit 22 % Schwere. Stufe, Ausrüstung, Aufgaben und Zustand kamen vollständig an, auch nach Speichern und Laden.
3. **Kein Ladebild, aber auch keine Zauberei:** Die andere Seite wird vorbereitet, während man noch hier steht. Der Wechsel selbst dauert im Mittel 1,2 ms, bereit ist die andere Seite nach 0,02 bis 0,49 s. In der Sekunde danach ruckelt es noch bis zu 66 ms, bei voller Auslastung des Rechners einmal 451 ms.
4. **Größe braucht drei Darstellungen**, nicht eine riesige: Stoff zum Anfassen (Meter), Landschaft als Bild (Kilometer), Zahlen (Planet, Kosmos).
5. **Weiter als 10 km vom Nullpunkt** darf nichts stattfinden. Alles Größere rechnet in Sektoren.

## Was eine Welt ausmacht

| Teil | Bedeutung | Pilot ④ |
|---|---|---|
| Boden | eine Rechenvorschrift, die aus einer Zahl immer dieselbe Landschaft macht. Gespeichert wird nur, was anders ist | vier Böden |
| Gesetze | Richtung und Stärke der Schwere, Zeit, Formbarkeit, Härte, Maß, Stärke je Fähigkeitsfamilie | alle wirken in den Regeln, Maß und „schwerelos“ sind nicht erprobt |
| Eigentum | gemeinsam, Gruppe oder eine Person | ja |
| Ausfuhr | was hinausdarf: Mitgebrachtes und 5 t Stoff je Woche | ja |
| Übergänge | Paare aus Ort hier und Ort dort, mit Reichweite und Bedingung | acht |

| Erprobte Welt | Schwere | Zeit | Besonderheit |
|---|---|---|---|
| Meridian | nach unten, 1 | 1 | Stadt, nicht formbar |
| Terrassen | nach unten, 1 | 1 | Klötze, eigene Kopie der alten Insel |
| Kiesel (Arbeitstitel) | zur Mitte, 0,22 | 4-fach | 60 m Durchmesser, eigener Himmel, Stoff 30 % weicher |
| Werkhof (Arbeitstitel) | nach unten, 1 | 1 | Ruine zum Zerlegen |

**Zeit gilt für die Welt, nicht für das Wesen.** Auf dem Kiesel vergehen vier Tage, während die Fähigkeit in Junos Hand normal nachlädt. Sonst könnte man Wartezeiten wegreisen.

**Fähigkeiten bleiben erkennbar.** Ein Gesetz darf eine Familie nur zwischen 85 % und 115 % verändern. Die Regel steht im Kern und lässt sich durch Daten nicht umgehen.

**Runde Welt:** Der Boden dreht sich unter dem Wesen, unten bleibt im Bild immer unten. So funktionieren Figur, Kamera und Physik unverändert. Grenze: Das geht nur für **eine** Person je Bild. Zu mehreren auf derselben Kugel müssen Figur und Kamera schräg stehen können ⑤.

## Der Übergang

Alle Formen benutzen denselben Ablauf aus zwei Hälften (Einzelheiten im Netz-Dokument). Was ein Server prüft, ist im Kern fertig und mit Tests belegt: Ort, Reichweite, Bedingung, Körpergröße, Ruhe nach einem Treffer, freie Plätze, Karte echt, nicht benutzt, nicht abgelaufen, Zustand unverändert.

| Form | Was sie technisch ist | Stand |
|---|---|---|
| Tor | Paar aus zwei Orten. Wer näher als 14 m kommt, löst die Vorbereitung aus | ④ gelaufen |
| Durchblick | die andere Seite als Bild im Tor, später als echter zweiter Blick | ⑤, kostet ein zweites Bild jedes Mal |
| Schiff, Zug, wanderndes Haus | **eine kleine Welt, die einen Ort in einer großen hat.** Innen gelten eigene Gesetze, gespeichert wird „auf welchem Schiff, wo darin“ | Rechnung mit Sektoren ④, Fahrt ⑤ |
| Reise zwischen Sternen | Der Raum dazwischen ist selbst eine dünne Welt mit wenigen Begegnungen. Kein leerer Kilometer in Echtgröße | ⑤ |
| Traum, Erinnerung | geliehene Kopie einer Welt für eine Gruppe, danach verworfen oder übernommen | ⑤, Kopieren und Verwerfen geht ④ |
| Riss | Ein Tor, das ein Ereignis öffnet und schließt | ⑤ |

## Wenn Welten einander berühren

| Ereignis | Was man erlebt | Technik | Schutz | Stand |
|---|---|---|---|---|
| Himmel | Die Nachbarwelt wächst Woche für Woche am Himmel | Kugel aus Zahlen, siehe unten | nichts ändert sich | ④ Bild, ⑤ |
| Fernwirkung | Dort wurde ein Wald gefällt, hier wird Holz teuer | ein Austausch weniger Zahlen je Tag | Grenzen je Tag | ⑤ |
| Gesetz schwappt über | Eine Stunde lang fällt in einem Viertel alles langsamer | Gesetz für ein begrenztes Gebiet mit Beginn und Ende | angekündigt, nie auf Grundstücken | ⑤ |
| **Zusammenstoß** | Zwei Landschaften liegen ineinander: Klötze wachsen durch eine Klangwüste | **eine dritte, zeitweilige Welt**, deren Boden beide Vorschriften mischt. Die Originale bleiben unberührt | Wer hineingeht, tut es selbst | ⑤, gemischter Boden ist überlegt, nicht gebaut |
| Einschlag | Krater, Welle, Jahre später Leben im Krater | im Großen Zahlen, vor Ort Stoff | nur in Welten, deren Besitzer zustimmt, oder in Ereigniswelten | ④ Zahlen |
| Neue Welt entsteht | Aus dem Zusammenstoß bleibt ein Stück und bekommt ein Tor | Unterschied zum Boden wird als neue Welt gespeichert | Besitzer steht vorher fest | ⑤ |

**Ein Ereignis ist ein Eintrag im Kalender**, keine Handarbeit auf dem Server: Zahl, Ort, Beginn, Ende, Gesetz. Jeder Rechner kommt damit zum gleichen Ergebnis. Danach stellt das Tagebuch den alten Zustand her.

**Gemeinsame Abenteuer über mehrere Welten** hängen an der Gruppe, nicht an der Welt: eine Reise-Nummer, ein Stand, ein gemeinsamer Rucksack. Jede Etappe ist eine Welt für die Gruppe. Wer die Verbindung verliert, steht am letzten Tor. ⑤, die Bausteine Karte, Plätze und Gruppenwelt sind im Kern ④.

## Technische Grundlage: was wir geprüft haben

| Frage | Geprüft? | Ergebnis auf diesem PC | Empfehlung | Handy (überlegt) |
|---|---|---|---|---|
| Wie weit vom Nullpunkt? | gemessen, 0 bis 1000 km | ungleiche Schrittlängen beim Gehen: bei 1 km 0,1 %, 5 km 1,0 %, 10 km 1,5 %, 20 km 5,8 %, 100 km 15,9 %. Kisten stapeln und liegen bei jeder Entfernung ruhig | Ursprung alle 1 bis 2 km versetzen, nie über 10 km hinaus spielen | gleich, die Zahlen sind dieselben |
| Orte in Sektoren | Kern mit Test | ein Lichtjahr entfernt ist jede Rechnung auf 0,03 mm genau. 100.000 winzige Schritte summieren sich trotzdem auf knapp 1 m | jeder Ort ist „Sektor zu 1024 m und Meter darin“, Bild und Physik sehen nur den Abstand | gleich |
| Ursprung versetzen | teilweise: Der Kiesel dreht in jedem Bild die ganze Welt | alle Boden-Collider einer Welt drehen als **ein** Körper: 0,31 ms | Welt als ein Körper, dann ist auch das Versetzen billig. In der Stadt noch nicht erprobt | drei- bis fünfmal so teuer |
| Boden nachladen, 96 m Sicht | gemessen | 7 m/s lückenlos, 40 m/s lückenlos, 120 m/s lückenlos (ein früherer Lauf unter Last hatte 4 % Bilder mit Lücken), 340 m/s Lücken in 96 % der Bilder | bis etwa 40 m/s feiner Boden. Schneller nur mit groben Stufen für die Ferne | halbe Sicht, etwa 15 m/s |
| Viele Klötze, je 10.000 | gemessen | einzelne Objekte 18,4 ms und 42.162 Zeichenaufrufe, instanziert 7,5 ms, als Stücke verschmolzen 8,2 ms und 162 Aufrufe, jeweils mit rund 6 ms für das übrige Spiel | **nie einzelne Objekte.** Verschmolzen, was sich ändern kann, instanziert, was sich wiederholt (Bäume, Steine) | Stücke ja, höchstens 100 bis 150 Aufrufe für den Boden |
| Grobe Stufen für die Ferne | gemessen mit 2-m-Zellen | bei 50.000 Klötzen 37 statt 297 Aufrufe | drei Stufen: 1 m, 4 m, 16 m | zwei Stufen |
| Verschieden feines Rechnen | gemessen, Wärme in 64 m Würfel | 4-m-Zellen 0,04 ms, 2 m 0,44 ms, 1 m 1,92 ms je Schritt | Halbe Zellgröße heißt achtmal so viele Zellen. Grob rechnen, fein zeichnen, nur wo jemand ist | nur 4 m |
| Planet als Zahlen | gemessen | 6144 Felder 0,21 ms je Schritt und 33,3 KB, 98.304 Felder 2,86 ms und 382 KB | 6000 bis 25.000 Felder, ein Feld ist auf einer Erde 140 bis 270 km breit | 6000 Felder |

Einzelwerte: [Pilot C](daten/pilot_C.md), [Entfernung vom Nullpunkt](daten/abstand_nullpunkt.csv), [viele Klötze](daten/viele_kloetze.csv), [Nachladen im Flug](daten/nachladen.csv), [Simulation](daten/simulation.csv).

### Netz: ±256 m sind bestätigt

Eine Nachricht der Arena speichert jede Achse als ganze Zahl in Schritten von 1/128 m mit 16 Bit (`Core/Net/Snap.cs`). Das reicht genau von −256 bis +256 m. Im Test kommen 300 m und 1000 m beide als 256 m an. Meridian misst etwa 1,2 × 1,1 km: **81 % der aufgestellten Teile liegen außerhalb.** Für die Arena genügt es, für die Stadt nicht.

Abhilfe, ohne die Genauigkeit zu ändern: Ort im 1024-m-Sektor mit 17 Bit je Achse. Das sind 51 statt 48 Bit, also ein halbes Byte mehr je voller Position. Die Sektornummer kommt nur, wenn sie wechselt. ⑤, gehört in den Umbau der Raum-Nachrichten.

## Was noch fehlt

- **Über das Netz ist nichts gelaufen.** Die Prüfungen eines Servers laufen im Spiel selbst.
- Meridian liegt weiter fest in einer Szene und wird nicht nachgeladen.
- Mehrere Personen auf einer runden Welt, Tiere und Gegner in fremder Schwere, Fahrzeuge zwischen Welten.
- Die Pilotwelten haben einen eigenen Speicher neben dem Spielstand. Für das Spiel muss daraus einer werden.
- Handy: keine Messung.

## Von dir zu entscheiden

| Frage | Empfehlung |
|---|---|
| Sollen Zusammenstöße bestehende Orte dauerhaft ändern? | Nein. Sie bilden eine zeitweilige dritte Welt. Was bleiben soll, wird eine neue |
| Runde Welten? | Ja, aber klein (bis etwa 200 m) und besonders. Große Planeten zeigen wir als Kugel aus Zahlen und landen in flachen Regionen |
| Durchblick im Tor? | Zuerst ein ruhiges Bild der anderen Seite, der echte zweite Blick nur auf starken PCs |
