# Verwandlungen

Stand: 24.12.2026. Grundlage: das Kapitel „Verwandlungssystem“ aus dem Figurenkatalog, hier übernommen und auf Wesen ohne menschlichen Körper erweitert. Der Code dazu ist `Core/Forms` (`FormDef`, `Shifts`, `Changer`) und **läuft im Spiel** mit vier Formen (Zivil, Anzug, Overdrive, Ascended). Was darüber hinausgeht, ist mit **neu** gekennzeichnet und noch nicht gebaut.

Verwandt: [Wesen](UNIVERSAL_CHARACTER_ARCHITECTURE.md) (Körper, Plätze), [Fähigkeiten](UNIVERSAL_ABILITY_SYSTEM.md).

## Ebenen

| Ebene | Was sie ist | Ändert Werte? |
|---|---|---|
| Grundfigur | Körper, Art, Herkunft (`Being`) | nein |
| Klasse | Rolle im Kampf (`Being.Path`) | ja |
| Ausrüstung | sichtbare Teile je Platz | ja |
| Lack, Muster, Aura | nur Aussehen | **nein** |
| **Form** | vollständige Verwandlung mit eigenem Körper und eigenen Fähigkeiten | ja, gegen Preis |
| Kraftschub | kurze Steigerung einer Form | ja, Sekunden |
| Ultimative Form | seltene Steigerung **einer** Form | ja, einmal je Kampf |
| Reiseform | nur Fortbewegung | nur außerhalb des Kampfes |

**Gegen „eine Figur kann alles“:** eine aktive und eine vorbereitete Form. Jeder Form fehlt mindestens eine Bewegungsart.
**Fortschritt:** Siegel durch eine Geschichte, dann drei Stufen durch Benutzen: *vertraut*, *vereint*, *vollendet*. Keine Zufallsziehung.

## Arten von Formen (`FormKind`)

| Art | Dauer | endet in | Ausrüstung | Besonderheit |
|---|---|---|---|---|
| `Self` | immer | – | voll | Ausgangspunkt |
| `Armour` | bis man sie ablegt | Person | voll | Körper bleibt |
| `Element` | bis man sie ablegt | Person | verborgen | Körper wird ein Stoff (`Stuff` wechselt mit) |
| `Creature` | bis man sie ablegt | Person | angepasst | eigener `BodyPlan` |
| `Union` | bis die Helfer fehlen | Person | voll oder verborgen | Leben hängt an den Helfern |
| `Frame` | bis zum Aussteigen | Person | verborgen | man steigt ein |
| `Surge` | Sekunden | `Base` | wie Grundform | nur aus der passenden Form |
| `Ultimate` | Sekunden, einmal je Kampf | `Base` | wie Grundform | |
| `Travel` | bis ein Kampf beginnt | Person | angepasst | |

Fehlende Felder in `FormDef`, **neu**: `Sign` (sichtbares Zeichen bei verborgener Ausrüstung), `Origin` (Platz, an dem der Vorgang beginnt: jetzt ein `SocketFor`, kein Körperteilname), `Edge` (Breite der Übergangskante in Metern), `Matter` (Stoff an der Kante).

## Ablauf

| Phase | Was geschieht | Steuerung | Treffer |
|---|---|---|---|
| 1. Anfrage | Energie, Platz, Boden, Abklingzeit (`Check`) | frei | normal |
| 2. Ansatz | erstes Geräusch, alter Körper bleibt | eingeschränkt | schwerer Treffer wirft zurück, danach 35 % der Abklingzeit |
| 3. Übergang | bei `Switch` wechseln Körper, Trefferzone, Kamera, Plätze und Können **im selben Takt** | eingeschränkt oder fest | verringert, kein Abbruch |
| 4. Abschluss | neuer Körper steht | frei | normal |
| 5. Getragen | eigener Gang, eigene Fähigkeiten | frei | nach `Suffers` |
| 6. Rückweg | kürzer, jederzeit | frei | nie schlechter als normal |

**Zeit:** im Kampf höchstens 1,2 s. Sieben der zehn vorhandenen Vorgänge sind länger (`enter` 2,6 s, `shell` 2,5 s, `plates` 2,45 s, `ascend` 2,1 s, `swarm` 1,6 s, `fold` 1,4 s, `pour` 1,3 s). **Neu:** `Haste = min(1, 1,2 / InLength)`, einmal beim Beginn festgelegt, kürzt Stufen und Marken gleichmäßig. Ob auch HALCYON im Kampf schneller wird, entscheidet der Eigentümer.
**Eingaben** in Phase 2 bis 4 werden gemerkt und danach einmal ausgeführt (**neu**, höchstens 0,3 s alt).

## Vorgänge

| Vorgang | `Way` / `Reveal` | So entsteht das Bild | Klang |
|---|---|---|---|
| Zusammenbau | `plates` / `Plates` | Teile fliegen auf Bahnen und rasten ein | Metall, Servos |
| Eid | **neu** `oath` / `Plates` | Teile entstehen am Körper, je Wort eine Gruppe | Glocke, Leder |
| Entzünden | **neu** `kindle` / `Glow` | Laternen gehen an, Licht legt den Körper frei | leises Zünden |
| Schichtung | `shell` / `Grow` | Steingruppen steigen von unten in ihre Endlage | Mahlen |
| Auflösung | `pour` / `Melt` | alter Umriss sinkt zusammen, neue Oberfläche steigt auf | Wasser, Stille |
| Umriss | `shadow` / `Melt` | flacher Schatten richtet sich auf | tiefes Summen |
| Faltung | `fold` / `Fold` | Flächen drehen sich um feste Kanten | Papier |
| Maskierung | `leap` / `Stretch` | Rauch verdeckt den Wechsel, der Sprung landet anders | Stoff, Holz |
| Schwarm | `swarm` / `Swarm` | Teile verlassen den alten Körper und bilden den neuen | viele kleine Töne |
| Einstieg | `enter` / `Enter` | man steigt wirklich ein | Druckluft |
| Platz nehmen | **neu** `sit` / `None` | nur Haltung, lose Dinge heben sich | Atem |

**Marken** sind Name und Zeitpunkt in einer Stufe. Animation, Klang, Effekt und Kamera hören auf dieselbe Marke:

| Marke | Klang | Effekt | Kamera |
|---|---|---|---|
| `call`, `breath`, `crease`, `touch` | erster leiser Ton des Stoffs | kleiner Ursprung bei `Origin` | rückt 10 % heran |
| `lock`, `crack`, `drop`, `hatch` | je Marke ein Schlag, Tonhöhe steigt | Staub, Tropfen, Funken des eigenen Stoffs | nichts |
| `switch` | etwa 80 ms Pause | dichteste Stelle | gleitet in 0,35 s auf den neuen Körper |
| `stamp`, `burst`, `snap`, `trade` | lautester Punkt | ein großer Akzent | kurzer Stoß, abschaltbar |
| `done` | Raumklang der Form | klingt in 0,5 s aus | frei |
| `broken` | abgerissener Ton | Stoff fällt zu Boden | nichts |

## Zwischen Körpern, die nichts gemeinsam haben (neu)

Die bisherigen Formen setzen voraus, dass davor und danach ein Mensch steht. Für das Multiversum gelten zusätzlich:

1. **Der gemeinsame Punkt ist der Kern.** Jeder Körper hat den Platz `core`. Er ist beim Wechsel an derselben Stelle der Welt, Füße und Höhe folgen in 0,35 s.
2. **Ausrüstung wird neu gefragt, nicht umgehängt.** Bei `Switch` läuft `Fitting.Try` für den neuen Körper. Die Antwort kann „aufgenommen“ sein. Die Werte bleiben. Das ersetzt eine von Hand gepflegte Liste je Form und Platz; `GearMode` bleibt als Vorgabe der Form (voll, angepasst, verborgen).
3. **Eine laufende Fähigkeit endet** (`Caster.Drop`), Felder in der Welt laufen weiter. Fähigkeiten, deren Platz dem neuen Körper fehlt, sind grau, mit Grund.
4. **Leben als Anteil**, nie als Zahl. Wer mit 40 % groß wird, hat danach 40 %.
5. **Größe braucht Platz.** Vor dem Beginn und noch einmal bei `Switch` wird geprüft, ob die neue Kapsel passt. Wenn nicht: `broken`. Rückweg in der Enge: nächster freier Punkt bis 2 m, sonst bleibt die Form bestehen. Wer auf einem Riesen steht, der klein wird, fällt langsam (Schwerkraft 0,3 für 1 s).
6. **Jeder Körper hat eigene Vorgänge als Ausgangspunkt:** Ein Wesen ohne Gelenke kann `plates` nicht. Ersatz ist immer `flare` (Licht verdeckt den Wechsel).

Diese sechs Punkte sind Entwurf. Was die Piloten davon stützen: Kern, Plätze, Größenprüfung und das Bauen verschiedener Körper auf derselben Grundlage sind gelaufen. **Ein Wechsel zwischen zwei solchen Körpern ist nicht gebaut.**

## Ausrüstung je Platz

| Platz | voll | angepasst | verborgen |
|---|---|---|---|
| Kopf, Rumpf, Schultern, Arme, Beine | sichtbar | gehört zur Form | unsichtbar |
| Umhang, Gürtel, Schmuck | sichtbar | an Plätzen der Form | nur das Zeichen |
| Waffe | in der Hand | wie `Fitting` sagt, wenn `Weapons` | weg, die Form kämpft selbst |
| **Werte** | **zählen** | **zählen** | **zählen** |

## Mehrspieler

Der Server rechnet mit derselben Klasse `Changer`. Verschickt wird der Zustand, nie eine Marke.

| Feld | Bits | wer |
|---|---|---|
| Form | 8 | alle |
| Vorgang läuft | 1 | alle |
| Zielform, Rückweg, Stufe, Zeit, `Haste` | 19 | alle, nur während eines Vorgangs |
| vorbereitete Form, Rest, benutzt | 15 | nur der eigene Spieler |

9 Bit in Ruhe, 28 während eines Vorgangs (**gerechnet, nicht gemessen**). Die Trefferzone wechselt auf dem Server bei `Switch`. Das eigene Gerät zeigt den Ansatz sofort und wartet mit dem Körper auf die Bestätigung.

## Grenzen und Prüfungen

- Nie zwei Vorgänge gleichzeitig. Tod, Zwischenszene und Laden setzen sofort um (`Set`).
- Höchstens drei helle Blitze je Sekunde, Stöße und Blitze abschaltbar, jede Marke auch ohne Ton erkennbar.
- Höchstens zwei Vorgänge in voller Qualität im Bild, weitere als kurze Überblendung.

Prüfungen: (1) jede fertige Form hat Körper, Vorgang und eine fehlende Bewegungsart; (2) jeder Hin- und Rückweg hat genau ein `Switch` und endet mit `done`; (3) im Kampf höchstens 1,2 s; (4) jede Marke genau einmal, auch bei langen Bildern; (5) Server und Gerät kommen zum gleichen Zustand; (6) danach stimmen Werte, Leben und Energie, abzüglich des Preises. 2 und 4 prüft `FormTests` heute schon, 1 und 5 teilweise (die fehlende Bewegungsart nicht), 3 und 6 fehlen.
