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
| 6 | Alle Körper bewegen sich gleich. **In den Zahlen behoben:** eigene Werte je Körper, 16 Familien liegen bereit | Sprint nach 1,4 s: 11,2 / 15,9 / 12,6 m | Steuerung, Bewegungsbilder in M7 |
| 7 | Hilfen nennen feste Tasten, auch wenn sie umbelegt sind. **Behoben** | `Vehicle.cs`, `Parkour.cs`, `VoxelZone.cs` | U2 |
| 8 | Zwei getrennte Bewegungsprogramme für Kampagne und Online. Gemeinsamer Kern liegt bereit, Online ist noch nicht umgestellt | Code | M1 |

Die Reihenfolge der Arbeit folgt nicht genau dem Rang: M1 kommt zuerst, weil sonst alles andere doppelt gebaut wird.

## Kamera

**Stand Phase 1: im Spiel und gemessen, noch von keinem Menschen abgenommen.** Es gibt eine Kamera mit benannten Situationen als Daten (`Core/Motion/CameraModes.cs`): Erkunden, Sprint, Rutschen, Ducken, Fallen, Klettern, Wandlauf, Seil, Kampf, Nahkampf, Ziel festhalten, Boss, Riesenboss, Zielen mit leichter, normaler und schwerer Waffe, Zielfernrohr, Flug, schneller Flug, Verwandlung, Niederlage, Fahrzeug. Dazu kommen gestellte Aufnahmen, Gespräche und der neue Fotomodus im Pausemenü. Jede Situation ist eine Abweichung von den Maßen des Körpers (`CameraDef`). Deshalb passt dieselbe Tabelle für kleine und große Formen.

**So bleibt der Blick frei:**

- Eine Kugel läuft den Weg der Kamera ab, einmal für jetzt und viermal für die nächste Viertelsekunde. So kommt die Linse vor einer Hausecke rechtzeitig heran, statt davor zu springen.
- An einer Wand schwenkt sie bis 32 Grad zur freien Seite. Die Blickrichtung bleibt gleich, nur die Figur steht weiter seitlich im Bild.
- **Pfostenregel:** Laterne oder Baumstamm zwischen Linse und Figur gelten nicht als Wand. Voraussetzung: Das Ding hat eine Rückseite, ist schmaler als anderthalb Körperbreiten, und der Blick ist links und rechts daran vorbei frei. Wer länger als eine halbe Sekunde dahinter stehen bleibt, bekommt die Linse davor. Etwas Breites direkt vor dem Körper zählt als Wand.
- Solange nur eine Vorwarnung vorliegt, bewegt sich die Linse höchstens mit 28 m/s, bei Personen meist mit 24. Bei großem Abstand, etwa hinter einem Mech, schaut sie bis zu 0,6 Sekunden voraus, weil sie länger heranbraucht. Steht wirklich eine Wand dazwischen, gilt das nicht.
- Nach dem Aussteigen schwenkt sie weich am Fahrzeug vorbei. Erst danach zählt es als Hindernis.
- Kleine Gegner werden überblickt, große gelten als Wand. Einem Riesen, der von hinten kommt, weicht die Kamera vorher aus.
- **Schiebt sich ein großer Gegner oder ein Fahrzeug plötzlich dazwischen,** bleibt die Linse kurz, wo sie Platz hat, und schwenkt zur Seite. Höchstens eine halbe Sekunde, beim Riesenboss länger, weil er zwischen Linse und Figur durchsichtig wird. Vorher sprang sie sofort davor.
- Hat die Linse hinter der Figur keinen Platz, etwa im Torbogen des Ateliers, werden Körper und Ausrüstung dünn gezeichnet. Der Umriss bleibt, und man sieht, wohin man fliegt. Vorher füllte der eigene Anzug das Bild.
- Aufzüge und bewegte Platten nehmen die Kamera mit.

### Vorher und nachher

Dieselbe Strecke mit demselben Prüfspieler, links Version 0.2.4, rechts der endgültige Build 0.3.0. „Drei Körper“ sind Juno, HALCYON und BASALT.

| Ort | Linse in Wand oder Figur | Größter Sprung in einem Bild | Sprünge über 0,5 m | Spieler zu sehen |
|---|---|---|---|---|
| An Wänden entlang, drei Körper | 4,8 % → 0,0 % | 3,2 → 0,4 m | 48 → 0 | 81,8 → 89,6 % |
| Um Hausecken, drei Körper | 18,2 % → 0,0 % | 3,3 → 0,3 m | 73 → 0 | 67,4 → 76,8 % |
| Enge Räume, drei Körper | 0,8 % → 0,07 % | 3,3 → 1,2 m | 29 → 2 | 97,1 → 99,7 % |
| Straße mit Sprint und Klettern | 5,1 % → 0,0 % | 1,9 → 0,2 m | 6 → 0 | 99,0 → 99,8 % |
| Kampf im Freien | 0,1 % → 0,0 % | 0,4 → 0,4 m | 0 → 0 | 98,7 → 99,7 % |
| Kampf an der Wand | 0,1 % → 0,0 % | 3,1 → 0,4 m | 7 → 0 | 93,3 → 99,8 % |
| Duell mit Boss | 0,0 % → 0,0 % | 1,2 → 0,2 m | 1 → 0 | 100,0 → 98,6 % |
| Riesenboss | 0,0 % → 0,04 % | 1,2 → 0,4 m | 14 → 0 | 99,1 → 99,9 % |
| Flug zwischen Häusern | 0,0 % → 0,0 % | 3,2 → 0,2 m | 3 → 0 | 100,0 → 100,0 % |
| Fahrzeuge | 0,0 % → 0,0 % | 7,9 → 0,4 m | 7 → 0 | nicht vergleichbar |

**Zusammen:** Die Linse steckte in 1.828 von 44.381 Bildern in einer Wand oder Figur, jetzt in 9 von 48.666. Sprünge über 0,5 m: 188, jetzt 2, beide zwischen den Automaten der Spielhalle.

Die letzte Spalte zählt auch Bilder, in denen die Figur mit dem Rücken direkt an einer Wand steht. Dort passt sie kaum ins Bild. Ohne diese Bilder ist der Spieler jetzt in 98,9 % beim Erkunden und in 99,5 % im Kampf zu sehen.

**Boss und Spieler zusammen im Bild:** Duell 97,4 → 98,6 %, Riesenboss 89,7 → 100 %.

![Oben 0.2.4, unten jetzt: Markt, Wohnung, Kampf an der Wand, Riesenboss](bilder/kamera_vorher_nachher.jpg)

Oben 0.2.4, unten jetzt. In den Kämpfen sind es verschiedene Augenblicke. Die Farben ändern sich durch die Arbeit am Licht, nicht durch die Kamera.

**Kämpfe und Räume laufen nicht jedes Mal gleich ab.** Die Tabelle zeigt die Schlussrunde. Räume, Kämpfe und Fahrzeuge liefen danach auf demselben Build noch zweimal:

| Durchgang | Sprünge über 0,5 m | Linse in Wand oder Figur | Auffällig |
|---|---|---|---|
| Schlussrunde | 2, höchstens 1,16 m | 9 Bilder | Spielhalle mit BASALT |
| Wiederholung 1 | 2: 0,99 m und 0,86 m | 7 Bilder | Wandlauf an einem Kiosk, Kampf an einer Laterne |
| Wiederholung 2 | 0 | 16 Bilder | Direkt unter dem Riesenboss zu nah: Figur nur in 94,4 % der Bilder zu sehen, erlaubt sind 97 % |

**Lange Bilder:** Mit etwa 30 Bildern je Sekunde, jedes zwanzigste länger als 80 ms, gab es an Wänden und Ecken keinen Sprung über 0,5 m, in den Räumen einen (0,65 m). Kämpfe und Fahrzeuge blieben darunter, gemessen kurz vor der letzten Änderung an der Kamera. Den Schalter `-nexus-slow` gibt es dafür neu: Jedes Bild dauert so lange wie auf einem ausgelasteten PC, in jedem Lauf gleich verteilt. Das Maß war schon ein Weg je Sekunde. Die Sprünge kamen also vom Spiel, lange Bilder haben sie nur häufiger gemacht.

Gemessen auf einem PC (RTX 5060, 1920 × 1080, Ultra), der gleichzeitig andere Prüfläufe rechnete. Sprünge sind auf 1/60 Sekunde umgerechnet. Auf dem Handy ist die Kamera **nicht** gemessen. Kosten auf dem PC: 0,05 bis 0,33 ms je Bild im Mittel, kein Speicherverbrauch je Bild.

**Prüfteile:** `camera` (Wände, Ecken), `camerarooms` (Räume, Spiegel, Straße), `camerafights` (Kampf, Bosse, Flug, Fahrzeuge), `cameraviews` (Körpergrößen, Gespräche, alle Situationen). Jeder läuft vier bis acht Minuten. Grenzwerte: keine Linse in Wand oder Figur, Spieler im Kampf in 97 % der Bilder zu sehen, sonst in 99,5 %, kein Sprung über 0,5 m, Boss und Spieler zusammen in 90 %.

**Eine Zählweise ist geändert, kein Grenzwert.** Alle fünf Messpunkte für „Spieler zu sehen“ lagen auf der Mittelachse des Körpers. Ein Laternenmast von 13 cm hat eine Kollisionsform von 28 cm und verdeckte sie alle, obwohl links und rechts die Schultern zu sehen waren. Jetzt zählen auch die Ellbogen. Die alte Zählung steht weiter in jeder Tabelle, und die Spalte oben benutzt sie, damit der Vergleich mit 0.2.4 stimmt.

### Körpergrößen

Nichts hängt an 1,8 m oder an einem Kopf. Alle Abstände folgen aus den Maßen des Körpers. Auch die Sprunggrenze gilt hier im Verhältnis zum Körper: 0,5 m bei einer Person, 3,3 m bei 12 m Höhe, 8 cm bei 0,3 m. Der größte Sprung bei 12 m waren 1,2 m. Aus 16,5 m Abstand sind das 4 Grad im Bild, die Grenze für Personen entspricht 8 Grad. Diese Szenen haben kein Urteil, für alle anderen bleibt es bei 0,5 m.

| Höhe des Wesens | Abstand der Linse | Was dann zu beachten ist |
|---|---|---|
| 0,2 m | 0,34 m | Unter 0,5 m sieht die Linse schon ab 1 bis 3 cm. Auf dem Handy können ferne Flächen dadurch flimmern, das ist ungeprüft |
| 3 m | 4,9 m | nichts |
| 6 m | 8,9 m | Straßen von 10 bis 14 m werden eng. Nötig sind ein Blick von weiter oben und Häuser, die durchsichtig werden |
| 12 m | 16,5 m | Laternen, Bäume und Autos dürfen nicht mehr als Wand zählen |
| 30 m | 36,9 m | Sichtweite, Nebel und Schattenweite der Stadt reichen nicht mehr |
| 60 m | 68 m | wie bei 30 m |

Gemessen sind 0,3 bis 25 m, und nur im Stehen mit vergrößerter Figur. **Laufen können diese Größen noch nicht:** Die Bewegung rechnet weiter mit einer Kapsel von 1,8 m. Als Nächstes müssen Kapsel, Bodensuche, Kletterhöhen und Wandlauf ihre Maße aus dem Körper nehmen.

### Offen

**85 von 93 Prüfungen der vier Teile bestehen in der Schlussrunde.** Fünf der acht anderen betreffen Baumstämme, Hausecken und Möbel, die die Figur kurz verdecken, eine den Tresen im Markt, eine die Spielhalle, eine ein einzelnes Bild am Riesenboss. Was noch nicht gut ist:

- **Einzelne Sprünge:** In jedem vollständigen Durchgang bleiben wenige, bisher höchstens 1,2 m, und fast nie an derselben Stelle: zwischen den Automaten der Spielhalle, beim Wandlauf an einem Kiosk, im Kampf vor einer Laterne. **Das ist der wichtigste offene Fehler der Kamera.**
- **Colossus dicht an einer Hauswand:** In früheren Läufen zehn Bilder in der Wand, in der Schlussrunde keins. In einem von drei Läufen kurz vorher sprang die Kamera dort einmal um 8 m, als eine Hausecke dazwischenkam. Der Mech selbst läuft mit der Mitte seines Körpers bis an die Hauswand: Laut Quelltext übersieht die Prüfung nach vorn (`Mech.Update`, SphereCast mit 1,3 m) Wände, die sie schon berührt. Nötig ist dort ein Herausschieben, nicht eine andere Kamera.
- **Baumstämme und enge Hausecken** verdecken die Figur beim Drehen für Bruchteile einer Sekunde. Deshalb fehlen in vier Durchgängen bis zu 0,7 Prozentpunkte zum Grenzwert von 99,5 %. Ein Versuch, die Linse auch vor Stämme und Laternen zu holen, brachte Sprünge bis 3,9 m und ist verworfen.
- **Direkt unter dem Riesenboss:** Sein Bauch drückt die Linse bis auf einen halben Meter an die Figur, und sie rutscht unten aus dem Bild. Kam in einem von drei Läufen vor.
- **Tresen im Markt:** Seine Kollisionsform ist von außen durchlässig, die Flächen zeigen nach innen. Die acht Bilder in einer Wand stammen von dort, nur mit BASALT. Beheben lässt sich das nur am Modell (`shop_counter`).
- **Online:** Die Arena hat weiter eine eigene, einfachere Kamera mit festen Abständen für Personen. Sie hält Abstand zu Wänden, aber ohne Vorausschau und ohne Rücksicht auf die Größe des Körpers.
- **Handy:** keine Messung auf einem Gerät.

## Steuerung

**Stand Phase 1: im Spiel und gemessen, noch von keinem Menschen abgenommen.** Eingabe wird im selben Bild gelesen und angewendet. Taste und Sprung brauchen im Prüfteil genau ein Bild, vorher war es beim Sprung eines mehr. Die Rechnung der Bewegung liefert bei jeder Bildrate denselben Weg.

| Messung | 0.2.4 | jetzt |
|---|---|---|
| Größter Unterschied zwischen 30, 60, 144 und 240 Bildern je Sekunde, 40 Wege | 12,7 % | 0,7 % |
| Halber Stick ergibt diesen Anteil des Lauftempos | 22 % | 44 % |
| Sprint nach 1,4 s: Juno / HALCYON / BASALT | 11,3 / 15,9 / 15,9 m | 11,2 / 15,9 / 12,6 m |
| Bremsweg aus dem Sprint: Juno / HALCYON / BASALT | 0,9 / 2,3 / 2,3 m | 1,0 / 2,3 / 2,4 m |

**Offen:** In einem von vier Läufen war Junos Ausweichen bei 30 Bildern je Sekunde 4,27 statt 4,39 m lang, also 2,7 % Unterschied bei erlaubten 2 %. Der Bewegungskern war in den letzten drei Läufen derselbe. Die Ursache ist nicht gefunden.

**Zahlen je Körper** stehen in `Core/Body/MoveDef.cs`: Antritt, Bremsen, Umkehren, Lenken, Luftsteuerung, Schwerkraft beim Steigen und Fallen, Ausweichen, Rutschen, Wandlauf, Landung, Flug mit Trägheit und Neigung. `MoveProfiles.cs` enthält 16 fertige Familien (Person, leichter Krieger, Akrobat, Ritter, Golem, Magier, schwebend und weitere), aus denen neue Formen wählen können. Nur Juno, HALCYON und BASALT sind bisher im Spiel und gemessen.

**Gefühl:** Ein Sprung kurz nach der Kante zählt noch, ein Sprung kurz vor der Landung auch. Ein Ausweichen, das einen Moment zu früh kommt, wird nachgeholt. Drehen, Zielen und Fliegen haben je Körper eine Höchstgeschwindigkeit.

**Eigene Seite „Steuerung“ in den Einstellungen:** Empfindlichkeit getrennt für Maus, Controller, Zielen und Zielfernrohr, Totzone, Stärke der Vibration, Kameraabstand, Schulter, Nachführen für Controller und Berührung, Wackeln, ruhigere Kamera.

**Behobene Fehler**, jeweils zuerst mit einer Prüfung auf dem alten Stand gezeigt:

- Zwei Tastenzeilen nacheinander angeklickt: Die erste blieb auf „Press a key“ stehen.
- Eine geänderte Taste war nach dem Neustart wieder die alte.
- Menü geschlossen, während eine Zeile auf eine Taste wartet: Die Steuerung war tot, und die nächste Taste wurde belegt.
- Eine Controllertaste überschrieb beim Belegen die Tastaturtaste.
- Rechter Stick, Schultertasten und Steuerkreuz schalteten die Tastennamen nicht um.
- Umgeschaltetes Zielen oder Sprinten blieb nach Menü, Fahrzeug, Niederlage oder Fensterwechsel an.
- Ausweichen lief nach einem Ortswechsel weiter (11 m).

**Ein Bewegungskern statt zwei (M1): vorbereitet, nicht umgestellt.** Die Kampagne rechnet jetzt mit `Core/Motion`: ohne Unity, ohne Zufall, mit festem Ergebnis je Zeitschritt. Online läuft weiter der alte Kern. Das Online-Programm (`Core/Net/Mover.cs`) ist unverändert. Eine Prüfung vergleicht zwei Abläufe mit festen Prüfzahlen, sodass jede versehentliche Änderung auffällt. Offen sind drei Schritte:

1. Die festen Zahlen des Online-Programms kommen aus `MoveDef`, mit genau den heutigen Werten.
2. Die neuen Formeln gelten hinter einer neuen Protokollversion, damit alte und neue Fassungen sich nicht mischen.
3. Der Server bekommt die Kollisionsdaten der Orte. Erst danach kann er jede Bewegung der Kampagne nachrechnen.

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

Gemessen am 25. Dezember 2026 auf einer GeForce RTX 5060 in 1920 × 1080 ohne V-Sync. Beide Versionen liefen abwechselnd, sonst lief nichts am PC. Bei mehreren Läufen steht der mittlere in der Tabelle. Der Testbot spielt in beiden Versionen denselben Ablauf, in 0.3.0 mit einigen Prüfungen mehr. Kämpfe verlaufen jedes Mal etwas anders.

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

0.3.0 braucht im Median je nach Bereich bis zu 1,2 ms mehr, nur Kapitel 3 war im einzigen Lauf 0,2 ms schneller. Eine einzelne Ursache dafür ist nicht nachgewiesen. Neu dazugekommen sind mehr Licht, die genauere Handhaltung und die Fußstellung.

**Stufe Hoch, das Ziel der Qualitätsgrenze** (95 % unter 16,7 ms, 99 % unter 25 ms)

| Bereich, Stufe Hoch | Läufe | Median | p95 | p99 |
|---|---|---|---|---|
| Stadt | 2 | 4,1 ms | 8,2 ms | 12,8 ms |
| Orte und Innenräume | 2 | 5,3 ms | 11,3 ms | 14,3 ms |
| Eröffnung mit Flug und Boss Mawgrid | 2 | 8,1 ms | 11,5 ms | 15,0 ms |

In diesen drei Bereichen ist das Ziel erreicht. Die übrigen Bereiche wurden nur auf Ultra gemessen.

**Alle Stufen in der Stadt**

| Stufe, Stadt | Läufe | Median | p95 | p99 |
|---|---|---|---|---|
| Sehr niedrig | 2 | 2,2 ms | 4,0 ms | 4,5 ms |
| Niedrig | 2 | 2,5 ms | 4,2 ms | 4,9 ms |
| Mittel | 2 | 3,2 ms | 5,0 ms | 6,8 ms |
| Hoch | 2 | 4,1 ms | 8,2 ms | 12,8 ms |
| Ultra | 3 | 4,6 ms | 10,0 ms | 14,9 ms |
| Extrem | 2 | 5,2 ms | 12,2 ms | 17,5 ms |
| Kino | 2 | 5,8 ms | 13,0 ms | 21,0 ms |

**Sind alle Profil-Einstellungen wirksam? Ja, seit 0.3.** In 0.2.4 waren es zwei nicht (`Lamps` und `LampShadows`). Der Prüfteil `fields` stellt jede der 31 Einstellungen um und verlangt eine messbare Änderung. Je zwei benachbarte Stufen unterscheiden sich in 15 bis 26 gemessenen Werten.

**Beim Modellwechsel im Atelier ruckelt es weiter.** Der Wert liegt bei 82 ms und damit über der Grenze von 50 ms für das Laden im Spiel. Vermutete Ursache ist das Laden im selben Bild. Der Vergleich mit 56 ms in 0.2.4 sagt nichts darüber, ob es schlimmer geworden ist: Die Prüfung lädt in 0.2.4 alle 249 Einträge des Ateliers, in 0.3.0 sind es 341, und beide Werte hängen davon ab, welche Modelle dabei sind. Dafür fehlt eine Messung je Eintrag.
