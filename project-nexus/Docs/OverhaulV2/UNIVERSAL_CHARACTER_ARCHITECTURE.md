# Eine Architektur für alle Wesen

Stand: 24.12.2026. **Der Regelkern und die Piloten laufen, das eigentliche Spiel benutzt sie noch nicht.** Namen der neuen Wesen sind Arbeitstitel.
Fähigkeiten: [UNIVERSAL_ABILITY_SYSTEM.md](UNIVERSAL_ABILITY_SYSTEM.md). Verwandlungen: [TRANSFORMATION_ARCHITECTURE.md](TRANSFORMATION_ARCHITECTURE.md). Messungen: [Pilot A](daten/pilot_A.md), [B](daten/pilot_B.md), [F](daten/pilot_F.md), [G](daten/pilot_G.md).

## Die eine Regel

Kein Code fragt mehr „Ist das ein Mensch?“ oder „Trägt er einen Anzug?“. Er fragt eine von drei Sachen:

1. **einen Platz** am Körper (`Sockets.For(body, SocketFor.Wield)`),
2. **ein Können** (`Can.Fly`, `Can.Squeeze`, …),
3. **ein Maß** (Höhe, Radius, Masse, `Sizes.*`).

Fehlt etwas, gibt es immer einen Ersatz. Kein Kopf: Die Kamera nimmt die Mitte. Keine Hand: Die Waffe schwebt, erscheint oder geht in den Körper ein.

## Woraus ein Wesen besteht

Zwölf Dinge nach Abschnitt 6 des Auftrags, jedes für sich änderbar:

| Teil | Wo im Code | Stand |
|---|---|---|
| Grundcharakter | `Being` (`Core/Beings/Being.cs`) | läuft im Pilot |
| Herkunft | `Being.Origin`, nur eine Kennung | Feld da, noch ohne Wirkung |
| Existenzform | `BeingKind`: Stoff, Trefferverhalten, Können, angeborene Fähigkeiten, Schwachpunkt | 9 Arten |
| Körperform | `BodyPlan` (vorhanden) plus `Sockets` | 7 neue Körper |
| Klasse, Spezialisierung | `Being.Path` | Feld da, Inhalt offen |
| Ausrüstung | `GearSort`, `GearDef`, `Worn`, entschieden durch `Fitting` | 36 Arten |
| Fähigkeiten | `Being.Abilities`, Kennungen aus `Abilities` | 25 Einträge |
| Verwandlungen | `Forms`, `Shift`, `Changer` (vorhanden) | unverändert benutzt |
| Bewegungsarten | `Can` aus Art und Form | vorhanden, erweitert benutzt |
| Ressourcen | `Being.Pools` | Energie, weitere nach Kennung |
| Aussehen | `Being.Looks` | Feld da |
| Fortschritt | bleibt in `Profile` | unverändert |

**Größe:** `Sizes` hält die Gesetze an einer Stelle: Tempo und Dauer folgen der Wurzel (große Körper wirken langsam), Reichweite und Breite wachsen schwächer als der Körper, Stärke wächst **nie** mit der Größe. Zwei Körper sind füreinander *Gleiche* (unter 2,6-fach), *Rempler* (unter 7-fach) oder *Gelände* (darüber): Ein Riese ist für ein kleines Wesen Boden und Wetter.

**Stoff statt Panzerung:** Acht Stoffe (Fleisch, Metall, Stein, Kristall, Flüssigkeit, Schwarm, Energie, Pflanze) mal neun Schadensarten in einer Tabelle (`Toughness`). Jeder Stoff hat genau eine klare Stärke und eine klare Schwäche.

## Ausrüstung: Es passt immer, mit Begründung

Plätze sind benannte Stellen am Körper mit einem Zweck: `Wield, Store, Crown, Trunk, Arm, Leg, Drape, Core, Emit`. Fünf Arten, etwas zu tragen:

| `Carry` | Bedeutung | Beispiel |
|---|---|---|
| `Hand` | umgriffen | Mensch, Sedge, Rill (Arm aus Wasser) |
| `Mount` | an der Oberfläche fest | Rucksack, Schienen von Gimbal |
| `Orbit` | schwebt daneben | Tessel, Murmur |
| `Manifest` | nur beim Benutzen da, in passender Größe | beschworene Waffen, jede Waffe bei Thimble und Tor |
| `Absorb` | geht in den Körper ein | Kerne, Helm bei Rill |

`Fitting.Try(wesen, ding)` antwortet in dieser Reihenfolge: **wie gemacht → in der Größe geändert** (Faktor 0,4 bis 2,5) **→ anders getragen → aufgenommen**. Ein klares Nein gibt es nur, wenn etwas an ein anderes Wesen gebunden ist. Was ein Körper an einem passenden Platz von Natur aus tut, geht dabei vor: Ein Gesicht aus Wasser nimmt den Helm in sich auf, statt eine Kopie davon zu tragen. Jede Antwort trägt einen Grund, den das Menü anzeigen kann.

**Die Trageart ändert Bild und Handhabung, nie die Werte.** Sonst gäbe es richtige und falsche Körper.

| Gruppe | Arten (Abschnitt 7) | bevorzugter Platz | Ersatz |
|---|---|---|---|
| Kopf | Helm, Kopfbedeckung | `Crown` | schwebt, sonst Kern |
| Rumpf | Brustpanzer, Kleidung, Exosuit, organische Ausrüstung | `Trunk` | schwebt, erscheint, Kern |
| Glieder | Schultern, Handschuhe, Armschienen, Beinschienen, Schuhe | `Arm`, `Leg` | Kern |
| Lose Dinge | Gürtel, Umhang, Schmuck | `Store`, `Drape`, `Crown` | Kern |
| Inneres | Artefakt, magisches Objekt, technische Erweiterung, Körpermodifikation, kosmische Ausrüstung | `Core` | keiner nötig, jeder hat einen Kern |
| Waffen mit Griff | Schwert, Axt, Hammer, Speer, Bogen, Armbrust, Stab, Schild, Schusswaffe, Energiewaffe, mechanisch, organisch | `Wield` | schwebt, erscheint, Kern |
| Waffen ohne Griff | beschworen, schwebend, dimensional, integriert, neuartig | wie die Art es sagt | Kern |

Qualität, Material, Seltenheit, Sets, Varianten, Verzauberungen und Aufwertungen bleiben im vorhandenen `Catalog` und kommen dort als Daten dazu. Sie sind **nicht** Teil dieser Arbeit und hier nur als Ort festgelegt.

## Audit: Wo der heutige Code einen Menschen voraussetzt

Stand 62c6480. Aufwand: **k** = eine Stelle, **m** = eine Datei samt Prüfung, **g** = mehrere Dateien. Wege: *behalten, erweitern, verallgemeinern, ersetzen*. „Ordnung“ ist die Stufe im Umbauplan weiter unten.

| Bereich | Stelle | Annahme | Was bricht, für wen | Aufwand | Weg | Ordnung |
|---|---|---|---|---|---|---|
| Körper | `Hero.cs:11-19` | immer Anzug, Rig, Arsenal, Klinge; Kapsel 1,8 m × 0,34 m, Mitte 1,05 m | jeder andere Körper steckt im Boden oder schwebt | g | verallgemeinern: Maße aus `BodyPlan` | 2 |
| Zustand | `Hero.cs:31-45` | Leben nur aus Rüstung, `Form` mit vier Werten | Wesen ohne Rüstung haben keinen eigenen Wert | m | ersetzen durch `Forms` und `Being` | 1 |
| Klang, Haltung | `Hero.cs:51-71, 84, 103` | Schritte aus zwei Füßen, Sitzhaltung, Todesclip | ohne Füße kein Klang, große Fahrer im Dach | m | erweitern: `BodyPlan.Steps`, Platz fragen | 4 |
| Bewegung | `HeroMotor.cs:31-75` | Bodenfühler 0,28 m, Schwerkraft 24, Kantengriff bis 2,5 m, Tempo nach `Armored` | 0,3 m: findet nie Boden richtig; 20 m: jede Kante ist zu klein | m | verallgemeinern mit `MoveDef` und `Sizes` (Helfer `control` hat begonnen) | 2 |
| Flug, Rammen | `HeroMotor.cs:80-101` | nur im Anzug | Schwarm und Energie fliegen nie | k | `Can.Fly` fragen | 2 |
| Seil | `HeroMoves.cs:199-361` | Reichweite 34 m, Beginn an der linken Hand, Gewicht bis 2,2 | ohne Hand beginnt die Leine im Nichts | k | Platz `Emit` | 3 |
| Kamera | `Cam.cs` | feste Höhen 1,0 bis 1,52 m, Abstand 3,1 bis 4,3 m, Nahebene 0,12 m | 0,3 m: Figur zu klein und Boden abgeschnitten; 20 m: Kamera im Rücken | m | verallgemeinern: `CameraDef.Sized` (Helfer `control`) | 2 |
| Waffen | `Arsenal.cs:11-76`, `Blade.cs` | drei Gewehre, Griff an `HandR` | ohne Hand hängt die Waffe am Beckenersatz | g | `Fitting` und Trageart | 3 |
| Anzug | `Suit.cs:22-68` | immer Junos Skelett, Teile nach Menschennamen | anderes Skelett: Teile bleiben liegen | behalten | als Ausrüstung mit `Frame` | – |
| Skelett | `Kit/Rig.cs` | 28 Namen; fehlende Gelenke werden **still** am Becken ergänzt | Fehler fällt nicht auf, Figur steht falsch | k | behalten für Menschen, andere bekommen eine eigene `Figure` | 4 |
| Fähigkeiten | `Powers.cs`, `Skills.cs:92-104` | Schalter über 15 Kennungen, an Held, Hand und `Suit` gebunden | kein Gegner, kein Mitspieler kann sie wirken | g | ersetzen, eine nach der anderen | 3 |
| Treffer | `Combat.cs`, `Bolt.cs` | `FromHero`, Ziel ist **eine** Kugel | Riese: Treffer am Fuß geht ins Leere | m | erweitern: Absender als `IActor`, Ziel als Kapsel | 3 |
| Zonen | `Zones.cs` | Kopf über 86 %, Beine unter 42 % der Höhe, nur `Humanoid` | ohne Kopf keine Schwachstelle | k | `BeingKind.Weak` | 3 |
| Gegner | `Foe.cs:11-73`, `Troops.cs`, `Postmaster*.cs` | Ziel ist immer `Game.Hero`, Schlag trifft nur den Helden | Wesen kämpfen nicht untereinander | g | Ziel als Feld, Rest behalten | 4 |
| Boss | `Mawgrid.cs` | eigenes Ziel außerhalb von `Foe` | keine Zustände, keine gemeinsamen Fähigkeiten | behalten | später als `Being` | 5 |
| Fahrzeuge | `Vehicle.cs:10-16` | ein Sitz, keine Größenprüfung | 3-m-Wesen ragt heraus | k | Höhe fragen, sonst „steht darauf“ | 5 |
| Oberfläche | `Hud.cs`, `Screens*.cs` | Name „Juno Varr“, vier Fertigkeiten nur `Armored`, Munition immer sichtbar | andere Wesen sehen fremde Anzeigen | m | vom Wesen fragen, was es hat | 3 |
| Geschichte | `Conversation.cs:111-287`, `Director.cs:513` | Kopfgelenk des Helden, Name Juno, `Form` als Parameter | Kamera zielt auf leeren Punkt | m | Platz `Crown` mit Ersatz; Texte bleiben für Juno | 5 |
| Netz: Bewegung | `Net/Mover.cs:80-224` | Radius 0,42 m, Höhe 1,8 m, höchstens 0,9 m Radius | Riesen laufen durch Wände | m | Maße aus `BodyPlan` | 2 |
| Netz: Nachricht | `Net/Snap.cs`, `Cmd` | kein Körper, keine Form, keine Größe, keine Fähigkeit; Ort nur ±256 m | andere sehen immer einen Menschen | g | neue Felder, siehe unten | 2 |
| Netz: Wege | `Nav.cs`, `Brain.cs` | ein Wegenetz für ein Maß | Große verkeilen sich | m | drei Netze: klein, Mensch, groß | 5 |
| Netz: Bild | `NetBody.cs` | Juno-Modell, drei Tiere, Beine nach Namen | alles andere wird Juno | m | `Figure` nach Körper | 4 |
| Speicherstand | `Profile.cs` | ein Rüstungsplatz, kein Wesen | nichts bricht, es fehlt nur | k | **ein** neues Feld, siehe unten | 1 |

### Dieselben Stellen, einmal durchgespielt

| Schritt | ohne Hände (Murmur) | ohne Kopf (Rill) | 0,3 m (Thimble) | 20 bis 30 m (Tor) |
|---|---|---|---|---|
| Bewegung | bleibt an Kanten, Griff braucht Hände | geht | Bodenfühler länger als der Körper | Stufen von 0,42 m sind für ihn Kiesel, Kanten nie greifbar |
| Kamera | geht | sieht auf leere Stelle | Boden abgeschnitten | steht im Körper |
| Waffe | liegt am Becken | liegt am Becken | dreimal so lang wie er | unsichtbar klein |
| Treffer | eine Kugel für 420 Teile | keine Schwachstelle | Kopfzone fast so groß wie die Streuung | Kugel deckt nur den Rumpf |
| Gegner | funktioniert, zielt auf Mitte | funktioniert | Schlag geht darüber hinweg | Schlag trifft nichts |
| Oberfläche | zeigt Munition | zeigt Munition | gleich | gleich |
| Speichern | geht, wird aber Juno | wird Juno | wird Juno | wird Juno |
| Netz | andere sehen Juno | Juno | Kapsel 1,8 m | Radius 0,9 m |

## Umbau des Spiels in Stufen

Jede Stufe lässt das Spiel laufen und ist einzeln zurücknehmbar.

1. **Speicherstand und Kennung.** Ein Textfeld `being` im Speicherstand. Fehlt es, gilt `Being.From(profile)`: genau die heutige Figur. Alte Stände bleiben lesbar, nichts wird umgeschrieben. Abzustimmen mit der laufenden Arbeit an `Core/Profile.cs`.
2. **Maße.** Held, Kamera, Netz-Bewegung nehmen Höhe, Radius und Tempo aus `BodyPlan`. Für Juno kommen dieselben Zahlen heraus, das prüft ein Test. Netznachricht bekommt Körper, Form und Größe.
3. **Fähigkeiten und Waffen.** Eine Fähigkeit nach der anderen von `Powers.cs` in den Zauberer (`Caster`), mit Vergleich der Zahlen. Danach fällt `PowerDef.Suit` weg.
4. **Bild.** `Figure` wird die gemeinsame Oberfläche, `Rig` ist ihre Fassung für Menschen. Gegner wählen ihr Ziel frei.
5. **Umgebung.** Wege, Fahrzeuge, Gespräche, Boss.

**Nicht vorziehen:** neue spielbare Körper vor Stufe 3. Sie würden sonst an jeder Stelle der Tabelle einzeln repariert.

## Was die Prüfungen festhalten

<!-- unit:anfang -->
Lauf in Unity am 24.12.2026: 146 von 146 Prüfungen bestanden, davon 33 neu für Wesen (16) und Fähigkeiten (17).

| Geprüft | Ergebnis |
|---|---|
| 36 Arten Ausrüstung auf 10 Körpern | 360 Antworten, keine Ablehnung: 209 wie gemacht, 11 in der Größe geändert, 132 anders getragen, 8 aufgenommen |
| anderer Körper und zurück | kein Stück geht verloren, jedes hat auf jedem Körper einen Platz |
| alter Speicherstand ohne Wesen | ergibt die heutige Figur |
| beschädigter oder unbekannter Text im Speicherstand | kein Absturz, unbekannte Zeilen bleiben erhalten |
| Netznachricht mit Körper, Form und drei Ausrüstungen | 118 Bit |
| jeder Körper mit jeder der 10 neuen Fähigkeiten | wirkt, auch ohne Hände, ohne Kopf und mit 30 m Höhe |
| Spieler, Gegner, Netzkörper | dieselbe Fähigkeit, dieselben Zahlen |
| Bildrate 20, 60, 144 | derselbe Ablauf und derselbe Schaden |

Beim ersten Lauf in Unity fielen sechs Prüfungen durch. Eine davon war falsch gestellt, fünf zeigten echte Fehler in den Regeln (Reichweite aus der Körpermitte statt von der Haut, Wellen eines Riesen liefen in den Boden, unpassende Plätze gewannen gegen passende, Hände trugen keinen schweren Hammer), sie sind behoben.
<!-- unit:ende -->

## Grenzen dieser Arbeit

- `Herkunft`, `Pfad` und `Aussehen` sind Felder ohne Inhalt. Welche Herkünfte es gibt, entscheidet der Eigentümer.
- Die Netznachricht eines Wesens ist geschrieben und geprüft, wird aber noch nicht verschickt.
- Kein neues Wesen ist im normalen Spiel spielbar.
