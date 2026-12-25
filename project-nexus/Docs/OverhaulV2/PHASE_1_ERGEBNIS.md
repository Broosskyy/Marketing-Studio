# Phase 1: Was fertig ist und was nicht

Version 0.3.0, 25. Dezember 2026. Gemessen auf **einem** unveränderten Windows-Build (Stand `93b6a30`), auf einem PC mit RTX 5060. „Vorher“ ist je nach Zeile 0.2.3 oder 0.2.4, weil dort zuerst gemessen wurde.

**Noch nichts davon hat ein Mensch abgenommen.** Messungen zeigen, dass etwas stimmt, nicht dass es sich gut anfühlt.

## Kurz

- **Alles aus Phase 1 ist im Spiel und gemessen**, bis auf Android. Dort fehlt das Bauwerkzeug von Unity auf diesem PC.
- **1.623 von 1.647 Prüfungen bestehen**, in 68 Teilen. Dazu 278 von 278 Einheitentests. Die 24 anderen stehen [unten](#alle-24-nicht-bestandenen-prüfungen) einzeln.
- **Die größten Fortschritte:** Füße rutschen kaum noch (48,1 → 2,4 %), keine der 145 Ansichten ist mehr zu dunkel (vorher 41), die Kamera springt auf derselben Strecke 2-mal statt 188-mal.
- **Die größten Lücken:** BASALT hält fünf Waffen noch nicht sauber, Füße sinken auf unebenem Boden ein, nachts sind Gegner an einigen Orten schlecht zu sehen, in engen Innenräumen springt die Kamera noch vereinzelt.

## Umgesetzt

| Bereich | Was sich geändert hat | Vorher | Jetzt |
|---|---|---:|---:|
| Bewegung | Füße bleiben stehen, acht Richtungen, eigene Schritte für Juno, HALCYON und BASALT | 48,1 % Rutschen, mittlerer Wert | 2,4 % |
| Bewegung | seitlich gehen beim Zielen | 116 % Rutschen | 2 bis 3 % |
| Waffen | Waffe liegt in der Hand statt schräg darin, zweite Hand am Schaft, sichtbares Nachladen, Tragen am Rücken und an der Hüfte | bis 64° schräg in der Hand | höchstens 7,9° schräg. 737 von 759 Haltungen halten alle Grenzwerte |
| Nahkampf | der Treffer kommt von der sichtbaren Klinge | nicht gemessen | alle 96 Schläge treffen, niemand hinter dem Helden wird getroffen |
| Licht | Nacht heller, eigenes Licht in jedem Innenraum | 41 von 145 Ansichten zu dunkel (0.2.4) | 0 von 145 |
| Kamera | weicht Wänden seitlich aus, wartet bei großen Gegnern, statt vor sie zu springen, zeichnet den eigenen Körper dünn, wenn hinter ihm kein Platz ist | 188 Sprünge über 0,5 m, Linse in 4,1 % der Bilder in Wand oder Figur | 2 Sprünge, Linse in 9 von 48.666 Bildern |
| Steuerung | alle Tasten umbelegbar, getrennte Empfindlichkeiten, Vibration | sieben Fehler | behoben, je mit Prüfung |
| Kampf | Gegner reagieren nach Richtung und Wucht, gemeinsame Zeichen vor einem Angriff, Bild, Ton und Schaden gleichzeitig | – | Trefferwirkung 30 von 30 Prüfungen, Explosionen 7 von 7, Zeichen vor Angriffen 20 von 21 |
| Ton | Schritte nach Boden und Körper, Wände dämpfen, Treffer nach Material | – | 28 von 28 Prüfungen, nichts übersteuert |
| Texte | ganzes Spiel deutsch und englisch, nichts abgeschnitten | – | 90 von 90 Prüfungen in beiden Sprachen |
| Atelier | Prüfstand für Gang, Griffe, Licht und Vergleich nebeneinander | – | vorhanden |

**Dabei gefundene alte Fehler, jetzt behoben:** Das Untergeschoss begann in einer Säule. Gefallene Gegner konnten einen Fehler auslösen. Nach einem Ortswechsel blieb die alte Blickrichtung. Eine geänderte Taste war nach dem Neustart wieder die alte. Wurde ein Gegner betäubt, während sein Geschoss schon flog, verschwand der Warnkreis, und das Geschoss traf ohne Warnung.

## Nur vorbereitet, im Spiel noch nicht wirksam

| Was | Stand |
|---|---|
| Android | Einstellungen, Bedienung und Bauweg geschrieben. **Es gibt keine APK**, Unitys Android-Modul ist nicht installiert ([Android](ANDROID_BUILD_AND_MOBILE.md)) |
| Verwandlungen für beliebige Formen | Regeln und Einheitentests fertig, nicht mit dem Spiel verbunden ([Verwandlungen](TRANSFORMATION_ARCHITECTURE.md)) |
| 88 Wesen, 12 Universen, 12 Regionen, 6 Einstiege | Entwürfe als Bild und Text, nichts davon ist gebaut |
| Ein Bewegungskern für Kampagne und Online | Kampagne nutzt den neuen, Online den alten |

## Die sieben Piloten

Kleine Versuche im Atelier, kein fertiger Inhalt: [Ergebnisse](MULTIVERSE_PILOT_PROJECTS.md). Fünf Antworten sind ein klares Ja in einem begrenzten Rahmen. Pilot E braucht dein Auge. Pilot G trägt bis 12 m sauber, bei 30 m wird der Lauf unruhig.

## Geprüft

Alle Teile liefen auf demselben Build. Seit dem Bauen um 04:25 Uhr wurde keine seiner 168 Dateien verändert.

| Bereich | Teile | bestanden | nicht bestanden |
|---|---:|---:|---:|
| Orte und Welt | 6 | 170 | 0 |
| Kampagne | 8 | 423 | 0 |
| Kampf und Kräfte | 10 | 239 | 2 |
| Bewegung und Körper | 6 | 32 | 3 |
| Waffenhaltung | 5 | 39 | 10 |
| Licht und Bild | 6 | 21 | 1 |
| Kamera und Steuerung | 6 | 187 | 8 |
| Freies Spiel, Menüs, Texte, Ton | 7 | 192 | 0 |
| Bedienung am Handy, auf dem PC nachgestellt | 4 | 112 | 0 |
| Online auf einem Rechner | 1 | 41 | 0 |
| Piloten | 9 | 167 | 0 |
| **Zusammen** | **68** | **1.623** | **24** |

**Was diese Zahlen bedeuten:** Das Spiel funktioniert technisch, und die Messwerte stimmen bis auf die genannten Ausnahmen. Ob es sich gut anfühlt, verständlich und überzeugend ist, sagt kein Test. Der Unterschied steht je Bereich in [QUALITY_GATES.md](QUALITY_GATES.md).

### Alle 24 nicht bestandenen Prüfungen

| Anzahl | Bereich | Was | Gemessen | Grenze |
|---:|---|---|---|---|
| 1 | Bewegung | Füße sinken auf unebenem Boden und Treppen ein | bis 3,5 cm | 1 cm |
| 1 | Bewegung | Unterschenkel ruckt beim schnellen Tempowechsel (BASALT, ein Passant) | 3.242 °/s | das Tempo der normalen Bewegung, 2.584 °/s |
| 1 | Bewegung | HALCYON federt kaum mehr als BASALT | 42 zu 38 % in der Luft | 5 Punkte Abstand |
| 6 | Waffen | BASALT: GRAVEL, LONGSHORE, ARCLIGHT und TRIAD Form 2 stecken im Arm, LARK in zwei Fassungen beim Betrachten verdreht | bis 41 mm, 64° | 10 mm, 60° |
| 2 | Waffen | Juno: GRAVEL beim Zielen nach unten, LONGSHORE im Sprint | 16,5 und 11,8 mm | 10 mm |
| 1 | Waffen | HALCYON: linke Hand verliert die Pumpe der GRAVEL beim Ausweichen und Springen | 29 mm | 20 mm |
| 1 | Waffen | Rechenzeit des Griffs je Figur und Bild | 153 µs | 150 µs |
| 1 | Licht | Gegner heben sich in 15 von 108 Ansichten zu wenig ab, elf davon nachts | – | alle |
| 5 | Kamera | Baumstämme, Hausecken und Möbel verdecken die Figur kurz | 98,7 bis knapp 99,5 % zu sehen | 99,5 % |
| 1 | Kamera | Linse steckt am Tresen im Markt in der Wand (BASALT) | 8 von 3.874 Bildern | 0 |
| 1 | Kamera | Sprünge zwischen den Automaten der Spielhalle (BASALT) | 2, höchstens 1,16 m | 0,5 m |
| 1 | Kamera | Linse einmal im Körper des Riesenbosses | 1 von 2.632 Bildern | 0 |
| 1 | Kampf | Granate des Engineers explodiert zu früh nach dem Warnkreis | 0,44 s | 0,70 s |
| 1 | Kampf | Abrollen nach hartem Aufprall endet im Stand | 0 m/s | über 5 m/s |

### Knappe Teile, auf demselben Build wiederholt

Die Zahlen oben sind immer die des ersten Laufs. Eine Wiederholung macht keine nicht bestandene Prüfung ungeschehen.

| Teil | Wiederholung | Befund |
|---|---|---|
| Kampfbewegungen, Landung | zweimal wieder nicht bestanden | Fehler der Prüfung, nicht des Spiels: Der Held landete am Rand des Brunnens. Auf freiem Platz besteht sie und er rollt mit 6,7 m/s weiter, gezeigt auf einem getrennten Testbuild mit anderem Startpunkt |
| Zeichen vor Angriffen | 19 und 20 von 21 | Alle Angriffe waren angekündigt. Die Granate explodierte wieder nach 0,42 s, dazu galten Regengeschosse des Riesenbosses als zu kurz angekündigt. Bei den Regengeschossen ist es ein Fehler der Prüfung: Sie räumt am Ende alle Geschosse aus der Luft und zählt deren Warnkreise mit. Bei der Granate ist dieselbe Ursache wahrscheinlich, aber nicht belegt, in vier Läufen des Testbuilds kam sie nicht mehr vor. In einem Lauf setzte der Riesenboss seinen Sturmangriff in 260 Sekunden nie ein |
| Kamera in Räumen | zweimal 19 statt 20 von 23 | einmal ein Sprung von 0,99 m beim Wandlauf an einem Kiosk, danach keiner. Die Linse steckte in 7 und 13 von rund 14.000 Bildern in einer Wand |
| Kamera im Kampf | 38 und 36 statt 38 von 39 | einmal ein Sprung von 0,86 m an einer Laterne, danach keiner. Direkt unter dem Riesenboss war die Figur einmal nur in 94,4 % der Bilder zu sehen |

## Nicht geprüft

- **Kein Mensch** hat Gefühl, Klang oder Verständlichkeit beurteilt.
- **Kein Handy**, weder Bedienung noch Leistung.
- **Kein anderer PC** und keine andere Grafikkarte.
- Online lief nur auf einem Rechner, nie über ein echtes Netz.

## Leistung

Gemessen am 25. Dezember 2026 auf einer GeForce RTX 5060 in 1920 × 1080 ohne V-Sync. Beide Versionen liefen abwechselnd, sonst lief nichts am PC. Der Testbot spielt in beiden Versionen denselben Ablauf, in 0.3.0 mit einigen Prüfungen mehr. Kämpfe verlaufen jedes Mal etwas anders.

**Stufe Hoch, das Ziel** (95 % der Bilder unter 16,7 ms, 99 % unter 25 ms): in den drei gemessenen Bereichen erreicht.

| Bereich, Stufe Hoch | Läufe | Median | p95 | p99 |
|---|---|---|---|---|
| Stadt | 2 | 4,1 ms | 8,2 ms | 12,8 ms |
| Orte und Innenräume | 2 | 5,3 ms | 11,3 ms | 14,3 ms |
| Eröffnung mit Flug und Boss Mawgrid | 2 | 8,1 ms | 11,5 ms | 15,0 ms |

**Stufe Ultra, 0.2.4 gegen 0.3.0**

| Bereich | Läufe je Version | Median 0.2.4 | Median 0.3.0 | p95 0.2.4 | p95 0.3.0 | p99 0.2.4 | p99 0.3.0 |
|---|---|---|---|---|---|---|---|
| Stadt | 3 | 4,1 ms | 4,6 ms | 9,9 ms | 10,0 ms | 13,6 ms | 14,9 ms |
| Orte und Innenräume | 3 | 6,0 ms | 6,2 ms | 14,2 ms | 14,6 ms | 18,7 ms | 19,4 ms |
| Eröffnung mit Flug und Boss Mawgrid | 3 | 8,4 ms | 9,1 ms | 17,9 ms | 16,7 ms | 21,6 ms | 20,9 ms |
| Waffen, Fähigkeiten, Fahrzeuge | 1 | 7,4 ms | 8,6 ms | 9,2 ms | 10,2 ms | 16,3 ms | 18,2 ms |
| Truppenkampf | 1 | 8,4 ms | 8,8 ms | 11,9 ms | 12,2 ms | 18,7 ms | 18,2 ms |
| Duell mit dem Postmeister | 1 | 10,0 ms | 10,4 ms | 16,2 ms | 15,1 ms | 20,6 ms | 19,3 ms |
| Kapitel 3 | 1 | 7,8 ms | 7,6 ms | 18,2 ms | 18,7 ms | 21,7 ms | 22,5 ms |
| Atelier, Laden neuer Modelle (andere Menge, siehe unten) | 3 | 4,0 ms | 4,3 ms | 6,6 ms | 7,0 ms | 56,1 ms | 82,4 ms |

0.3.0 kostet auf Ultra im Median bis zu 1,2 ms mehr je Bild. **Beim Modellwechsel im Atelier ruckelt es weiter,** mit 82 ms über der Grenze von 50 ms. Ob es schlimmer ist als in 0.2.4, ist offen: Dort lud die Prüfung 249 Einträge, jetzt sind es 341. Alle sieben Stufen in der Stadt stehen in [CORE_GAMEPLAY_QUALITY.md](CORE_GAMEPLAY_QUALITY.md#leistung).

## Restprobleme

Mit Folgen für dich als Spieler und sortiert nach 0.3.1 und 0.4.0: [OFFENE_PUNKTE.md](OFFENE_PUNKTE.md).

**Am Spiel**

- Die nicht bestandenen Prüfungen aus der Tabelle oben.
- **Einzelne Kamerasprünge** in engen Innenräumen und Kämpfen, bis rund einen Meter und fast nie an derselben Stelle.
- **Direkt unter dem Riesenboss** drückt sein Bauch die Kamera zu nah an die Figur.
- **Der Mech Colossus** läuft mit der Körpermitte bis an Hauswände. Dort kann die Kamera stecken bleiben oder springen.
- Arme und Finger wirken beim Zielen gestreckt, vor allem bei Juno. Dafür gibt es keinen Grenzwert.
- Von den Gegnern hält der Breacher die Schrotflinte fast senkrecht, und der Engineer senkt die Pistole beim Zielen.
- Beim Wechseln der Modelle im Atelier ruckelt das Spiel.
- Der Spielbeginn ist noch der alte und erklärt zu viel auf einmal. Der neue hängt an deiner Entscheidung.

**An den Piloten**

- Der Riese von 30 m läuft unruhig, sauber ist es bis 12 m.
- Pilot B: Ein Wesen macht dreimal so viel Schaden wie die anderen. Die kleine Finsternis sieht aus wie eine aufgeklebte Scheibe.
- Pilot E: Der Schwarm und das Wasserwesen heben sich zu wenig vom Hintergrund ab.

**An den Entwürfen**

- Zehn Bilder sind schwach und sollten vor einer Entscheidung neu entstehen: bei den Welten Flut, Quer, Brücke, Ahm, Sonnenkai und Eisfjord, bei den Einstiegen vier Einzelbilder.

**Am Werkzeug**

- Neue 3D-Modelle lassen sich auf diesem PC nicht erzeugen, weil Windows Blender blockiert.

## Braucht deine Freigabe

Schritt für Schritt steht das in [deiner Abnahmeliste](ABNAHME.md).

1. **Die fünf Entscheidungen von Halt 1:** Geschichte, Bildsprache, erste drei Wesen, zweite Welt, Spielbeginn → [ENTSCHEIDUNGEN_HALT_1.md](ENTSCHEIDUNGEN_HALT_1.md)
2. **Gefühl von Bewegung, Kampf und Kamera:** selbst spielen, am besten mit Juno, HALCYON und BASALT nacheinander
3. **Klang:** anhören
4. **Android-Modul installieren:** braucht deine Administrator-Bestätigung

## Wie es weitergeht

Größere neue Inhalte ruhen jetzt. Die nächste Phase richtet sich nach deiner Abnahme mit Augen und Händen, nicht nach Messwerten.

## Wo was liegt

| Verlangt | Wo |
|---|---|
| Waffen: Übersicht und Matrix, wer was halten kann | [WEAPON_GRIP_AUDIT.md](WEAPON_GRIP_AUDIT.md) |
| Vergleich Bewegung | [MOVEMENT_AND_ANIMATION_OVERHAUL.md](MOVEMENT_AND_ANIMATION_OVERHAUL.md) |
| Vergleich Licht | [LIGHTING_AND_GRAPHICS_OVERHAUL.md](LIGHTING_AND_GRAPHICS_OVERHAUL.md) |
| Vergleich Kamera, Steuerung | [CORE_GAMEPLAY_QUALITY.md](CORE_GAMEPLAY_QUALITY.md) |
| Wesen | [CHARACTER_DIVERSITY_CATALOG.md](CHARACTER_DIVERSITY_CATALOG.md), [Bögen](figuren/uebersicht_1.jpg) |
| Welten | [WORLD_AND_REGION_CONCEPTS.md](WORLD_AND_REGION_CONCEPTS.md), [Bogen](welten/bogen_universen.jpg) |
| Einstiege | [NEW_PLAYER_EXPERIENCE.md](NEW_PLAYER_EXPERIENCE.md), [Bogen](einstiege/bogen_einstiege.jpg) |
| Gesamtplan | [MASTERPLAN.md](MASTERPLAN.md) |
| Offene Punkte für 0.3.1 und 0.4.0 | [OFFENE_PUNKTE.md](OFFENE_PUNKTE.md) |
| Alle Berichte und Messwerte | [Rohdaten](daten/pruefung_0.3.0/LIESMICH.md) |
| Windows-Build, Tester-ZIP, Videos | auf dem PC des Besitzers, nicht im Repository (zu groß) |
