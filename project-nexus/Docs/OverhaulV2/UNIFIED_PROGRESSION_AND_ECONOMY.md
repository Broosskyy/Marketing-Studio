# Fortschritt und Wirtschaft für jede Art von Wesen

Stand 24. Dezember 2026. Zeichen ① bis ⑦ wie im [Masterplan](MASTERPLAN.md). Ohne Zeichen ist es geplant ⑤ bis ⑥. Namen sind Arbeitstitel, Zahlen Startwerte für eine Simulation.

## Zwei Arten zu wachsen

**Stärker werden** hat ein Ende. **Mehr bewirken** hat keins.

| | Stärke | Reichweite |
|---|---|---|
| Misst | wie gut du etwas kannst | wie weit deine Taten reichen |
| Heute | ① Stufe 1 bis 50, je Stufe 4 Leben, ein Talentpunkt, 100 Credits | nichts |
| Wächst durch | Erfahrung | Taten, die andere benutzen oder erinnern |
| Ende | Stufe 50, bleibt das Ende der ersten Kampagne | offen |

Zwischen einem frischen Wesen der Stufe 50 und dem bestmöglich ausgerüsteten liegt in Schaden und Haltbarkeit höchstens der **Faktor 1,6**. Sonst können Freunde nach drei Monaten Abstand nicht mehr zusammen spielen.

## Fünf Reichweiten

Der Weg vom gewöhnlichen Wesen zum Weltgestalter. Er gilt für jede Art, sieht aber überall anders aus.

| Reichweite | Du veränderst | Nachweis, immer eine Tat | Mensch, Klotzwesen, Schwarm | Stand |
|---|---|---|---|---|
| 1 **Körper** | dich selbst | eine Form gewählt und mit ihr etwas gelöst, das vorher nicht ging | Anzug · neuer Bauplan · neue Dichte | ① vier Zustände |
| 2 **Ding** | Stoff und Gegenstände | etwas gemacht, das ein **anderer** benutzt | schmiedet · gibt einen Teil von sich · verklebt Sand | ④ Pilot D |
| 3 **Ort** | Gebäude, Landschaft | ein Ort, an den jemand ohne dich zurückkehrt | Teehaus · Brücke aus Verwandten · hohler Baum | ① Terrassen, nur für dich |
| 4 **Welt** | Stoff, Gesetz, Bewohner einer eigenen kleinen Welt | jemand ist freiwillig geblieben | | ⑥ |
| 5 **Gesetz** | eine Regel, die auch andere betrifft | mehrere Welten haben zugestimmt | | ⑦ |

Jede Reichweite geht allein. Der „andere“ darf ein Bewohner des Spiels sein. Reichweite 4 und 5 machen **nicht stärker im Kampf**. Sie öffnen Möglichkeiten.

## Zwölf Teile, die sich nie vermischen

Der Auftrag verlangt getrennte Teile. Der Zweig `beings` legt dafür gerade die Klasse `Being` an ④. Heute steckt vieles davon in einem gemeinsamen Spielstand für Juno.

| Teil | Beantwortet | Änderbar | Heute in `SaveData` ① |
|---|---|---|---|
| Wesen | Wer bist du? | nie | fest Juno oder eigene Figur |
| Herkunft (Origin) | Was konntest du schon immer? | nie, andere Herkünfte lassen sich erlernen | – |
| Art (Kind) | Woraus bestehst du, wie reagierst du auf Treffer? | nur durch ein großes Ereignis | – |
| Körper (Body) | Größe, Gang, Plätze | in Formen und beim Wachsen | – |
| Wege (Path) | Worin bist du gut? | jederzeit in Ruhe, kostenlos | `skills`, `points` |
| Ausrüstung (Gear) | Was trägst du wo? | jederzeit | `items`, `equipped` |
| Fähigkeiten (Ability) | Was kannst du tun? | Plätze jederzeit | `powers` |
| Formen (Form) | Was kannst du werden? | eine aktiv, eine vorbereitet | nur zur Laufzeit |
| Bewegung | Wie kommst du hin? | über Körper und Form | fest im Code |
| Vorräte (Pools) | Wovon lebst du? | über Art und Weg | fest im Code |
| Aussehen (Looks) | Wie siehst du aus? | immer, ohne Wirkung | Lack, Aura, Spur und andere als Gegenstände |
| Taten | Was hast du getan? | wächst nur | `flags`, `records`, `campaign` |

**Harte Regel:** Aussehen wird von keiner Kampfregel gelesen. Taten sind nicht handelbar.

## Wege statt Klassen

- Man lernt beliebig viele Wege und hat **drei gleichzeitig aktiv**: einen Hauptweg, zwei Nebenwege. Wechseln kostet nichts und geht überall, wo kein Kampf ist.
- Kein Weg verlangt eine Art. Er verlangt höchstens eine Fähigkeit des Körpers, zum Beispiel „kann etwas werfen“.
- Jeder Weg hat drei Ringe: **lernen, beherrschen, lehren.** Der dritte Ring besteht daraus, dass jemand anders etwas von dir lernt, im Alleinspiel ein Gefährte.

**Aus dem Heutigen:** Die sechs Talentzweige Himmel, Waffen, Wille, Technologie, Innere Kraft und Mystik mit 27 Talenten ① werden die ersten sechs Wege. Kennungen bleiben gleich, bezahlte Punkte bleiben bezahlt. Zwei der vier Grundkräfte verlangen heute fest den Anzug. Sie verlangen künftig einen freien Platz, der etwas abfeuern oder schützen kann.

**Vier neue Wege als Vorschlag, die kein Vorbild brauchen:**

| Weg | Idee |
|---|---|
| **Statiker** | sieht, was trägt. Lässt Dinge fallen, die andere für fest halten |
| **Gastgeber** | macht Orte, an denen Gesetze freundlicher sind. Gruppen kämpfen auf seinem Boden |
| **Nachahmer** | führt die letzte Fähigkeit eines Verbündeten mit dem eigenen Körper aus |
| **Fährmann** | nimmt andere durch Hindernisse mit, die nur er überwindet |

## Ausrüstung

**Heute ①:** Ein Gegenstand ist Kennung plus Anzahl. Zwei Gewehre derselben Art sind identisch, ein doppelter Fund wird zu Credits. Güte, Verzauberung oder Hersteller lassen sich so nicht speichern.

**Künftig:** Stapelbares bleibt genau so. Einzelstücke bekommen einen eigenen Eintrag:

| Feld | Bedeutung | Grenze |
|---|---|---|
| Entwurf | Kennung aus dem Katalog | bleibt für immer gleich |
| **Güte** | wie gut dieses Stück gemacht ist: roh, brauchbar, gut, meisterlich, Lebenswerk | je Schritt 4 % |
| **Stoff** | woraus es ist, bestimmt das Verhalten | ein Hauptstoff, ein Nebenstoff |
| **Ausbau** | 0 bis 5 | je Schritt 2 %, **schlägt nie fehl** |
| **Verzauberung** | ändert eine Regel, keine Zahl: „Der letzte Schuss kommt zurück“ | höchstens zwei |
| **Kerben** | drei Erinnerungen: wer es gemacht hat, wo es war | nur Erzählung |

Die sechs **Seltenheiten** von heute bleiben im Katalog. Sie sagen nur noch, wie selten ein **Entwurf** ist, nicht wie stark. Der Spieler sieht höchstens fünf Werte. Wie Güte aussieht, regelt [NEXUS_ART_DIRECTION.md](NEXUS_ART_DIRECTION.md).

**Geteilte Sets.** Ein Set besteht aus vier Teilen und wirkt, wenn zwei oder vier davon **in der Gruppe** getragen werden, egal von wem. Ein Riese trägt den Mantel, ein Schwarm den Ring. Allein zählen Gefährten mit. So passen Sets auch zu Wesen, die nur ein einziges Teil tragen können.

**Passen statt verbieten.** Ausrüstung passt nach Platz und Trageweise ④. Findet ein Teil keinen Platz, wird es in den Kern aufgenommen: Es wirkt, ist aber nicht sichtbar. Ein *Anpasser* kann es sichtbar machen.

## Berufe

Ein Beruf ist eine Abkürzung für andere, nie ein Schloss. Bewohner des Spiels bieten alles in brauchbarer Güte an. Zwei Berufe gleichzeitig.

| Beruf | Macht | Braucht dafür |
|---|---|---|
| **Wandler** | macht aus Stoffen andere: erhitzen, kühlen, pressen ④ | Sammelnde |
| **Former** | baut Ausrüstung, Maschinen, Möbel | Wandler |
| **Anpasser** | macht Ausrüstung für Körper ohne Hände, ohne Kopf, für 0,3 m und für 30 m | Former |
| **Kartograf** | verkauft Wege, Übergänge und Gesetze fremder Welten | niemanden, nur Mut |
| **Fuhrwerk** | bringt Fracht, auch lebende und unerlaubte | Kartografen |
| **Pfleger** | heilt beschädigte Orte, zieht Pflanzen und Tiere | Wandler |
| **Lehrer** | gibt Fähigkeiten an Wesen weiter, deren Art sie nicht kennt | Schüler anderer Art |

Der Anpasser ist der Beruf, den nur ein Spiel mit so verschiedenen Körpern haben kann. Er verbindet die Märkte der Arten.

## Wirtschaft

**Vorhanden ①:** im Einzelspiel ein Markt, der bei vielen gleichen Verkäufen nachgibt und nie teurer ankauft als verkauft. Online ein Journal mit doppelter Buchführung, 500 Credits Start, höchstens 3000 Credits Verdienst am Tag, Gebühren von 5 % beim Tausch, 2 % beim Einstellen und 8 % beim Verkauf.

**Was die Rechnung zeigt:** Gebühren allein halten kein Geld stabil. Wer am Tag 1500 Credits verdient, müsste 15.000 Credits im Auktionshaus umsetzen, damit 10 % Gebühren sie wieder herausnehmen. Es braucht also Ausgaben, die Freude machen.

| Geld entsteht durch | Geld verschwindet durch |
|---|---|
| Aufträge, Trinkgeld, Fracht im Auftrag des Spiels | Gebühren ① |
| Taten zum ersten Mal | **Gemeinschaftsbau:** Eine Brücke, ein Bahnhof, eine Turmuhr kostet Credits von vielen. Das Geld ist weg, der Ort bleibt, mit Namensliste |
| Verkauf an Bewohner, mit nachgebendem Preis ① | Fahrten mit großen Schiffen, Umbauten |
| | Unterricht, Herstellung nach Maß |
| **nie durch** Stoff aus eigenen Welten | **nie durch** Reparaturzwang oder Verlust beim Aufwerten |

**Messwert:** Credits je aktivem Konto. Wächst er mehr als 5 % in der Woche, startet ein größerer Gemeinschaftsbau. Preise werden nicht heimlich verändert.

**Die eigene Welt ist die gefährlichste Stelle.** Wer Gesetze selbst setzt, könnte Gold regnen lassen. Deshalb hat jede Welt eine **Ausfuhr**: Hinaus darf, was man hineingebracht hat, dazu eine feste kleine Menge je Woche. Stoff wird schon im Piloten in Gramm gebucht ④, das Zählen ist also möglich.

| Angriff | Schutz | Stand |
|---|---|---|
| Verdoppeln | jede Buchung doppelt, vor der Antwort auf der Platte, Anfragen mit Nummer | ① geprüft mit hartem Abbruch |
| Verdoppeln von Einzelstücken | eindeutige Nummer je Stück, nur vom Server vergeben | fehlt |
| Bots | Tagesgrenze. Dazu sinkender Ertrag derselben Tat | ① Grenze, Rest fehlt |
| Preise treiben | Höchstpreis 250.000. Dazu Anzeige der letzten 20 Verkäufe | ① Grenze, Rest fehlt |
| Handel mit echtem Geld | neue Konten handeln erst nach 72 Stunden, Geschenke an Fremde begrenzt | fehlt |
| Einzelspielstand verändern | Einzelspiel und Server mischen sich nie. Hinüber gehen nur Aussehen und Taten ohne Wert | ① getrennt |

**Kein Verkauf von Stärke, keine bezahlten Zufallsziehungen.** Zufällige Funde im Spiel bleiben, und jeder Entwurf hat zusätzlich einen Weg ohne Zufall.

## Vom heutigen Spielstand dorthin

| Schritt | Inhalt | Alte Spielstände |
|---:|---|---|
| 1 | **Unbekanntes aufheben.** Heute löscht das Laden jeden Gegenstand, den der Katalog nicht kennt. Künftig wandert er in eine Liste „unbekannt“ und kommt zurück, sobald er wieder bekannt ist | unverändert |
| 2 | **Neue Datei für neue Fassung.** Öffnet man heute einen neueren Spielstand mit einem älteren Spiel, beginnt es still einen leeren und überschreibt nach zweimaligem Speichern auch die Sicherung (im Code gelesen, nicht ausprobiert). Die ausgelieferten Testversionen lassen sich nicht mehr ändern. Deshalb bekommt Fassung 4 einen eigenen Dateinamen | bleiben als Fassung 3 liegen |
| 3 | **Ein Wesen als Ansicht.** `Being` liest aus dem Spielstand, gespeichert wird weiter wie bisher ④ | unverändert |
| 4 | **Einzelstücke daneben.** Neue Liste, alte Stapel bleiben. Ein altes Gewehr wird ein Stück der Güte „gut“, ohne Verlust | werden beim Laden ergänzt |
| 5 | **Wege.** Talente behalten Kennung und Punkte | gleich |
| 6 | **Mehrere Wesen je Konto** mit gemeinsamer Truhe | das bisherige ist das erste |
| 7 | **Bank.** Neue Buchungsart für Einzelstücke, altes Journal bleibt lesbar | gleich |

Schritt 1 und 2 sind klein und sollten vor jeder Änderung an der Fassung kommen.

## Woran wir merken, dass es stimmt

1. Eine Simulation mit 1000 Konten über 180 Tage hält die Credits je Konto innerhalb von ±15 %. **Gibt es noch nicht.**
2. Fünf verschiedene Wesen erreichen Stufe 50 mit derselben Kampagne in höchstens 20 % Zeitunterschied.
3. Ein Testspieler erreicht jede Reichweite ohne geschenkte Punkte oder Gegenstände.
4. Neulinge erklären den Unterschied zwischen Weg, Form und Ausrüstung nach drei Stunden in eigenen Worten.

## Von dir zu entscheiden

1. Bleibt Stufe 50 das Ende der Stärke, und danach zählt nur noch Reichweite?
2. Drei aktive Wege, oder lieber weniger und schärfer?
3. Geteilte Sets über mehrere Wesen: ausprobieren?
