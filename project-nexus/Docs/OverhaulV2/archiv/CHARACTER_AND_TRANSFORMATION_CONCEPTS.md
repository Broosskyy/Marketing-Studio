# Charaktere und Verwandlungen (Archiv)

> Ersetzt durch [CHARACTER_DIVERSITY_CATALOG.md](../CHARACTER_DIVERSITY_CATALOG.md) (Urteil über diese 56 und 32 neue Wesen). Das Kapitel „Verwandlungssystem“ ist die Grundlage für TRANSFORMATION_ARCHITECTURE.md. Dieser Text bleibt als Quelle erhalten.

Stand: Konzeptkatalog zur Auswahl. **Keine dieser Figuren ist gebaut.** Produktion erst nach deiner visuellen Freigabe. Alle vorhandenen Figuren und Formen bleiben erhalten.

<!-- figuren:anfang -->
**Bilder zu allen 56 Konzepten:** [figuren/uebersicht.html](../figuren/uebersicht.html) öffnen (Doppelklick genügt), dort anhaken und die Auswahl kopieren. Ehrliche Prüfung je Konzept: [figuren/PRUEFTABELLE.md](../figuren/PRUEFTABELLE.md).
<!-- figuren:ende -->

## Warum die heutigen Formen gleich wirken

Aus Code und Aufnahmen des echten Builds:

| Beobachtung | Beleg |
|---|---|
| Alle Menschen, Anzüge und menschlichen Gegner teilen **ein Skelett mit 28 Gelenken** und dieselben 112 Bewegungen | `Kit/Rig.cs`, `Resources/Anims/heroes.bytes` |
| Der schwere BASALT läuft wie der leichte HALCYON: gleiches Tempo (6,60 m/s), gleiche Fußhöhe (23,8 cm) | Messung `gait` |
| Es gibt zwei Anzüge. Overdrive und Ascended sind Leuchtzustände derselben Körper | `Player/Suit.cs` |
| Jede Verwandlung läuft gleich ab: Platten fliegen aus dem Rückenpack, Ring, Lichtkugel | `Suit.Wear` |
| Unterschiede entstehen vor allem durch Farbe, Muster und Aura | 6 Lacke, 8 Shiny-Familien, 4 Auren |

Mehr Modelle allein würden das nicht lösen. Verschiedenheit braucht **eigene Körper, eigenen Gang und eigene Art der Verwandlung.**

## Sechs Prüffragen für jedes Konzept

1. Erkennt man die Figur als **schwarzen Umriss** neben allen anderen?
2. Erkennt man sie **am Gang**, wenn alles grau ist?
3. Spielt sie sich anders, nicht nur stärker?
4. Hat ihre Verwandlung einen **eigenen Vorgang**?
5. Hat sie ein **Hauptmaterial**, das sonst keine andere hat?
6. Verzichtet sie auf Zacken, Flügel und Leuchtlinien, oder gibt es dafür einen Grund?

Mindestens fünf Ja, sonst geht das Konzept zurück.

## Skelettfamilien

| Kürzel | Familie | Körper | Stand |
|---|---|---|---|
| **M** | Mensch | 28 Gelenke, Finger, Gesicht | vorhanden |
| **S** | Schwer | kurze Beine, lange Arme, eigene Schwerpunkte | neu |
| **K** | Klein | großer Kopf, schnelle Schritte, Klettern | neu |
| **V** | Vierbeiner | Wirbelsäule, Schweif, vier Gangarten | neu (heutige Tiere bewegen sich per Formel) |
| **G** | Gleitend | kein Bodenkontakt, Stoff oder Flüssigkeit | neu |
| **R** | Riese | Mensch oder Schwer ab 4 m, Schritte mit Wirkung | neu, für Bosse und ultimative Formen |
| **X** | Sonderform | Schwarm, viele Beine, Faltkörper | je Figur eigene Lösung |

## Verwandlungssystem

| Ebene | Was sie ist | Ändert Werte? |
|---|---|---|
| Grundfigur | Körper, Gesicht, Herkunft | nein |
| Klasse | Rolle im Kampf | ja |
| Ausrüstung | sichtbare Teile je Platz | ja |
| Skin, Lack, Shiny, Aura | nur Aussehen | **nein** |
| **Form** | vollständige Verwandlung mit eigenem Körper und eigenen Fähigkeiten | ja, gegen Porto |
| Kraftschub | kurze Steigerung, zum Beispiel Overdrive | ja, Sekunden |
| Ultimative Form | seltene Steigerung **einer** Form | ja, einmal je Kampf |
| Reiseform | nur Bewegung, zum Beispiel Fuchs oder Kranich | nur außerhalb des Kampfes |

**Regel gegen „eine Figur kann alles“:** eine Klasse, **eine aktive und eine vorbereitete Form**. Wechsel nur mit Abklingzeit. Jede Form hat mindestens eine Tätigkeit, die sie *nicht* kann. Der Golem springt nicht, die Flutgestalt trägt nichts, der Papierfalter fürchtet Feuer und Wasser.

**Fortschritt:** Siegel durch eine Geschichte erhalten, dann drei Stufen durch Benutzen: *vertraut* (zweite Fähigkeit), *vereint* (eigene Bewegung), *vollendet* (ultimative Form). Keine Zufallsziehung.

**Ausrüstungsprofile:** *voll* (alle Plätze sichtbar, Menschen), *angepasst* (Umhang, Gürtel, Schmuck und Waffe bleiben, Rest gehört zur Form), *verborgen* (Werte zählen, sichtbar ist nur ein Zeichen wie ein Anhänger).

**Zehn Vorgänge der Verwandlung**, Dauer im Kampf höchstens 1,2 s, sonst bis 4 s und immer abbrechbar:

| Vorgang | Beispiel | Klang |
|---|---|---|
| Zusammenbau | HALCYON (vorhanden) | Metall, Servos |
| Eid | Rüstungsteile erscheinen am Körper, während die Worte gesprochen werden | Glocke, Leder |
| Schichtung | Steine rollen heran und stapeln sich | Mahlen |
| Auflösung | Körper wird zu Wasser und erhebt sich neu | Wasser, Stille |
| Wachstum | Rinde, Fell, Geweih wachsen | Knarren, Atem |
| Faltung | Figur klappt sich aus einem Blatt auf | Papier |
| Maskierung | Tuch vors Gesicht, dahinter ist jemand anderes | Stoff, Holz |
| Umriss | Schatten steht vom Boden auf | tiefes Summen |
| Überblendung | zwei Bilder derselben Person verschieben sich | Bandrauschen |
| Einstieg | man steigt wirklich in die Maschine | Druckluft |

<!-- figuren:anfang -->
### Umsetzbare Beschreibung

Grundlage für den Code. Die Namen in `Schreibmaschinenschrift` sind die Felder aus `Core/Forms` (`FormDef`, `ShiftWay`, `ShiftStage`, `Changer`). Was dort noch fehlt, ist mit **neu** gekennzeichnet und ein Vorschlag.

#### Arten von Formen

| Art (`FormKind`) | Beispiele | Dauer | Endet in | Ausrüstung | Besonderheit |
|---|---|---|---|---|---|
| `Self` | Zivilperson | immer | – | voll | Ausgangspunkt, kostet nichts |
| `Armour` | A1, D6, HALCYON | bis man sie ablegt | Person | voll | Körper bleibt menschlich |
| `Element` | B1, B5, B9 | bis man sie ablegt | Person | verborgen | Körper wird zu einem Stoff |
| `Creature` | E1, E4, E7, G1 | bis man sie ablegt | Person | angepasst | eigenes Skelett, eigene Kamera |
| `Union` | A8, D5, G4 | bis die Helfer fehlen | Person | voll oder verborgen | Lebenspunkte hängen an den Helfern |
| `Frame` | D3 | bis zum Aussteigen | Person | verborgen | man steigt ein und wieder aus |
| `Surge` | Overdrive | Sekunden (`Lasts`) | `Base` | wie Grundform | nur aus der passenden Form heraus |
| `Ultimate` | Ascended, C7 | Sekunden, einmal je Kampf | `Base` | wie Grundform | `OncePerFight` |
| `Travel` | Kranich von G1, Fuchs | bis ein Kampf beginnt | Person | angepasst | im Kampf gesperrt |

#### Datenfelder einer Form

| Gruppe | Felder | Regel |
|---|---|---|
| Kennung | `Id`, `Net`, `Name`, `Kind`, `Ready` | `Id` und `Net` ändern sich nie mehr. `Ready = false` heißt: nur Konzept, erscheint nirgends im Spiel |
| Körper | `Body`, `Base` | verweist auf `BodyPlan` mit Skelett, Maßen, Gang, Kamera und Stimme |
| Vorgang | `Way` | verweist auf `ShiftWay`, siehe unten |
| Ausrüstung | `Gear`, `Weapons`, **neu** `Sign` | `Sign` ist das sichtbare Zeichen bei verborgener Ausrüstung, zum Beispiel ein Anhänger |
| Können | `Can`, `Powers` | Jeder Form muss mindestens eine Bewegungsart fehlen. Das lässt sich automatisch prüfen |
| Preis | `Needs`, `Takes`, `Lasts`, `Rest`, `OncePerFight`, `NeedsGround` | Energie wird erst abgezogen, wenn der Beginn erlaubt ist |
| Werte | `Deals`, `Suffers`, `Thirst` | nur Faktoren. Im Mehrspieler gelten eigene, gedeckelte Werte |
| Oberfläche | **neu** `Origin`, `Edge`, `Matter` | Punkt, an dem der Vorgang beginnt (Fuß, Brust, Hand, Kopf), Breite der Übergangskante in Metern, Material an der Kante |

#### Phasen

| Phase | Was geschieht | Steuerung | Treffer |
|---|---|---|---|
| 1. Anfrage | Energie, Platz, Boden, Abklingzeit prüfen (`Check`) | frei | normal |
| 2. Ansatz | Haltung und erstes Geräusch, der alte Körper bleibt | eingeschränkt (`Move`) | ein schwerer Treffer wirft zurück (`Breaks`), danach 35 % der Abklingzeit |
| 3. Übergang | Oberfläche wandelt sich (`Reveal`). Am Beginn der Stufe mit `Switch` wechseln Körper, Trefferzone, Kamera und Können **im selben Takt** | eingeschränkt oder fest | verringert (`Suffers`), kein Abbruch mehr |
| 4. Abschluss | neuer Körper steht, letztes Geräusch | frei | normal |
| 5. Getragen | eigener Gang, eigene Fähigkeiten | frei | nach `Suffers` der Form |
| 6. Rückweg | kürzer als der Hinweg, jederzeit auslösbar | frei | nie schlechter als normal |

Eingaben während 2 bis 4 werden gemerkt und danach einmal ausgeführt (**neu**, höchstens 0,3 s alt). Außerhalb des Kampfes bricht jede Bewegungstaste den Ansatz ab (**neu**, der Code kennt bisher nur den Abbruch durch einen schweren Treffer).

#### Zeiten: hier passt der Code noch nicht zur Regel

Die Regel lautet: im Kampf höchstens 1,2 s. Fünf der sieben neuen Vorgänge und zwei der drei vorhandenen sind länger, wenn man ihre Stufen zusammenzählt:

| Vorgang | Hinweg heute | im Kampf | Vorgang | Hinweg heute | im Kampf |
|---|---|---|---|---|---|
| `plates` | 2,45 s | 1,2 s | `fold` | 1,40 s | 1,2 s |
| `flare` | 0,70 s | 0,70 s | `swarm` | 1,60 s | 1,2 s |
| `ascend` | 2,10 s | 1,2 s | `leap` | 1,20 s | 1,20 s |
| `shell` | 2,50 s | 1,2 s | `shadow` | 1,05 s | 1,05 s |
| `pour` | 1,30 s | 1,2 s | `enter` | 2,60 s | 1,2 s |

**Vorschlag (neu):** ein Faktor `Haste = min(1, 1,2 / InLength)`, beim Beginn einmal festgelegt, wenn man im Kampf ist. Er kürzt alle Stufen und Marken gleichmäßig. So bleibt es ein einziger Datensatz, und der lange Auftritt ist außerhalb des Kampfes zu sehen. Ob auch HALCYON im Kampf schneller werden soll, ist eine Entscheidung am Spielgefühl und deshalb deine.

#### Vorgänge und ihre Technik

| Vorgang | `Way` / `Reveal` | Pilot | So entsteht das Bild | Am Handy |
|---|---|---|---|---|
| Zusammenbau | `plates` / `Plates` | HALCYON | Teile fliegen auf Bahnen und rasten ein | vorhanden |
| Eid | **neu** `oath` / `Plates` | A1 | Teile entstehen am Körper, je Wort eine Gruppe, Riemen ziehen an | gleich, weniger Gruppen |
| Entzünden | **neu** `kindle` / `Glow` | A8 | Laternen gehen nacheinander an, Licht legt den Körper frei | leuchtende Flächen, höchstens zwei echte Lichter |
| Schichtung | `shell` / `Grow` | E1 | feste Steingruppen steigen von unten in ihre Endlage | höchstens zwölf Gruppen |
| Auflösung | `pour` / `Melt` | B5 | alter Umriss sinkt zusammen, neue Oberfläche steigt aus der Lache | undurchsichtiger Kern, nur der Rand durchsichtig |
| Umriss | `shadow` / `Melt` | B9 | flacher Schatten löst sich vom Boden und richtet sich auf | eine flache Form, keine Transparenz |
| Faltung | `fold` / `Fold` | G1 | Flächen drehen sich um feste Kanten, zwischen zwei Gestalten immer über das flache Blatt | gleich, wenige Dreiecke |
| Maskierung | `leap` / `Stretch` | E7 | Maske vors Gesicht, Rauch verdeckt den Wechsel, der Sprung landet auf vier Pfoten | Rauch als drei bis fünf Bilder statt Volumen |
| Schwarm | `swarm` / `Swarm` | G4 | Körper zerfällt in viele gleiche Kleinkörper, die sich neu sammeln | 80 statt 200, ein gemeinsames Netz |
| Einstieg | `enter` / `Enter` | D6 | Helm und Anzug schließen sich mit Handgriffen um die Person | gleich |
| Platz nehmen | **neu** `sit` / `None` | C3 | nur Haltung, lose Dinge ringsum heben sich | gleich, weniger Dinge |
| Anseilen | keiner | F2 | keine Verwandlung, nur Ausrüstung anlegen | gleich |

Weitere Vorgänge aus dem Katalog (Guss, Beschriftung, Erde, Nebel, Radieren, Abspielen, Umziehen) lassen sich aus denselben neun `Reveal`-Arten bauen. Sie brauchen neue Stufen und neues Material, aber keine zehnte Technik.

#### Marken für Animation, Klang, Effekte und Kamera

Eine Marke ist ein Name und ein Zeitpunkt in einer Stufe (`Marks`). Alle vier Bereiche hören auf dieselbe Marke, dadurch bleiben sie zusammen.

| Marke | Animation | Klang | Effekt | Kamera |
|---|---|---|---|---|
| `call`, `breath`, `crease`, `touch` | Ansatzhaltung | erster, leiser Ton des Materials | kleiner Ursprung bei `Origin` | rückt 10 % heran |
| `lock`, `crack`, `drop`, `hatch` | Zucken der betroffenen Stelle | je Marke ein Schlag, Tonhöhe steigt | Staub, Tropfen, Funken der eigenen Materie | nichts |
| `switch` (kommt aus den Regeln) | Skelett und Clip-Satz wechseln | Pause von etwa 80 ms | dichteste Stelle, verdeckt den Wechsel | gleitet in 0,35 s auf `CameraDef` des neuen Körpers |
| `stamp`, `burst`, `snap`, `trade` | Hauptbewegung | lautester Punkt | ein einziger großer Akzent | kurzer Stoß, abschaltbar |
| `done` | Gang übernimmt | Raumklang der neuen Form | alles klingt in 0,5 s aus | frei |
| `broken` (kommt aus den Regeln) | Taumeln in der alten Form | abgerissener Ton | Materie fällt zu Boden | nichts |

Grenzen für alle: höchstens drei helle Blitze je Sekunde, Kamerastoß und Blitze einzeln abschaltbar, jede Marke auch ohne Ton erkennbar.

#### Ausrüstungsprofil je Platz

| Platz | `Full` | `Adapted` | `Hidden` |
|---|---|---|---|
| Kopf, Oberkörper, Schultern, Arme, Handschuhe, Beine, Schuhe | sichtbar | gehört zur Form | unsichtbar |
| Umhang, Gürtel, Schmuck | sichtbar | sichtbar, an Haltepunkten der Form | nur das Zeichen (`Sign`) |
| Waffe | in der Hand | in der Hand oder am Körper, wenn `Weapons` | weg, die Form kämpft selbst |
| Lack, Muster, Aura | ja | auf der Form | nur als Farbton der Materie |
| **Werte der Ausrüstung** | **zählen** | **zählen** | **zählen** |

Fehlt einer Form ein Haltepunkt, gilt für diesen Platz `Hidden`. Es darf nie ein Teil in der Luft hängen. Das Menü zeigt je Form, welche Plätze man sieht.

#### Grenzen

- Eine aktive und eine vorbereitete Form (`Now`, `Prepared`), nie zwei Vorgänge gleichzeitig.
- Vor größeren Körpern wird der freie Platz geprüft (`Refusal.Room`). **Neu:** dieselbe Prüfung noch einmal bei `Switch`. Ist der Platz inzwischen weg, bricht der Vorgang mit `broken` ab.
- Rückweg an einer Stelle, an der die Person nicht stehen kann (enger Schacht, Wand, tiefes Wasser): nächster freier Punkt im Umkreis von 2 m, sonst bleibt die Form noch bestehen.
- Tod, Zwischenszene und Ladebildschirm setzen sofort um (`Set`), ohne Vorgang.
- Leistung: während eines Vorgangs sind beide Körper kurz gleichzeitig geladen. Ziel: höchstens zwei Vorgänge in voller Qualität im Bild, alle weiteren als kurze Überblendung.

#### Mehrspieler

Der Server rechnet mit derselben Klasse `Changer`. Übertragen wird nur der Zustand, nie eine Marke. Marken entstehen auf jedem Gerät selbst aus Stufe und Zeit.

| Feld | Bits | Wer bekommt es |
|---|---|---|
| Form `Now` | 8 | alle |
| Vorgang läuft | 1 | alle |
| Zielform `Next`, Rückweg, Stufe, Zeit in der Stufe, `Haste` | 8 + 1 + 3 + 6 + 1 | alle, nur während eines Vorgangs |
| Vorbereitete Form, Restzeit, schon benutzt | 8 + 6 + 1 | nur der eigene Spieler |

Das sind je Figur 9 Bit in Ruhe und 28 Bit während eines Vorgangs. Bei 30 Zuständen je Sekunde ergeben acht gleichzeitige Vorgänge höchstens rund 840 Byte je Sekunde und Empfänger, bevor unveränderte Werte weggelassen werden. **Das ist gerechnet, nicht gemessen.** Die Trefferzone wechselt auf dem Server im Takt von `Switch`. Das eigene Gerät darf Ansatz und erstes Geräusch sofort zeigen und wartet mit dem Körperwechsel auf die Bestätigung. Im Wettkampf bekommen alle Formen gedeckelte Werte, und Größe darf kein reiner Nachteil sein.

#### Prüfungen, die der Code von Anfang an haben sollte

1. Jede Form mit `Ready = true` hat einen vorhandenen Körper, einen vorhandenen Vorgang und mindestens eine fehlende Bewegungsart.
2. Jeder Hinweg und jeder Rückweg enthält genau eine Stufe mit `Switch` und endet mit `done`.
3. Im Kampf dauert kein Hinweg länger als 1,2 s.
4. Jede Marke kommt genau einmal, auch bei sehr langen Bildern.
5. Server und Gerät kommen aus gleichen Eingaben zum gleichen Zustand.
6. Nach jedem Vorgang stimmen Ausrüstungswerte, Lebenspunkte und Energie mit vorher überein, abzüglich des Preises.
<!-- figuren:ende -->

## Katalog: 56 Konzepte

Spalte F ist die Skelettfamilie. ★ = Vorschlag für die Pilotgruppe.

### A. Klassische Fantasy

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| A1 ★ | Eidritterin | M | breite Plattenrüstung, halblanger Mantel, Turmschild, matter Stahl mit Emaille | schwer über die Ferse, Schild führt | Gibt vor dem Kampf ein Versprechen und wird stärker, solange sie es hält | Eid |
| A2 | Glockenträger | S | Hüne mit Bronzeglocke auf dem Rücken, Kettenhemd | wiegend | Jeder Hammerschlag läutet und heilt in Wellen | Eid |
| A3 ★ | Runenschreiber | M | hager, Tintenrobe, Papierrollen am Gürtel | leise, Hände immer in Bewegung | Schreibt Zeichen in die Luft, Reihenfolge ergibt den Zauber | Überblendung |
| A4 | Waldläuferin | M | kurzer Umhang, Langbogen, Leder und Leinen | tief, federnd | Legt Fährten und schießt um Ecken | Wachstum |
| A5 | Nebelklinge | K | klein, Kapuze, zwei kurze Dolche | trippelnd, erstarrt oft | Lebt von Position, stirbt an offenen Flächen | Umriss |
| A6 | Fellträger | M | nackte Arme, Wolfspelz, zwei Handäxte | vornübergebeugt | Je weniger Leben, desto schneller, muss rechtzeitig aufhören | Wachstum |
| A7 | Hainwächterin | M/V | Rindenmantel und Geweihstab, als Bärin massig | aufrecht, dann vierbeinig | Heilt als Mensch, schützt als Bärin | Wachstum |
| A8 | Laternenruferin | M | viele kleine Laternen am Stab | schleppend | Jede Laterne ist ein Helfer. Wird sie gelöscht, fehlt er | Überblendung |
| A9 | Totengräber | M | alter Mann, Spaten, Lehm an den Stiefeln | müde, unaufhaltsam | Freundlicher Nekromant: bittet Tote um Hilfe und begräbt sie danach | Umriss |
| A10 | Stiller Schritt | M | barfuß, Leinen, langer Stab | gleitend, kein Laut | Lenkt Angriffe um, statt zu blocken | keine, reine Haltung |

### B. Elemente

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| B1 ★ | Glutkern | S | Schlackenkruste über flüssigem Kern, tropfend | stampfend, hinterlässt Glut | Kühlt beim Stehen aus und wird hart, heizt sich beim Angriff auf und wird verletzlich | Schichtung |
| B2 | Reifgestalt | M | milchiges Eis, Kanten brechen und wachsen nach | gleitet auf eigener Eisbahn | Baut Wege, die schmelzen | Wachstum |
| B3 | Blitzläufer | X | nur ein Umriss aus Lichtbögen | springt von Leiter zu Leiter | Bewegt sich nur zwischen Metall oder Wasser | Auflösung |
| B4 | Scholle | S | Erdbrocken mit Wiese auf den Schultern | auf Fäusten | Trägt Gelände mit sich, auf ihm kann man stehen | Schichtung |
| B5 ★ | Flutgestalt | G | klares Wasser, innen treiben Blätter | fließt, passt unter Türen durch | Nimmt Gegner mit, kann nichts tragen | Auflösung |
| B6 | Segelwind | G | leere Tücher in Menschenform | tanzt | Verschiebt Geschosse und Freunde | Auflösung |
| B7 | Dornmutter | X | Rankengeflecht mit einem Gesicht aus Blüten | wandert auf Wurzeln | Beherrscht einen Ort, ist fern davon schwach | Wachstum |
| B8 | Prisma | M | aufrechte Glasscheiben, die Licht brechen | ruhig, fast steif | Teilt Strahlen auf, heilt mit Weiß, trennt mit Farben | Überblendung |
| B9 | Tintenschatten | X | flach am Boden, erhebt sich zum Schlag | als Schatten an Wänden | Unverwundbar im Dunkeln, hilflos im Licht | Umriss |

### C. Übermenschliche

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| C1 | Vorsprung | M | Sportkleidung, Schal, sonst nichts | sprintet, bremst über zehn Meter | Je länger geradeaus, desto stärker, Kurven kosten | Überblendung |
| C2 | Lastenheber | S | Hafenarbeiter, gewaltige Schultern, Overall | schwer, freundlich | Wirft, was herumsteht, auch Autos | Wachstum |
| C3 ★ | Ruhige Hand | G | ältere Frau, sitzt in der Luft, Mantel, Teetasse | schwebt sitzend | Hält bis zu fünf Gegenstände und Gegner in der Schwebe | keine, nimmt Platz |
| C4 | Nachhall | M | Lederjacke voller Lautsprecherstoff | im Takt | Trifft im Rhythmus doppelt, auch taub spielbar durch Licht | Überblendung |
| C5 | Niemand | M | glatte graue Figur ohne Gesicht | kopiert den Gang anderer | Übernimmt den Umriss des letzten Besiegten | Maskierung |
| C6 | Randnotiz | X | halb gezeichnet, steht neben sich | fehlt jedes dritte Bild | Lässt eine Kopie zurück und tauscht mit ihr | Überblendung |
| C7 | Tagstern | G | aufrechte Gestalt mit Strahlenkranz wie ein Kleid, keine Flügel | steht in der Luft | Je höher die Sonne, desto stärker, nachts sparsam | Umriss |

### D. Cyberpunk und Technik

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| D1 | Straßenchirurg | M | Kittel, vier dünne Zusatzarme | ruhig, Arme arbeiten weiter | Tauscht mitten im Kampf Teile an sich und Gegnern | Einstieg |
| D2 | Mannequin | M | Porzellanhaut, sichtbare Kugelgelenke | zu perfekt, stoppt exakt | Jede Haltung ist eine Fähigkeit | Zusammenbau |
| D3 | Ladekran | S | gelber Kasten, Knie nach hinten, ein Haken | hydraulisch | Zieht Gegner und Kisten, keine Schusswaffe | Einstieg |
| D4 | Rauschen | M | Regenmantel aus schlechtem Fernsehbild | unauffällig | Übernimmt Kameras, Türen und Drohnen | Überblendung |
| D5 | Drohnenhirtin | M | Filzmantel, Hirtenstab mit Antenne, sechs kleine Drohnen | schlendert | Kommandiert, statt selbst zu schießen | keine |
| D6 ★ | Taucherglocke | S | runder Messinghelm, Schläuche, Bleischuhe | unter Wasser geschickt, an Land langsam | Eigene Luftblase: Druck, Sog, Schutz für andere | Einstieg |
| D7 | Achtbein | X | Postkiste auf acht Beinen | krabbelt an Wänden | Transportiert Freunde und Lasten | Zusammenbau |

### E. Mystisch und nichtmenschlich

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| E1 ★ | Torwächter | S | Golem aus Mauersteinen, im Bauch ein kleines Tor | Last von Seite zu Seite | Stellt sich als Mauer hin, Freunde gehen durch sein Tor | Schichtung |
| E2 | Unzustellbar | G | Gespenst aus alten Umschlägen | flattert | Trägt Botschaften durch Wände | Faltung |
| E3 | Wurzelkind | K | Knolle mit Blattschopf | hüpft, gräbt sich ein | Pflanzt Fallen und Heilbeeren | Wachstum |
| E4 | Jungdrache | V | gedrungen, warme Schuppen, zu große Pfoten | tapsig, später majestätisch | Wächst über die Kampagne mit | Wachstum |
| E5 | Zinseintreiber | M | überlanger Herr im Anzug, höfliche Hörner | geschäftsmäßig | Verleiht Kraft und verlangt sie zurück | Maskierung |
| E6 | Sternkarte | G | leerer Umriss, innen ein Nachthimmel | driftet | Verbindet Gegner zu Sternbildern, alle leiden gemeinsam | Umriss |
| E7 ★ | Fuchsgeist | V | rauchiges Fell, mehrere Schweife, Papierlaterne im Maul | schnürt, springt weit | Reise- und Täuschungsform, jeder Schweif ist ein Trick | Maskierung |
| E8 | Wandernder Leuchtturm | R | Steinturm auf Beinen, ein Lichtauge | jeder Schritt bebt | Weltboss oder Form für eine ganze Gruppe | Schichtung |
| E9 | Fingerhut | K | 40 cm, Näherin mit Nadel, reitet auf dem Begleiter | auf fremden Schultern | Kämpft an Bossen statt gegen sie | Überblendung |
| E10 | Pilzvolk | K | drei Kappen, ein Wille | im Gänsemarsch | Eine Figur aus drei Körpern | Wachstum |

### F. Modern und taktisch

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| F1 | Grenzschützer | M | Schutzweste, Funkgerät | diszipliniert | Deckung, Rauch, Gruppenbefehle | keine |
| F2 ★ | Seilschaft | M | Abenteurerin mit Seilen, Haken, vollem Rucksack | sicher auf jedem Untergrund | Klettert, sichert andere, kämpft mit Umgebung | keine |
| F3 | Kautionsjäger | M | langer Mantel, Fangnetz | breitbeinig | Bekommt mehr, wenn Gegner überleben | keine |
| F4 | Strandgut | M | Tarnnetz aus Müll und Algen | kriecht | Scharfschützin, gewinnt durch Geduld | Umriss |
| F5 | Ersthelfer | M | Signalfarben, Rucksack, Trage | rennt immer | Rettet mitten im Kampf, trägt keine Waffe | keine |
| F6 | Schrauberin | M | Overall, Werkzeuggurt | zielstrebig | Baut Geschütze aus dem Schrott der Gegner | keine |

### G. Eigene Ideen

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| G1 ★ | Papierfalter | X | ein einziges Blatt: Person, Kranich, Boot, Klinge | klappt statt zu gehen | Vier Faltungen, jede eine Bewegungsart, brennbar | Faltung |
| G2 | Spieluhr | M | mechanische Tänzerin mit Schlüssel im Rücken | dreht, wird langsamer | Muss aufgezogen werden, am besten von Freunden | Einstieg |
| G3 | Marionette | X | Holzfigur an Fäden, die nach oben verschwinden | zu leicht | Kann die Fäden benutzen, um oben zu sein | Maskierung |
| G4 | Schwarm | X | zweihundert Tauben in Menschenform | zerstiebt | Schaden nimmt Vögel weg, Brot bringt sie zurück | Auflösung |
| G5 | Teppichreiter | G | gemusterter Teppich mit eigenem Willen | wogt | Reittier, Schild und Schlagwaffe in einem | keine |
| G6 | Tonband | M | Figur mit zwei Spulen auf der Brust | spult zurück | Nimmt fünf Sekunden auf und spielt sie als Helfer ab | Überblendung |
| G7 | Kostümkiste | M | Schauspieler, alles sichtbar genäht | jede Rolle anders | Spielt schlecht einen Ritter, bis das Publikum ihm glaubt | Maskierung |

<!-- figuren:anfang -->
### Geschärft nach den Bildern

Die Nummern bleiben gleich, die Tabellen oben zeigen weiter den ursprünglichen Stand. Hier steht, was sich beim Zeichnen geändert hat und warum.

| Nr. | Name | Verwandlung jetzt | Änderung und Grund |
|---|---|---|---|
| A2 | Glockenträger | Guss: flüssige Bronze läuft über Rücken und Arme, beim ersten Ton erstarrt sie zur Glocke | Vorgang vom Eid getrennt (Guss), damit er nicht A1 wiederholt |
| A3 | Runenschreiber | Beschriftung: Tinte läuft aus den Ärmeln und schreibt die Robe Zeile für Zeile auf den Körper | Überblendung durch Beschriftung ersetzt |
| A4 | Waldläuferin | Flechten und Blattränder wachsen über Leder und Umhang | Material von Leder auf Flechten geschärft, Vorgang bleibt nahe an A7 |
| A5 | Nebelklinge | Nebel kriecht am Boden zusammen und wird zu Tuch | Vorgang von Umriss auf Nebel geändert; Spielweise bleibt ein bekannter Meuchler |
| A7 | Hainwächterin | Rinde reißt am Rücken auf, die Schultern wachsen, die Hände werden Pranken | zeigt beide Körper in einem Bild |
| A8 | Laternenruferin | Entzünden: Laterne um Laterne geht an, jede beleuchtet ein weiteres Stück von ihr | Überblendung durch Entzünden ersetzt |
| A9 | Totengräber | Erde rieselt aufwärts und wird zu Mantel und Hut | Vorgang von Umriss auf Erde geändert |
| A10 | Stiller Schritt | keine Verwandlung, eine Haltung: Der Atem wird sichtbar, der Stoff kommt zur Ruhe | schwächstes Konzept der Familie: Vorgang und Material fehlen, Vorschlag: Kampfhaltung für alle Klassen statt eigener Figur |
| B1 | Glutkern | Schmelze quillt aus dem Boden, außen erstarrt sie zu Basaltsäulen | Schlacke zu Basaltsäulen geschärft; eine Seite kalt, eine flüssig |
| B2 | Reifgestalt | Raureif schießt in Nadeln gegen den Wind über den Körper | Eisnadeln wachsen alle in eine Richtung und haben damit einen Grund |
| B3 | Blitzläufer | Entladung: Der Körper zerreißt in Bögen und schließt sich am nächsten Leiter | besteht zwangsläufig aus Lichtlinien, darum Nein bei Frage 6 |
| B4 | Scholle | Der Boden wölbt sich, reißt ab und steht mitsamt der Wiese auf | Apfelbaum und Erdschichten statt bloßer Brocken, um Abstand zu E1 und B1 zu gewinnen |
| B8 | Prisma | Brechung: Das Bild der Person zerfällt in sieben Farben, jede wird eine Scheibe | als Mensch zu steif zum Laufen, Vorschlag: Skelett G statt M |
| C1 | Vorsprung | Vorlauf: Das Nachbild erscheint vor der Person, sie holt es ein | ganz normale Sportkleidung bleibt Absicht, darum Nein bei Material |
| C3 | Ruhige Hand | nimmt Platz: Sie setzt sich in die Luft, ringsum hebt sich alles Lose | das Hinsetzen zählt als eigener Vorgang |
| C4 | Nachhall | Einschwingen: Die Membranen der Jacke zittern, bis der ganze Körper im Takt ist | Überblendung durch Einschwingen ersetzt |
| C5 | Niemand | Das Gesicht wird abgenommen, die glatte Masse nimmt eine fremde Form an | eigener Gang fehlt absichtlich, darum Nein bei Frage 2 |
| C6 | Randnotiz | Radieren: Die Person wird ausradiert und mit Bleistift neu gezeichnet | Überblendung durch Radieren und Zeichnen ersetzt |
| C7 | Tagstern | Sonnenaufgang: Das Licht steigt vom Boden an ihr hoch und wird zum Kleid | steht der heutigen Ascended-Form am nächsten; Strahlen mit Grund, aber Frage 6 bleibt Nein |
| D1 | Straßenchirurg | Vier Arme klappen aus dem Koffer und greifen zuerst nach dem Kittel | Arme wie ein alter Zahnarztbohrer mit Schnüren und Rollen statt glatter Roboterarme |
| D2 | Mannequin | Porzellanschalen klicken um die Gelenke, die Jacke wird mit Nadeln gesteckt | Schneiderpuppe statt Androidin; bleibt nahe an G2 und G3 |
| D4 | Rauschen | Störung: Bildzeilen verrutschen, dazwischen steht jemand anderes | Gang bewusst unauffällig, darum Nein bei Frage 2 |
| D5 | Drohnenhirtin | keine Verwandlung: Sie pfeift, und die Herde kommt | die sechs Drohnen tragen Wolle und benehmen sich wie Schafe |
| D7 | Achtbein | Eine Kiste klappt auf und sucht sich acht Beine aus dem Sperrmüll | Beine von Stativen, Stühlen und Schirmen statt Roboterbeinen |
| E2 | Unzustellbar | Briefe fliegen aus allen Kästen und legen sich wie Schuppen übereinander | Vorgang ist Sammeln statt Falten, damit G1 allein faltet |
| E3 | Wurzelkind | Ein Samen keimt im Zeitraffer | Tontopfscherbe als Hut und Schild |
| E4 | Jungdrache | schlüpft: Die Schale springt, zuerst kommt eine zu große Pfote | noch keine Flügel, nur zwei Knospen |
| E5 | Zinseintreiber | Unterschrift: Mit dem letzten Buchstaben wächst der Anzug samt Träger in die Länge | Maskierung durch Unterschrift ersetzt |
| E6 | Sternkarte | Der Umriss wird aus der Welt geschnitten, dahinter ist Nacht | Linien sind die einer alten Karte, trotzdem Nein bei Frage 6 |
| E9 | Fingerhut | Einfädeln: Die Welt wird groß, der Faden zieht sie durch ein Nadelöhr | Überblendung durch Einfädeln ersetzt; steht im Bild auf der grauen Vergleichsperson |
| F1 | Grenzschützer | keine Verwandlung: Die Faltwand wird aufgestellt | Faltwand als Kennzeichen ergänzt; kein echtes Land, keine echte Truppe. Vorschlag: Nebenfigur statt spielbarer Form |
| F2 | Seilschaft | keine Verwandlung: Sie seilt sich an | ältere Bergsteigerin mit Stahlhaken statt der linken Hand |
| F3 | Kautionsjäger | keine Verwandlung: Das Netz wird ausgelegt | früherer Fischer in Ölzeug statt Mantelträger, um Abstand zu D4 und E5 zu gewinnen |
| F4 | Strandgut | Zudecken: Das Netz fällt, der Atem wird langsam, sie ist Strand | Vorgang von Umriss auf Zudecken geändert |
| F5 | Ersthelfer | keine Verwandlung: Das Blaulicht im Kopf geht an | kein geschütztes Zeichen. Vorschlag: Gruppenrolle statt eigener Form |
| F6 | Schrauberin | keine Verwandlung: Der Schrott um sie herum verwandelt sich | Geschütz aus Rohren, Nähmaschine und halbem Fahrrad |
| G1 | Papierfalter | Die Person wird flach, das Blatt faltet sich neu auf | das Blatt ist ein bedruckter Stadtplan, innen rot |
| G2 | Spieluhr | Aufziehen: Der Deckel springt auf, die Feder hebt sie heraus | Blechspielzeug mit Lack und Messing, um Abstand zu D2 zu gewinnen |
| G5 | Teppichreiter | keine Verwandlung: Der Teppich rollt sich aus | das Ausrollen zählt als eigener Vorgang |
| G6 | Tonband | Abspielen: Loses Band wickelt sich zu einer zweiten Person | Überblendung durch Abspielen ersetzt |
| G7 | Kostümkiste | Umziehen: Vorhang vor, Gepolter, Vorhang weg | Rüstung aus Pappe, absichtlicher Gegensatz zu A1 |
<!-- figuren:ende -->

## Pilotgruppe: zehn Figuren

<!-- figuren:anfang -->
### Neue Empfehlung nach den Bildern: 11 Figuren

Aus der früheren Zehnergruppe stehen **A3 Runenschreiber** und **B1 Glutkern** jetzt auf der Warteliste. A3 teilt sich Rolle und Skelett mit A8, B1 ist als schwerer Steinkörper nahe an E1. Beide bleiben im Katalog, sind im Bild vollständig gezeigt und können jederzeit getauscht werden. Neu in der Gruppe sind **A8**, **B9** und **G4**, weil Licht, Schatten und Schwarm als Vorgänge sonst fehlen würden.

| Nr. | Name | Warum | Bringt für andere |
|---|---|---|---|
| A1 | Eidritterin | Beweist, dass klassische Fantasy ganz ohne Technik trägt. Alles an ihr ist geschmiedet, genäht oder geknotet. | sichtbare Ausrüstung je Platz, Schild als eigener Platz, Umhang |
| E1 | Torwächter | Der größte Gegensatz zu allen heutigen Körpern: breit, langsam, aus einzelnen Steinen und mit einem Durchgang im Bauch. | Skelettfamilie S, Kamera und Wegfindung für große Körper |
| G1 | Papierfalter | Unverwechselbar, passt zum Thema Post und Karten und ist sonst nirgends zu sehen. | Faltkörper, erste Reiseform |
| E7 | Fuchsgeist | Erster Vierbeiner und zugleich die erste Form, die nicht zum Kämpfen da ist. | Skelettfamilie V, danach Reittiere, Jungdrache und alle Tiere |
| B5 | Flutgestalt | Hat keinen festen Körper. Zeigt, dass eine Form auch die Welt anders benutzen kann, nicht nur anders aussieht. | Skelettfamilie G, Flüssigkeit als Oberfläche |
| D6 | Taucherglocke | Technik, die nicht wie HALCYON aussieht: genäht, genietet und mit der Hand zugeschraubt. | Schwimmen und Tauchen, Einsteigen als Vorgang |
| G4 | Schwarm | Eine Figur ohne eigenen Körper: zweihundert Tauben, die sich einig sind. Lebenspunkte sind hier sichtbar. | Schwarmtechnik auch für Laub, Briefe und Insekten |
| B9 | Tintenschatten | Ganz ohne Material: nur Umriss. Macht Licht und Dunkel zur eigentlichen Landkarte. | Lichtkarte des Spiels, Gehen an Wänden |
| A8 | Laternenruferin | Leben und Fähigkeiten hängen sichtbar an einem Stab. Eine ältere, freundliche Hauptfigur mit warmem Licht. | Helfer mit einfachen Befehlen, kleine schwingende Teile |
| C3 | Ruhige Hand | Superkraft ohne Anzug, Muskeln und Flügel. Eine alte Dame, die Tee trinkt, während fünf Dinge schweben. | Gegenstände greifen, halten und werfen |
| F2 | Seilschaft | Ein Mensch ohne Kräfte als Gegenprobe. Zeigt, dass Können, Alter und Ausrüstung reichen. | Klettern für alle, Seile als Spielgegenstand |

Große Bilder, Verwandlung in Stufen, Klang, Rolle und Risiken stehen in der [Übersicht](../figuren/uebersicht.html#piloten). **Die Auswahl triffst du. Es geht nichts in Produktion, bevor du entschieden hast.** Die ursprüngliche Zehnergruppe steht zum Vergleich darunter.
<!-- figuren:ende -->

| Pilot | Warum diese | Neue Technik, die danach allen nützt |
|---|---|---|
| **1. A1 Eidritterin** | beweist klassische Fantasy ohne Technik | sichtbare Ausrüstung je Platz, Stoffumhang, Schild |
| **2. E1 Torwächter** | größter Gegensatz zu allen heutigen Körpern | Skelett S, Kamera für große Körper |
| **3. G1 Papierfalter** | unverwechselbar, passt zum Postthema | Faltkörper, Reiseform |
| 4. E7 Fuchsgeist | erster Vierbeiner | Skelett V, danach Reittiere und Tiere |
| 5. B5 Flutgestalt | kein fester Körper | Flüssigkeit, Skelett G |
| 6. A3 Runenschreiber | klassischer Magier mit eigener Bedienung | Zauber als Zeichenfolge |
| 7. C3 Ruhige Hand | Superkraft ohne Anzug und Flügel, ältere Heldin | Gegenstände greifen und werfen |
| 8. D6 Taucherglocke | Technik, die nicht wie HALCYON aussieht | Schwimmen und Tauchen |
| 9. B1 Glutkern | Element als Materie statt als Farbe | Material mit Temperatur |
| 10. F2 Seilschaft | Mensch ohne Kräfte | Klettern überall |

Alle sieben Richtungen A bis G sind vertreten, ebenso die Skelettfamilien M, S, V, G und X.

### Ablauf je Pilot, mit Halt nach jedem Schritt

1. **Umriss:** drei graue Varianten im Atelier, neben Juno zum Größenvergleich. *Du wählst eine.*
2. **Gang:** graue Figur mit Stehen, Gehen, Laufen und Angriff, als Video. *Du gibst frei oder änderst.*
3. **Modell:** Material, Gesicht, Waffe, Verwandlung. *Du gibst frei.*
4. **Spiel:** Fähigkeiten in einem Prüfkampf, Messwerte, Ausrüstung, beide Sprachen.

Ich empfehle, mit **drei** Piloten anzufangen: Eidritterin, Torwächter, Papierfalter. Sie sind am weitesten voneinander entfernt und decken drei verschiedene Bauweisen auf.

## Ausrüstung und Editor

| Platz | Heute | Ziel |
|---|---|---|
| Haupt- und Nebenwaffe, Nahkampf | vorhanden, 3 + 1 | bleibt, zusätzlich Schild |
| Anzug, Kern, Lack, Shiny, Aura, Spur, Einschlag, Begleiter | vorhanden | bleibt als Profil „Anzug“ |
| Kopf, Oberkörper, Schultern, Arme, Handschuhe, Beine, Schuhe, Gürtel, Rücken | nicht vorhanden | neu, sichtbar, zuerst für Skelett M |
| Schmuck, Accessoires | nicht vorhanden | neu, klein sichtbar |

Der Editor hat vier Grundkörper mit Gesicht, Frisur und Kleidung. Er wird um Körperformen und Alter erweitert und bekommt eine Vorschau mit Gang und Waffe. Einzelheiten zur Technik stehen in [ASSET_PRODUCTION_PIPELINE.md](../ASSET_PRODUCTION_PIPELINE.md).
