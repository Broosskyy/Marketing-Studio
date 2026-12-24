# Welten erschaffen und zerstören: vom Hammer bis zum Planeten

Stand 24. Dezember 2026. Zeichen ① bis ⑦ wie im [Masterplan](MASTERPLAN.md). Wie Welten zusammenhängen, steht in [WORLD_AND_DIMENSION_ARCHITECTURE.md](WORLD_AND_DIMENSION_ARCHITECTURE.md), wem was gehört und Streitfälle in [MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md](MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md#veränderbare-welten). *gemessen* und *überlegt* wie dort erklärt: gemessen auf einem PC neben anderer Arbeit, nichts auf einem Handy.

## Kurzfassung

1. **Alles ist Stoff mit Gewicht und Härte, und nichts entsteht aus nichts.** Pilot D: Ein Turm wird gebrochen, fällt, wird gesammelt und ist danach Brücke und Mauer. Aus einer Kupfersäule wird ein Hammer. Am Ende stimmt die Bilanz auf das Gramm, und alles lässt sich in 13 ms zurücknehmen.
2. **Drei Techniken, jede für ihren Zweck.** Glatte Oberfläche für Landschaft, Klötze für Gebautes und Klotzwelten, vorbereitete Bruchstücke für besondere Bauteile. Die ersten beiden teilen Daten, Regeln und Speicher.
3. **Ein Eingriff ist winzig im Netz**: Der Wunsch eines Spielers misst 17 Byte. Die geänderten Zellen eines Schlags von 2,2 m Radius messen im Mittel 51 (Klötze) bis 157 Byte (glatt), im Speicher bleiben 1,6 bis 2,9 Byte je Zelle.
4. **Ab einem Kilometer wird nicht mehr gegraben, sondern gerechnet.** Ein Planet aus Metern wäre unbezahlbar, ein Planet aus Zahlen passt in 33,3 KB.
5. **Niemand kann fremden Fortschritt zerstören**, weil jede Änderung Besitzer, Erlaubnis und Rückweg hat.

## Welche Technik wofür

Die Messwerte dazu stehen in [Pilot D](daten/pilot_D.md). Empfehlung:

| Wofür | Technik | Warum |
|---|---|---|
| Boden, Höhlen, Berge, Wasserflächen | **glatte Oberfläche aus Füllständen** | sieht nach Landschaft aus, selbe Daten und Regeln wie Klötze |
| Klotzwelten, Gebautes nach Raster | **Klötze** | klare Kanten, zählbar, ein Drittel der Daten je Schlag (51 statt 157 Byte) |
| Türen, Säulen, Glas, Möbel, besondere Mauern | **vorbereitete Bruchstücke** | schönster Bruch und kleinste Nachricht, aber nur vorher Festgelegtes bricht, und es wächst nichts Neues daraus |
| Alles in der Ferne | fertiges Bild der Landschaft, Änderungen als grobe Stufe | siehe Architektur |

Klötze und glatte Oberfläche teilen **einen** Kern: gleiche Stoffe, gleiche Speicherung, gleiche Prüfung. Nur das Zeichnen ist verschieden. Der alte Terrassen-Code ist darin aufgegangen, alte Spielstände laden unverändert.

## Alle Ebenen

Aufwand: **S** Tage, **M** Wochen, **L** Monate, **XL** ein Jahr und mehr, für ein kleines Team mit den heutigen Werkzeugen. Größen je Vorgang.

### Gegenstände

| Was man tut | Technik | Daten | Zu mehreren | Stufe | Aufwand |
|---|---|---|---|:-:|:-:|
| herstellen, Waffen schaffen | Form × Stoff: Gewicht, Tempo und Schaden folgen aus dem Stoff | 15 bis 25 Byte je Ding | Server bucht Stoff ab und Ding zu, in einem Schritt | ④ drei Formen | S |
| zerlegen | gibt genau den Stoff zurück | 0, Buchung | wie oben | ④ Kern | S |
| Stoffe verbinden, verwandeln | Hitze, Kälte, Druck: Erde wird Ziegel, Sand wird Glas | wie ein Eingriff | wie ein Eingriff | ④ | M für viele Rezepte |
| Rüstungen | dieselbe Regel auf Plätzen des Körpers statt in der Hand | wie Ding | Werte prüft der Server | ⑤ nach Pilot E | M |
| Artefakte verändern | Eigenschaften anhängen, begrenzte Zahl je Ding | 10 bis 40 Byte | Herkunft bleibt lesbar | ⑤ | M |
| frei geformte Dinge | eigene kleine Zellen, daraus Gewicht und Schwerpunkt | 0,2 bis 2 KB | Form wird gemeldet und geprüft wie ein Bild | ⑥ | L |

### Gebäude

| Was man tut | Technik | Daten | Zu mehreren | Stufe | Aufwand |
|---|---|---|---|:-:|:-:|
| Mauer, Brücke, Treppe, Unterstand | Bauformen aus Zellen | 17 bis 18 Byte Wunsch | Grundstück oder offenes Land | ④ sechs Formen | S |
| Häuser, Basen | Formen, dazu feine Teile (Türen, Fenster) als feste Modelle auf dem Raster | 1 bis 20 KB je Haus, überlegt | Rechte je Person | ⑤ | L |
| umbauen | dieselben Eingriffe, eigener Rückweg | wie Eingriff | letzter eigener Schritt rückgängig | ④ | S |
| Befestigungen | Härte des Stoffs entscheidet | – | Kampfregeln je Fläche | ⑤ | M |
| Maschinen | Teile mit Anschluss für Kraft, Wasser, Licht. Gerechnet wird das Netz, nicht jedes Zahnrad | 0,1 bis 1 KB je Maschine | Server rechnet in groben Schritten | ⑤ | L |
| beschädigen, einstürzen | Was keinen Halt mehr hat, fällt als Ganzes und wird Schutt | 51 bis 157 Byte je Schlag | nur wo erlaubt | ④ | S |
| echte Statik (Last, Biegung) | Kraftfluss durch das Gebäude | – | muss überall gleich rechnen | ⑦ | L |

### Landschaften

| Was man tut | Technik | Daten | Zu mehreren | Stufe | Aufwand |
|---|---|---|---|:-:|:-:|
| abbauen, Höhlen graben, Hügel formen | Füllstände, bis 2000 Zellen je Eingriff | 1,6 bis 2,9 Byte je Zelle gespeichert | Tempo 250 Zellen je Sekunde | ④ | S |
| **Berge** formen | grobe Stufe mit 4- bis 16-m-Zellen, feine Zellen erst beim Hingehen | 10 bis 200 KB je Berg, überlegt | nur eigene Welt oder gemeinsames Vorhaben | ⑤ | L |
| Vegetation | Pflanzen als Punkte mit Alter. Wachstum wird beim Hinsehen nachgerechnet | 4 bis 8 Byte je Pflanze | Eigentum folgt dem Boden | ⑤ | M |
| Wasser | See und Fluss als Höhenfeld in 1- bis 4-m-Zellen | 2 Byte je Zelle | Server rechnet grob, Bild fein | ⑤ | L |
| Wasser, das jeden Hohlraum füllt | Zellen mit Fluss | sehr viel | schwer gleich zu halten | ⑦ | XL |
| heilen | Rückspulen des Tagebuchs, oder Zeit | nur das Tagebuch | siehe Schutz | ④ | S |

### Welten

| Was man tut | Technik | Daten | Zu mehreren | Stufe | Aufwand |
|---|---|---|---|:-:|:-:|
| eigene Welt anlegen | Vorschrift, Startzahl, Gesetze | unter 1 KB, dazu die Änderungen | Einladung | ④ Datensatz, ⑤ Bedienung | L |
| Biome mischen | mehrere Vorschriften, ein Feld entscheidet | unter 1 KB | Startzahl genügt | ⑤ | M |
| Gesetze ändern | Regler in festen Grenzen | 20 Byte | Teil der Prüfsumme | ④ Grenzen, ⑤ Regler | M |
| Wesen entwerfen | Körper aus Teilen, Verhalten aus Bausteinen | 0,5 bis 5 KB | Freigabe nötig | ⑥ | XL |
| Abenteuer bauen | Orte, Bedingungen, Folgen als Bausteine, **nie eigener Programmcode** | 1 bis 50 KB | Freigabe nötig | ⑥ | XL |
| teilen | Welt als Datei mit Prüfsumme und Budget | 0,01 bis 5 MB | Prüfung, Meldeweg | ⑥ | L |

### Kosmos

| Was man tut | Technik | Daten | Zu mehreren | Stufe | Aufwand |
|---|---|---|---|:-:|:-:|
| Planet anlegen, altern lassen | Kugel aus einigen tausend Feldern: Fels, Wasser, Wärme, Leben | 33,3 KB | wenige Schritte je Tag, überall gleich | ④ Zahlen und Bild, ⑤ | M |
| Planet verändern, treffen | Einschlag, Eis, Meer. Heilt über lange Zeit | 20 Byte Wunsch | nur Besitzer oder gemeinsames Vorhaben mit Frist | ④ Zahlen, ⑤ | M |
| auf dem veränderten Planeten landen | Feld der Kugel bestimmt Höhe, Klima und Bewuchs der Region | Startzahl und Feldwerte | Region ist eine eigene Welt | ⑤ | L |
| kosmische Bauwerke | außen ein großes Modell, innen eine Welt | wie Welt | Gemeinschaft | ⑥ | L |
| neue Dimension | Welt mit eigenen Gesetzen, siehe Welten | wie Welt | wie Welt | ⑤ | M |
| **nahtlos** vom Weltall bis zum Kieselstein | sechs bis acht Stufen gleichzeitig, Sektoren, ständiges Umrechnen | – | – | ⑦ | XL |
| Materie im Planetenmaßstab wirklich bewegen | nicht sinnvoll: Die Erdoberfläche mit nur 10 m Tiefe hätte 5 × 10¹⁵ Zellen zu 1 m | rund 10 Petabyte | – | verworfen | – |

## Weg durch die Größenordnungen

| Schritt | Ergebnis | Hängt ab von |
|---|---|---|
| 1 ④ | Kern und Werkhof: brechen, fallen, sammeln, bauen | fertig, siehe [Pilot D](daten/pilot_D.md) |
| 2 ③ | Eingriffe über den Raum-Server, zwei echte Personen in einem Hof | Orte über 256 m hinaus, Bewegung im gemeinsamen Kern |
| 3 ⑤ | Ein formbares Gebiet von 256 × 256 m in einer echten Region, mit Grundstücken | Freigabe der Welten, Bildsprache für glatten Boden |
| 4 ⑤ | Bruchstücke für Türen, Säulen, Glas in gebauten Orten | Werkzeug, das Modelle vorher zerteilt |
| 5 ⑤ | Pflanzen, Wasser als Höhe, Maschinen als Netz | 3 |
| 6 ⑤ | Eigene Welt mit Reglern für Gesetze, Einladung | 2, 3, Ausfuhr |
| 7 ⑥ | Berge in groben Stufen, Regionen aus Planetenfeldern | 3, 5 |
| 8 ⑥ | Wesen und Abenteuer von Spielern, Teilen mit allen | Prüfung durch Menschen, Meldeweg |
| 9 ⑦ | nahtlose Planeten, echte Statik, freies Wasser | jeweils eigener Versuch, darf scheitern |

## Schutz: Freiheit, ohne dass jemand alles verliert

| Schutz | Pilot |
|---|---|
| Der Server entscheidet. Das Spiel schickt nur Wünsche: was, wo, wie stark | ④ Kern, noch nicht im Netz |
| **Rechte je Fläche.** Es gilt die kleinste Fläche, Ankunft und Tore sind für alle gesperrt | ④ geprüft |
| Grenzen: Reichweite, Kraft gegen Härte, 2000 Zellen je Eingriff, 250 je Sekunde | ④ geprüft |
| Doppelte und alte Wünsche wirken nicht zweimal | ④ geprüft |
| Tagebuch: wer, wann, was. Zurück geht es für eine Person, ein Gebiet oder alles, spätere fremde Arbeit bleibt stehen | ④ geprüft |
| Wer Stoff wegträgt und die Stelle wird geheilt, **schuldet** ihn. So lässt sich nichts verdoppeln | ④ geprüft |
| Niemand wird eingemauert: besetzte Zellen bleiben frei | ④ geprüft |
| Aus eigenen Welten darf nur Mitgebrachtes und eine kleine Menge je Woche hinaus | ④ geprüft |
| Fortschritt einer Person (Stufe, Besitz, Geschichte) liegt **nie im Boden** einer Welt. Selbst wenn eine Welt verloren ginge, bliebe er | ① getrennt gespeichert |

## Was nicht erprobt ist

- **Mehrere Personen am selben Bau**, und alles über ein Netz.
- Flächen über 96 × 96 m, die ganze Zeit benutzt. Speicher und Tagebuch sind dafür begrenzt, aber nicht über Stunden gelaufen.
- Wasser, Pflanzen und Maschinen gibt es nur als Plan.
- Planeten sind Zahlen und ein Bild. Auf einem gelandet ist noch niemand.
- Handy: keine Messung.

## Von dir zu entscheiden

| Frage | Empfehlung |
|---|---|
| Glatter Boden oder Klötze als Hauptbild? | Glatt für Landschaft, Klötze als Eigenart einzelner Welten und beim Bauen |
| Wie schnell heilt offenes Land? | 7 Tage in gemeinsamen Welten, nie in eigenen |
| Dürfen Einstürze verletzen? | Ja in Kampfgebieten und eigenen Welten, nein auf fremden Grundstücken |
