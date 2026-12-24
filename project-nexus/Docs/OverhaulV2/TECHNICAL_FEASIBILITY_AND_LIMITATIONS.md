# Was technisch geht und was nicht

Stand 24. Dezember 2026. Zeichen ① bis ⑦ wie im [Masterplan](MASTERPLAN.md). Jede Zahl sagt, woher sie kommt: **gemessen**, *gerechnet* oder *geschätzt*. Was die Piloten im Einzelnen gezeigt haben, steht in [MULTIVERSE_PILOT_PROJECTS.md](MULTIVERSE_PILOT_PROJECTS.md).

**Der Messrechner:** Windows 11, Ryzen 5 5500, 16 GB, RTX 5060, Bild 1920 × 1080. Gemessen wurde neben anderer Arbeit auf demselben Rechner. Zeiten sind deshalb eher zu hoch als zu niedrig. Wo zwei Werte stehen, sind es ein ruhigerer und ein vollerer Lauf desselben Tages. **Auf Handy, schwächerem PC, Konsole und über ein echtes Netz ist nichts davon gemessen.**

## Kurzfassung

1. **Sehr verschiedene Wesen auf einer Grundlage: geht.** Sechs Körper ohne gemeinsames Skelett laufen im Pilot mit derselben Klasse.
2. **Veränderbare Orte: gehen in begrenzten Flächen.** Die ganze Stadt frei zerstörbar zu machen, geht mit dem heutigen Aufbau nicht.
3. **Endlose Welten: gehen beim Gehen und Fahren.** Bei schnellem Flug kommt der Boden zu spät.
4. **Planeten: gehen als Karte und als begehbarer Ort.** Ein ganzer Planet in Originalgröße, den man überall umgraben kann, geht nicht.
5. **Viele Spieler: der heutige Server ist für 24 Körper in einem Raum gebaut.** Alles darüber ist geplant und nicht bewiesen.
6. **Der Engpass ist der Hauptthread, nicht die Grafikkarte.** Das gilt für fast jede Messung hier.

## Die Verfahren im Einzelnen

| Verfahren | Ergebnis | Entscheidung | Stufe |
|---|---|---|:-:|
| Ursprung verschieben (Floating Origin) | **Gemessen:** Bis 10 km bleibt Gehen gleichmäßig (1,5 % ungleiche Schritte), ab 20 km über 5 %, bei 100 km 16 %. Ein Stapel Kisten steht überall | Nötig ab 10 km, besser schon alle 1 bis 2 km. Die Stadt ist kleiner und braucht es nicht | ④ |
| Weltkoordinaten in Stufen | Sektoren von 1024 m, darin Meter | Übernehmen. Gilt auch für Netz und Spielstand | ④ |
| Welten aus Formeln erzeugen | Boden, Terrassen und ein begehbarer Kleinplanet entstehen aus einer Startzahl | Für Land, nie für Städte und Rätsel. Die werden gebaut | ④ |
| Welt in Blöcke teilen (Chunks) | **Gemessen:** unter 2 ms Hauptthread je Bild für 39 Blöcke. Genauer geht es nicht, das übrige Spiel schwankt stärker | Übernehmen | ④ |
| Nachladen beim Bewegen | **Gemessen:** bei 7 und 40 m/s kein Loch. Bei 120 m/s in zwei Läufen keines, in einem dritten unter Last in 4 % der Bilder. Bei 340 m/s in 96 bis 97 % | Bis 40 m/s frei. Darüber grobe Ferne zuerst oder Tempo begrenzen | ④ |
| Einfachere Modelle in der Ferne (LOD) | In der Stadt vorhanden | Bleibt | ① |
| Ganze Viertel als ein Fernmodell (HLOD) | In der Stadt gibt es Fernmodelle je Gebäude. Zusammengefasste Viertel sind nicht gebaut | Erst, wenn eine zweite große Region entsteht | ⑤ |
| Viele Gleiche auf einmal zeichnen (Instancing) | **Gemessen** bei 10 000 Blöcken: einzeln 9 bis 18 ms, gebündelt 4,5 bis 7,5 ms, als Blöcke 4,5 bis 8,2 ms. Darin stecken 4 bis 6 ms für das übrige Spiel | Gebündelt für Gras, Schwärme und Trümmer. Blöcke für alles, woran man stößt | ④ |
| Physik für Trümmer | **Gemessen:** 84 fallende Teile 0,5 bis 1,4 ms im Mittel, 9 ms im schlimmsten Schritt. Teurer ist das Zeichnen: 60 Teile brauchen 260 bis 290 Zeichenaufrufe mehr | Höchstens 60 bewegte Teile zugleich, danach schlafen legen | ④ |
| Zerstörbare Form | Drei Wege verglichen, siehe unten | je nach Zweck | ④ |
| Veränderungen behalten | **Gemessen:** 1,6 Byte je geänderter Zelle bei Blöcken, 2,9 bei glattem Boden | Nur Unterschiede speichern, nie die Welt | ④ |
| Übertragen von Veränderungen | **Gemessen:** ein Schlag ergibt 51 Byte (Blöcke) oder 157 Byte (glatt). Verpackt, noch nie über ein Netz geschickt | Übernehmen | ④ |
| Server entscheidet alles | In der Arena vorhanden: bis 24 Körper, 0,59 ms je Schritt auf einem Linux-Testrechner | Bleibt Grundsatz für alles Gemeinsame | ① |
| Verschieden genaue Simulation | **Gemessen:** Wärme in 64 m Kantenlänge kostet mit 2-m-Zellen 0,2 bis 0,4 ms, mit 1-m-Zellen 1,8 bis 1,9 ms | Nah genau, fern grob, schlafend gar nicht | ④ |

## Zerstören und Bauen: drei Wege

**Gemessen** an derselben Ruine, Schlag mit 2,2 m Radius.

| | Blöcke | Glatter Boden | Vorgeschnittene Stücke |
|---|---:|---:|---:|
| Hauptthread je Bild, ohne Schlag | unter 2 ms | unter 1 ms | nicht einzeln gemessen |
| Schlag, wenn alles sofort geschieht, im Mittel | 2,3 bis 2,5 ms | 3,5 bis 5,2 ms | 5 bis 12 ms (60 Stücke), 36 bis 86 ms (400) |
| Derselbe Schlag, längster Fall | 15 bis 26 ms | 8 bis 20 ms | nicht einzeln gemessen |
| Vom Schlag bis Bild und Kollision fertig, mit Nebenthreads | 50 bis 58 ms | 49 ms | entfällt |
| Bleibt gespeichert | ja | ja | nur welche Stücke lose sind |
| Neues daraus bauen | ja | ja | nein |

**Entscheidung:**

- **Blöcke** für Bauwerke und Räume, die Spieler verändern.
- **Glatter Boden** für Gelände. Ruhend kostet er nicht mehr als Blöcke. Neuer Boden braucht aber 16 bis 20 ms je Block und muss immer nebenher entstehen.
- **Stücke** für einmalige Ereignisse in gebauten Orten, etwa eine Brücke in der Stadt.
- **Schläge laufen immer über Nebenthreads.** Sofort gerechnet fehlen im schlimmsten Fall ein bis zwei Bilder. Die 50 bis 60 ms Verzögerung verdeckt der Trefferblitz.

## Planeten

| Was | Ergebnis |
|---|---|
| Kleiner Planet, auf dem man rundum läuft | **Gemessen:** 60 m Durchmesser, 239 m zu Fuß rundherum ohne Fehler, längstes Bild 17 bis 76 ms ④. Nur für eine Person |
| Planet von 6000 km als rechnende Karte | **Gemessen:** 24 576 Felder, je 136 km breit, 0,7 ms je Schritt, 115 KB gespeichert |
| Dieselbe Karte mit 34-km-Feldern | **Gemessen:** 11 bis 13 ms je Schritt, 1,3 MB. Nur nebenher rechenbar |
| Vom All ohne Schnitt bis auf die Straße | Nicht versucht ⑦ |
| Ganzer Planet, überall umgrabbar | *Gerechnet:* mit 1-m-Zellen hätte allein die Oberfläche rund 450 Billionen Felder. **Geht nicht.** Umgraben geht dort, wo jemand ist |

Ein Wesen kann also einen Planeten verändern. Die Karte ändert sich als Ganzes, und genau berechnet wird nur der Ort, an dem jemand steht.

## Was bewusst nicht versprochen wird

| Wunsch | Warum nicht | Was stattdessen geht |
|---|---|---|
| Alles überall zerstörbar | Die Stadt besteht aus festen Modellen. Aufgaben, Türen und Wege hängen daran | Zerstörbare Orte, eigene Welten, Ereignisse in der Stadt |
| Tausende Spieler auf einem Fleck | Jeder müsste jeden sehen. Der Aufwand wächst mit dem Quadrat | Zonen in Kopien, Ferne nur als Umriss |
| Jede Fähigkeit mit jeder kombinierbar | Die Zahl der Paare wächst schneller, als sich prüfen lässt | Bausteine mit festen Regeln, geprüfte Paare |
| Wesen unbegrenzt groß | Ab etwa 30 m passen Kamera, Wege und Treffer nicht mehr zusammen. Die genaue Grenze liefert Pilot G | Größeres wird ein Ort, auf dem man steht |
| Programme von Spielern in fremden Welten | Fremder Code auf deinem Rechner ist nicht zu sichern | geprüfte Daten und Bausteine |
| Gleiches Bild auf dem Handy | Kein Gerät gemessen | eigene Stufen für Licht, Schatten und Wesen |

## Gemeinsame Grenzen

| Grenze | Wert | Herkunft |
|---|---:|---|
| Bewegte Trümmer zugleich | 60 | gewählt. **Gemessen** wurden bis 84, die Physik trägt sie, das Zeichnen wird teuer |
| Entfernung vom Ursprung | 10 km | **gemessen** |
| Tempo über endlosem Boden | 40 m/s | gewählt mit Abstand. **Gemessen** wurden 120 m/s, nicht in jedem Lauf lückenlos |
| Körper in einem Online-Raum | 24 | **gemessen**, mit Testprogrammen statt Menschen |
| Hauptthread für Welt und Materie | 2 ms je Bild | gewählt |
| Speicher für Veränderungen je Welt | 5 MB | gewählt, *gerechnet* rund 1,8 bis 3,4 Mio. Zellen |

Eine Grenze wird nur geändert, wenn eine neue Messung danebensteht.

## Was noch offen ist

1. **Alle Zeiten auf dem Handy.** Dafür fehlen das Android-Modul und ein Gerät.
2. **Alles über ein echtes Netz.** Dafür fehlt ein zweites Gerät.
3. **Speicherdruck.** 16 GB reichen zum Spielen. Wie viel mehrere Welten zugleich brauchen, ist nicht gemessen.
4. **Zusammenspiel.** Wesen, Materie und Weltwechsel sind einzeln geprüft. Ein Schwarm, der in einer fremden Welt eine Wand einreißt, wurde noch nicht als Ganzes gespielt.

## Rohdaten

Die Messreihen erzeugen die Spielteile `matterbench` (Materie, Mengen, Nachladen, Planeten) und `farout` (große Entfernungen). Sie lassen sich auf jedem Windows-PC mit dem Spiel wiederholen. Die Tabellen des letzten Laufs: [Techniken](daten/techniken.csv), [Mengen](daten/viele_kloetze.csv), [Nachladen](daten/nachladen.csv), [Simulation](daten/simulation.csv), [Entfernung](daten/abstand_nullpunkt.csv).
