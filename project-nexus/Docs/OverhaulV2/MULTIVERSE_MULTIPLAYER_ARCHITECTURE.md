# Zu mehreren im Multiversum

Stand 24. Dezember 2026. Ersetzt die [frühere MMORPG-Architektur](archiv/MMORPG_ARCHITECTURE.md) und die [frühere Mehrspielerplanung](archiv/MULTIPLAYER_AND_CROSSPLAY.md). Zeichen ① bis ⑦ wie im [Masterplan](MASTERPLAN.md). **Hier wird nichts eingerichtet und nichts gekostet.** Jede laufende Ausgabe braucht Halt 4 und deine Freigabe.

## Klartext

Das Projekt hat heute einen Raum-Server für kurze Kämpfe ①. Es ist kein MMORPG. **Noch kein Mensch hat über ein echtes Netz gegen einen anderen gespielt.** Die Kampagne braucht nie einen Server.

## Was der heutige Server wirklich kann

| Thema | Vorhanden ① | Grenze |
|---|---|---|
| Entscheidung | Server rechnet Bewegung, Treffer, Punkte. Der Client schickt nur Tasten und Blick | – |
| Takt | 60 Schritte, 30 Pakete je Sekunde, Rückrechnung bei Schüssen bis 0,3 s | – |
| Räume | höchstens 24 Körper, fünf Modi, drei Arenen | jeder bekommt **alle** Positionen |
| Ort | auf 1/128 m genau | reicht nur **±256 m**, Meridian allein ist größer |
| Wesen | Person und drei Kreaturen, fest im Code | keine Formen, kein Flug, keine Fähigkeiten, keine Fahrzeuge |
| Welt | feste Quader | nichts veränderbar |
| Bewegung | eigenes Programm neben dem des Spiels | jede neue Bewegung müsste zweimal gebaut werden |
| Besitz | doppelte Buchführung, jede Buchung vor der Antwort auf der Platte | ein Rechner, eine Platte, nur Stückzahlen |
| Verschlüsselung | aus bekannten Bausteinen selbst zusammengesetzt | **nicht unabhängig geprüft**, darf so nicht ins öffentliche Netz |

**Gemessen** wurde auf einem einzigen Linux-Rechner mit Testprogrammen: 64 Clients in 8 Räumen, 32 kbit/s Empfang je Client, mittlerer Rechenschritt 0,59 ms, 4,4 % eines Prozessorkerns. Drei harte Abbrüche während des Handels: nichts verloren, nichts verdoppelt. **Unbekannt** sind Windows-Server, Heimnetz, Internet, Handy, Menschen und alles über 24 Körper. Quelle: `Docs/Online.md`.

## Was wo lebt

| Inhalt | Wo | Wer entscheidet | Was bleibt |
|---|---|---|---|
| Kampagne allein | auf deinem Gerät, ohne Netz | dein Gerät | dein Spielstand |
| Kapitel zu zweit | eigener Raum, einer lädt ein | Server, im Spiel oder extra gestartet | Geschichte beim Gastgeber. Gäste behalten Erfahrung und Taten |
| Arena, Rennen, Verlies | Raum, 60 Schritte je Sekunde | Server | Ergebnis |
| Gemeinsame Welt | Zone in mehreren Kopien, 30 Schritte | Server | Taten, Besitz. Schäden am offenen Land wachsen nach |
| Grundstück in einer gemeinsamen Welt | gehört zur Zone | Server, nach Rechten | dauerhaft |
| Eigene Welt | auf deinem Gerät, solange du allein bist | dein Gerät | dein Spielstand |
| Eigene Welt mit Gästen | Raum, bis 8 Gäste | Server | dauerhaft beim Besitzer |
| Welt einer Gemeinschaft | dauerhafter Raum mit mehreren Besitzern | Server | dauerhaft |
| Konto, Handel | ein Ort für alle | Bank | dauerhaft |

**Welten schlafen.** Eine Welt ohne Besucher kostet keine Rechenzeit. Beim Aufwachen wird berechnet, was in der Zwischenzeit gewachsen, getrocknet oder geheilt ist. Nichts läuft weiter, nur damit es läuft.

## Fünf Weichen

| Weiche | Warum jetzt | Stand |
|---|---|---|
| **1. Eine Bewegung statt zwei** | Sonst wird jeder Gang, Flug und Schwarm doppelt gebaut. **Die wichtigste offene Weiche** | offen |
| **2. Ein Wesen als Datensatz** | Der Server muss einen Schwarm rechnen können, ohne zu wissen, was ein Schwarm ist | ④ im Zweig `beings` |
| **3. Fähigkeiten als Bausteine** | Wirkung rechnet der Server, Darstellung nur das Spiel | ④ im Zweig `beings` |
| **4. Welten als Pakete** | Eine Welt ist die Einheit für Laden, Prüfen und Server | ③ |
| **5. Feste Kennungen** | Spielstände und Pakete überleben jede Umbenennung | ① |

## Orte ohne Grenze

Der Pilot rechnet mit Sektoren von 1024 m und Metern darin ④. Für das Netz heißt das: Der Sektor wird nur beim Wechsel geschickt, der Rest braucht 17 statt heute 16 Bit je Achse bei gleicher Genauigkeit.

**Orte sind relativ.** Wer auf einem Schiff, einem Riesen oder einem laufenden Haus steht, schickt „auf wem“ und „wo dort“. Sonst rutschen Mitreisende bei jeder Verzögerung vom Rücken.

## Wer bekommt was zu sehen

Entfernung ist bei Wesen von 0,2 bis 60 m das falsche Maß. Entscheidend ist, **wie groß etwas im Bild ist und ob es mich erreichen kann**.

| Klasse | Bedingung: Höhe geteilt durch Entfernung | Beispiel 1,8 m | Beispiel 30 m | Pakete je Sekunde |
|---|---|---:|---:|---:|
| nah | über 0,05 | bis 36 m | bis 600 m | 30 |
| mittel | 0,01 bis 0,05 | bis 180 m | bis 3 km | 10 |
| fern | 0,002 bis 0,01 | bis 900 m | bis 15 km, meist verdeckt | 1 |
| gar nicht | darunter | | | 0 |

Dazu drei Ausnahmen, die immer gelten:

1. **Was mich erreichen kann, ist nah.** Ein Winzling mit 0,3 m wäre sonst ab 6 m ungenau, sein Pfeil aber nicht. Alles, was binnen einer Sekunde treffen könnte, kommt mit 30 Paketen.
2. **Wer verdeckt ist und mich nicht erreichen kann, wird nicht gesendet.** Das nimmt dem Durch-die-Wand-Sehen die Grundlage.
3. **Höchstens 40 nahe und 60 mittlere Wesen je Person.** Der Rest wird eine Menge: Anzahl, Ort, Stimmung. Wer wichtig ist (Gruppe, Ziel, Boss), fällt nie heraus.

**Ein Schwarm ist ein Körper.** Übertragen werden Ort, Dichte, Lücken und eine Zufallszahl. Die dreitausend Teile rechnet jedes Gerät selbst. Ein Riese besteht aus einer Haltung und einer Zeit, daraus ergeben sich alle Trefferflächen auf beiden Seiten gleich.

## Gesetze einer Welt

Schwere, Zeit, Stoff und Maß gehören zur Welt ④ und stehen in der Prüfsumme, die beim Verbinden verglichen wird. Die Zeit einer Welt verändert nur die Welt. Ein Wesen behält seine eigene Uhr, sonst könnte man Wartezeiten durch Reisen verkürzen. Für Spielerwelten gelten feste Bereiche, zunächst Schwere 0 bis 3, Zeit 0,25 bis 2, Maß 0,2 bis 5.

**Ausweichen und Parieren** bewertet der Server nach dem, was die Person im Bild gesehen hat, höchstens 0,2 s zurück. Sonst sind kurze Warnzeichen über das Internet nicht fair.

## Von Welt zu Welt

Ein Wechsel hat zwei Hälften ④: *Verlassen* prüft alles, während das Wesen noch am alten Ort steht. *Ankommen* vollzieht den Wechsel in einem Schritt, mit einer unterschriebenen, einmal gültigen Karte. Geht dazwischen etwas schief, steht das Wesen mit allem Besitz in der ersten Welt. So können später zwei Server beteiligt sein, ohne einander fragen zu müssen.

## Veränderbare Welten

**Ein Weg für jede Änderung:** Wunsch → Prüfung (Recht, Kraft, Reichweite, Tempo) → Ausführung in ganzen Zahlen → Tagebuch → alle anderen bekommen den Wunsch oder das Ergebnis. Der Pilot führt dafür bereits Rechte, Tagebuch, Schulden und Grenzen: höchstens 2000 Zellen je Eingriff und 250 je Sekunde ④. Seine Größe im Netz und auf der Platte misst Pilot D.

**Gespeichert wird nur der Unterschied** zum Ausgangszustand, wie heute auf den Terrassen ①.

| Fläche | Besitzer | Fremde dürfen | Wird wiederhergestellt durch |
|---|---|---|---|
| geschützt: Ankunft, Übergänge, Orte der Geschichte | niemand | nichts, auch Besitzer nicht | – |
| offenes Land | alle | abbauen, bauen, sammeln | die Zeit. Nach einer festen Frist ist es wie zuvor |
| Grundstück | eine Person | was erlaubt wurde: abbauen, bauen, umwandeln, sammeln, wiederherstellen, verschenken | den Besitzer, Schritt für Schritt oder auf einen gesicherten Tag |
| Gemeinschaft | mehrere | nach Rang | zwei Personen mit Recht gemeinsam |
| eigene Welt | eine Person | was erlaubt wurde | den Besitzer |

Damit ändert sich der bisherige Plan: Die gemeinsame Welt ist **veränderbar, aber nicht dauerhaft beschädigbar**.

| Streitfall | Antwort |
|---|---|
| jemanden einmauern | Zellen, in denen jemand steht, bleiben frei. Ankunftsorte sind geschützt |
| Wand abbauen, Stoff behalten, wiederherstellen lassen | Der Abbauende schuldet den Stoff und zahlt aus dem nächsten Fund ④ |
| Riese läuft durch einen Garten | Gehen beschädigt fremde Grundstücke nie |
| Bauwerk als Beleidigung | melden, für den Meldenden sofort unsichtbar, danach prüft ein Mensch |
| verlassene Grundstücke | nach 90 Tagen eingepackt und dem Besitzer aufgehoben. Nichts geht verloren |

## Welten von Spielern

Eine Spielerwelt besteht aus geprüften Daten: Unterschied zum Boden, Gesetze in den erlaubten Grenzen, Bewohner aus dem Katalog, Regeln aus Bausteinen. **Nie aus eigenem Programmcode.** Jede Welt hat ein Budget für Zellen, Wesen und Lichter.

Stufen der Öffnung: *nur ich → Eingeladene → Gemeinschaft → alle.* „Alle“ verlangt Prüfung, Altersangabe und Meldeweg ⑥. Was hinausgetragen werden darf, regelt die Ausfuhr in [UNIFIED_PROGRESSION_AND_ECONOMY.md](UNIFIED_PROGRESSION_AND_ECONOMY.md).

## Was es kosten würde

**Alles hier ist gerechnet, nicht gemessen.** Annahmen offen, damit man sie angreifen kann.

| Annahme | Wert | Woher |
|---|---|---|
| Empfang je sichtbarem Körper | 4 kbit/s | gemessen 32 kbit/s bei 8 Clients je Raum, Bots nicht mitgezählt |
| nahe und mittlere Wesen im Schnitt | 40 | gewählt |
| Mehraufwand je Person gegenüber der Arena | zehnfach | geschätzt: Fähigkeiten, Materie, Bewohner |
| Mittlere Auslastung | 30 % der Spitze | geschätzt |

| Treiber | Ergebnis bei 1000 Personen gleichzeitig | Größter Hebel |
|---|---|---|
| Datenmenge | 160 Mbit/s, rund 16 TB im Monat | Sichtbarkeitsklassen |
| Rechenzeit | rund 7 Prozessorkerne, mit Reserve 14 | schlafende Welten |
| Speicher | klein, solange nur Unterschiede gespeichert werden | Budgets je Welt |
| **Menschen** | Moderation, Bereitschaft, Recht. **Voraussichtlich der größte Posten** | klein anfangen, nur Eingeladene |

Preise stehen hier bewusst keine. Sie werden vor Halt 4 frisch eingeholt.

## Stufen bis zum MMORPG

| Schritt | Inhalt | Nachweis | Stand |
|---|---|---|---|
| S0 | Räume auf einem Rechner | Messwerte oben | ① |
| S1 | zweites Gerät im Heimnetz | 30 Minuten ohne Abbruch | ③, **braucht ein zweites Gerät von dir** |
| S2 | Bewegung und Wesen des Spiels online, dieselbe Fassung | gleiche Eingabe, gleiche Bahn auf beiden Seiten | ⑤ |
| S3 | ein Kapitel zu zweit | zwei Menschen beenden es, einer davon mit einem Wesen ohne Menschenform | ⑤ |
| S4 | Handy und PC im selben Raum | echtes Gerät, Zeit bis zum Treffer verglichen | ⑤ |
| S5 | eine gemeinsame Zone, 40 Bots, danach 40 Menschen | 99 % der Schritte unter 20 ms, nur Sichtbares gesendet | ⑥ |
| S6 | Wechsel zwischen zwei Welten auf zwei Servern | 1000 Wechsel, kein Gegenstand verloren | ⑥ |
| S7 | zusammen bauen, Gäste in der eigenen Welt | Rechte, Rückweg und Streitfälle geprüft | ⑥ |
| S8 | Gemeinschaften, Verlies, Weltgegner | Last über echte Leitung | ⑥ |
| S9 | viele Welten, viele Rechner, Betrieb rund um die Uhr | Ausfall eines Rechners ohne Verlust | ⑦ |

Erst ab S9 darf man von einem MMORPG sprechen. **S1 bis S4 sind auch dann wertvoll, wenn S9 nie kommt.**

## Handy, PC und Fortschritt

- Ein Protokoll, eine Regelfassung. Verschiedene Fassungen verbinden sich nicht ①.
- Abenteuer mischen Handy und PC. Ranglisten trennen nach Eingabeart.
- Zielhilfe steht in den Regeln des Servers, nicht im Client.
- Fortschritt hängt am Konto, der Einzelspielstand bleibt auf dem Gerät. Heute gilt noch: Gerät weg, Konto weg ①. Das muss vor S5 gelöst sein.
- 30 Bilder je Sekunde dürfen kein Nachteil sein.

## Bevor Fremde hineindürfen

Geprüfte Verschlüsselung (Umstieg auf ein Standardverfahren oder unabhängige Prüfung), Kontowiederherstellung, Meldeweg und Moderation, Auskunft und Löschung nach DSGVO, geübte Wiederherstellung aus einer Sicherung, Altersfreigabe, **von dir freigegebene Kosten**. Bis dahin entsteht kein öffentlicher Server.

## Von dir zu entscheiden

1. Hast du ein zweites Windows-Gerät für S1? Das ist der billigste Schritt mit dem größten Erkenntnisgewinn.
2. Ist „veränderbar, aber nicht dauerhaft beschädigbar“ richtig für gemeinsame Welten?
3. Reichen acht Gäste in der eigenen Welt für den Anfang?
