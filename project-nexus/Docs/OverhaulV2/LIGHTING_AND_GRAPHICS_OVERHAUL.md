# Licht und Grafik

Gemessen im echten Windows-Build, Profil *Ultra*, 29 Orte zu fünf Uhrzeiten, dieselben Kameras vorher und nachher. Wert = mittlere Helligkeit (Median) von 0 bis 255. Unter 40 erkennt man Wege und Gegner nur noch schwer.

<!-- 0.3 -->
## Ergebnis in 0.3

**49 zu dunkle Ansichten in 0.2.3, 41 in 0.2.4, 0 in 0.3**, jeweils von 145. Mehr als 30 % fast schwarze Fläche haben noch 2 statt 52 Ansichten.

| Ort | 13 Uhr 0.2.3 | 13 Uhr 0.3 | 22 Uhr 0.2.3 | 22 Uhr 0.2.4 | 22 Uhr 0.3 | fast schwarz 22 Uhr, 0.3 |
|---|---:|---:|---:|---:|---:|---:|
| Concord-Platz | 156 | 148 | 26 | 38 | 69 | 3 % |
| Altstadt | 160 | 153 | 16 | 20 | 49 | 8 % |
| Wohnblöcke | 155 | 146 | 34 | 22 | 61 | 8 % |
| Bahnhofsplatz | 118 | 124 | 34 | 32 | 70 | 23 % |
| Hafen | 97 | 121 | 16 | 18 | 54 | 10 % |
| Zollhof | 128 | 131 | 21 | 18 | 53 | 4 % |
| Werke | 150 | 148 | 18 | 24 | 51 | 16 % |
| Technikviertel | 173 | 159 | 52 | 36 | 68 | 5 % |
| Straße vor der Wohnung | 56 | 76 | 15 | 5 | 44 | 32 % |
| Wildnis | 134 | 129 | 19 | 27 | 58 | 2 % |
| Schlucht, Eingang | 121 | 129 | 9 | 9 | 55 | 1 % |
| Schlucht, Lager | 138 | 134 | 8 | 7 | 44 | 3 % |
| Paketgarage | 101 | 98 | 76 | 77 | 89 | 4 % |
| Spielhalle | 60 | 61 | 36 | 26 | 55 | 22 % |
| Laden | 93 | 87 | 24 | 26 | 67 | 6 % |
| Wohnung | 61 | 75 | 52 | 48 | 61 | 3 % |
| Teehaus | 57 | 56 | 49 | 51 | 47 | 26 % |
| Zollamt | 49 | 64 | 36 | 30 | 50 | 4 % |
| Tresor | 51 | 66 | 35 | 40 | 60 | 31 % |
| Bahnhofshalle | 95 | 101 | 15 | 19 | 81 | 7 % |
| Bahnsteig | 29 | 74 | 7 | 4 | 55 | 18 % |
| Labor | 141 | 110 | 77 | 64 | 90 | 6 % |
| Gießerei | 19 | 95 | 3 | 5 | 73 | 13 % |
| Kuppel | 32 | 66 | 5 | 4 | 48 | 2 % |
| Metro | 65 | 74 | 34 | 67 | 74 | 2 % |
| Undercroft, Eingang | 46 | 58 | 11 | 44 | 58 | 21 % |
| Undercroft, Ventil | 46 | 54 | 6 | 55 | 54 | 2 % |
| Undercroft, Spiegel | 38 | 47 | 7 | 35 | 46 | 23 % |
| Undercroft, Maschine | 54 | 55 | 15 | 55 | 55 | 12 % |

Rohdaten: [0.2.3](daten/light_vorher.csv), [0.2.4](daten/light_nachher_0.2.4.csv), [0.3](daten/light_0.3.csv).

**Noch nicht erreicht:**

- **Gegner heben sich nicht überall ab:** In 93 von 108 Ansichten ist der Unterschied zum Hintergrund groß genug, in 15 nicht. Elf davon sind nachts um 22 Uhr: Concord-Platz, Altstadt, Wohnblöcke, Hafen, Zollhof, das Lager in der Schlucht, das Dach der Post und die Bahnhofshalle. Am Tag betrifft es einzelne Ansichten in den Wohnblöcken, im Lager, in der Bahnhofshalle und in der Kuppel. Von Lauf zu Lauf wechseln einige davon, die Zahl blieb zweimal bei 15.
  **In 0.3.1 verbessert:** Nachts bekommen Figuren im Freien mehr Licht und eine hellere Kante, die Umgebung bleibt gleich. Auf demselben Build verglichen, jetzt ohne die Motte im Bild, die vorher vor dem Gegner herumflog:

  | | ohne das Zusatzlicht | 0.3.1 |
  |---|---|---|
  | alle Ansichten | 95 von 108 | **98 von 108** |
  | nur nachts | 26 von 36 | **30 von 36** |

  Offen sind nachts noch Concord-Platz, Zollhof und Dach der Post auf 15 m, das Werk auf 15 und 30 m sowie zu jeder Uhrzeit die Bahnhofshalle auf 5 m. Zwischen zwei Durchgängen schwankt das Ergebnis um etwa eine Ansicht.
- **Drei Orte haben nachts noch große dunkle Flächen:** Straße vor der Wohnung 32 %, Tresor 31 %, Teehaus 26 %. Der Grenzwert liegt bei 35 %.

Im Grenzwert sind außerdem 134 weitere Ansichten, die nicht zur Vergleichsreihe gehören.
<!-- /0.3 -->

## Ergebnis

**49 von 145 Ansichten waren zu dunkel, in 0.2.4 sind es 41.** Der Unterschied kommt vom behobenen Fehler unter der Stadt. Alles andere ist noch so dunkel wie vorher und wird in Phase 1 bearbeitet. Kleine Unterschiede bei den übrigen Orten sind Schwankungen durch Wolken, Verkehr und Leuchtbilder, keine Verbesserung.

| Ort | 13 Uhr | 17:24 | 22 Uhr vorher | 22 Uhr in 0.2.4 | nahezu schwarz, 22 Uhr |
|---|---:|---:|---:|---:|---:|
| Concord-Platz | 156 | 145 | 26 | 38 | 34 % |
| Altstadt | 161 | 119 | 16 | 20 | 66 % |
| Wohnblöcke | 153 | 69 | 34 | 22 | 56 % |
| Bahnhofsplatz | 115 | 121 | 34 | 32 | 45 % |
| Hafen | 102 | 76 | 16 | 18 | 78 % |
| Zollhof | 126 | 75 | 21 | 18 | 84 % |
| Werke | 152 | 71 | 18 | 24 | 57 % |
| Technikviertel | 176 | 165 | 52 | 36 | 38 % |
| Straße vor der Wohnung | 51 | 57 | 15 | 5 | 80 % |
| Wildnis | 134 | 108 | 19 | 27 | 48 % |
| Schlucht, Eingang | 123 | 99 | 9 | 9 | 90 % |
| Schlucht, Lager | 138 | 102 | 8 | 7 | 88 % |
| Paketgarage | 105 | 109 | 76 | 77 | 16 % |
| Spielhalle | 91 | 58 | 36 | 26 | 50 % |
| Laden | 96 | 96 | 24 | 26 | 49 % |
| Wohnung | 58 | 64 | 52 | 48 | 36 % |
| Teehaus | 58 | 58 | 49 | 51 | 33 % |
| Zollamt | 49 | 52 | 36 | 30 | 43 % |
| Tresor | 46 | 48 | 35 | 40 | 45 % |
| Bahnhofshalle | 95 | 65 | 15 | 19 | 65 % |
| Bahnsteig | 27 | 28 | 7 | 4 | 82 % |
| Labor | 136 | 127 | 77 | 64 | 22 % |
| Gießerei | 22 | 27 | 3 | 5 | 93 % |
| Kuppel | 34 | 37 | 5 | 4 | 76 % |
| Metro | 67 | 67 | 34 | 67 | 22 % |
| Undercroft, Eingang | 55 | 44 | 11 | **44** | 23 % |
| Undercroft, Ventil | 55 | 55 | 6 | **55** | 6 % |
| Undercroft, Spiegel | 35 | 35 | 7 | **35** | 34 % |
| Undercroft, Maschine | 54 | 54 | 15 | **55** | 16 % |

Tabellen: [vorher](daten/light_vorher.csv), [0.2.4](daten/light_nachher_0.2.4.csv). Bilder: [vorher](bilder/licht_vorher.jpg), [0.2.4](bilder/licht_nachher_0.2.4.jpg). Spalten in den Bildern: 9, 13, 17:24, 19:18 und 22 Uhr.

![Unter der Stadt, vorher und nachher](bilder/licht_undercroft_vergleich.jpg)

## Vier getrennte Probleme

| Problem | Beispiele | Ursache |
|---|---|---|
| **1. Unter der Stadt wird es Nacht** | Undercroft 22 Uhr: 6 bis 15 | Umgebungslicht kam vom Himmel. **Behoben** |
| **2. Innenräume hängen am Himmel** | Gießerei 3, Kuppel 5, Bahnsteig 7 | gleiches Umgebungslicht für drinnen und draußen, einzelne Lampen müssen alles allein leisten |
| **3. Nächte ohne Lesbarkeit** | Schlucht 8 bis 9, Straße vor der Wohnung 15, Altstadt 16 | Mondlicht schwach, wenige Lampen, Farben fallen ins Schwarze |
| **4. Senkrechte Flächen am Tag** | Häuserfronten im Gegenlicht | kaum zurückgeworfenes Licht vom Boden |

Gießerei, Kuppel und Bahnsteig sind auch **mittags** zu dunkel (22 bis 34). Das ist also kein reines Nachtproblem.

## Warum nicht einfach heller?

Ein Regler für alles würde die Nacht grau und den Tag ausgewaschen machen. Der Platz erreicht mittags schon 156. Deshalb gibt es in 0.2.4 zwar einen Regler „Helligkeit“, der dunkle Stellen anhebt. Gemessen in der Wohnung: Bei 70, 100 und 150 % liegt die Mitte des Bildes bei 32, 68 und 112, die hellen Stellen bleiben bei 211 bis 214. Er ist aber eine Hilfe für verschiedene Bildschirme und **kein Ersatz** für gutes Licht.

## Zielbild je Stimmung

| Stimmung | Grundton | Hauptlicht | Schatten | Median |
|---|---|---|---|---:|
| Meridian Nachmittag | honiggelb | Sonne | blaugrau, durchsichtig | 100 bis 150 |
| Meridian Nacht | tiefblau mit warmen Inseln | Fenster, Laternen | blau statt schwarz | 45 bis 65 |
| Innen, bewohnt | warm | Lampen, Fenster | weich | 60 bis 100 |
| Innen, Industrie | kühl mit Glut | Öfen, Oberlicht | kräftig, lesbar | 45 bis 70 |
| Unter der Stadt | grünblau | Lampen am Weg | tief abseits des Weges | 45 bis 65 |
| Harrenmark | grün-gold | hohe Sonne, Wolken | hell und kühl | 120 bis 165 |
| Kharst | kupfern | Glut und Tageslichtschacht | rotbraun | 60 bis 90 |
| Corrow | bunt | Leuchttafeln | nass, spiegelnd | 60 bis 90 |

**Nachtregel:** Dunkel heißt blau, nicht schwarz. Wege, Kanten und Gegner bekommen immer Licht, die Tiefe des Bildes darf dunkel bleiben.

## Technik

| Verfahren | Entscheidung |
|---|---|
| **Adaptive Probe Volumes** (Unity 6, URP) | **zuerst als Versuch in der Gießerei.** Die Welt wird beim Start aus Daten aufgebaut, Sonden müssen aber vorberechnet werden. Ob das zusammenpasst, muss der Versuch zeigen |
| Eigene Lichtzonen | **sicherer Weg.** Je Raum Umgebungslicht von oben, Seite und unten mit weichem Übergang. Läuft überall, auch auf dem Handy |
| Rücklicht vom Boden | günstig im Shader, löst Problem 4 |
| Lampen | Vorrat nach Wichtigkeit statt fester Reihe, die zwei bis vier nächsten mit Schatten ab *Ultra* |
| Anpassung an Helligkeit | langsam und eng begrenzt, sonst pumpt das Bild im Kampf |
| Gegnerkanten | feine Aufhellung am Rand, nur bei Nacht und innen |

Zuerst Lichtzonen, Sonden nur, wenn der Versuch deutlich besser aussieht.

## Arbeitspakete

| Paket | Inhalt | Umfang |
|---|---|---|
| L1 | Lichtzonen für alle Innenräume, Gießerei, Kuppel und Bahnsteig zuerst | L |
| L2 | Nacht: Mond, Laternen, Fenster, Farbe der Schatten in allen Vierteln und der Schlucht | M |
| L3 | Lampenvorrat, Schatten von Lampen, Profil-Einstellungen wirksam und geprüft | M |
| L4 | Rücklicht vom Boden, Häuserfronten am Tag | M |
| L5 | Lesbarkeit: Gegnerkanten, ruhigerer Rissboden, Angriffsankündigungen | S |
| L6 | Oberflächen: Materialien der Hauptwege, nasse Stellen, Pflanzen | L, Phase 4 und 8 |
| L7 | Prüfteil für Sichtbarkeit: Gegner in 5, 15 und 30 m Entfernung gegen den Hintergrund | S, **zuerst** |

## Noch nicht gemessen

Dächer, Bossarenen im Kampf, Flug, Charaktereditor, Atelier und 4K. L7 nimmt sie auf. Alle Werte stammen von einem Rechner und einem Profil.

## Abnahme

Schwellen in [QUALITY_GATES.md](QUALITY_GATES.md). Zusätzlich siehst du dir je Ort ein Bild bei Tag und Nacht an. Erst danach gilt ein Ort als fertig.
