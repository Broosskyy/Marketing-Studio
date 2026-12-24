# Bestandsaufnahme

Stand 23. Dezember 2026, Zweig `claude/inspiring-keller-zn33v5`. Geprüft wurden der Quelltext, der echte Windows-Build, 2.659 Filmbilder, Nahaufnahmen aller Waffen und Lichtbilder von 29 Orten zu fünf Tageszeiten.

## Gesichert

| Was | Wo |
|---|---|
| Version 0.2.3 als Quelltext | Commit `023d186` |
| Version 0.2.3 als Spiel, 167 Dateien mit Prüfsummen | `Unity/Builds/Archiv-0.2.3/` und `Windows-0.2.3.sha256`, nur lokal |
| Bisheriges Tester-ZIP | `Unity/Builds/NexusAscension-Test-0.2.zip`, unverändert |
| Altes Inventarbild | [items_bis_0.2.3.png](../v1/ui/items_bis_0.2.3.png) |
| Messwerte vor allen Änderungen | [daten/](daten/) |

## Deine Beobachtungen, nachgeprüft

| Deine Beobachtung | Ergebnis | Beleg |
|---|---|---|
| Teilweise viel zu dunkel | **bestätigt.** 49 von 145 Ansichten haben eine mittlere Helligkeit unter 40 von 255 | [Licht](LIGHTING_AND_GRAPHICS_OVERHAUL.md) |
| Spielbeginn überladen | **bestätigt.** 217 neue Wörter in der ersten Minute, zehn Schritte in rund zwei Minuten | [Einstieg](NEW_PLAYER_EXPERIENCE.md) |
| Zu viele Mechaniken zu schnell | **bestätigt.** Eine Hinweiszeile erklärt fünf Bedienungen gleichzeitig | [Einstieg](NEW_PLAYER_EXPERIENCE.md) |
| Bewegungen seltsam | **bestätigt.** Seitwärts rutschen die Füße mit 116 % des Tempos | [Bewegung](MOVEMENT_AND_ANIMATION_OVERHAUL.md) |
| Sitzen alle Waffen richtig? | **nein.** 40 bis 64° schräg in der Hand, linke Hand bei vier Waffen daneben | [Waffen](WEAPON_GRIP_AUDIT.md) |
| Verwandlungen zu ähnlich | **bestätigt.** Ein Skelett, eine Bewegungssammlung, ein Ablauf | [Figuren](CHARACTER_DIVERSITY_CATALOG.md) |
| Keine wirklich verschiedenen Figuren | **bestätigt.** Der schwere Anzug läuft messbar wie der leichte | [Bewegung](MOVEMENT_AND_ANIMATION_OVERHAUL.md) |
| Zu sehr Technik und Superhelden | **bestätigt.** Klassische Fantasy fehlt fast ganz | [Vision](NEXUS_MULTIVERSE_VISION.md) |

## Zusätzlich gefunden

| Fund | Folge | Stand |
|---|---|---|
| Hallen unter der Stadt wurden nachts mit dem Himmel dunkel | Kapitel 4 je nach Uhrzeit kaum spielbar | **behoben (K1)** |
| Keine Einstellung für Helligkeit | kein Ausgleich am Bildschirm | **behoben (K2)** |
| Tastennamen in der Sprache von Windows statt des Spiels | „Leer“ im englischen Spiel | **behoben (K3)** |
| Boss-Anweisungen und Materialnamen im deutschen Spiel englisch | gemischte Sprache | **behoben (K4)** |
| Hinweise mit festen Tastennamen in Fahrzeug, Parkour, Terrassen | falsch nach Umbelegen und am Controller | offen, U2 |
| Zwei Profil-Einstellungen ohne Wirkung (`Lamps`, `LampShadows`) | Regler täuscht | offen, L3 |
| Zwei getrennte Bewegungsprogramme | doppelte Arbeit | Kern liegt bereit, Online noch nicht umgestellt, M1 |
| Alle Inhalte liegen in `Resources` | jeder Build enthält alles | offen, Phase 4 |
| Rund 200 Sätze ohne deutsche Fassung (Gegenstände, Atelier, Einstellungen) | gemischte Sprache | behoben, N10 |
| Wählt man in „Tasten“ zwei Zeilen nacheinander, bleibt die erste auf „Press a key“ stehen | verwirrt | **behoben**, Prüfteil `controls` |
| Kompass zeigt im Deutschen „E“ | gemischte Sprache | offen, U2 |

## Korrekturpaket 0.2.4

| Nr. | Änderung | Prüfung |
|---|---|---|
| K0 | Inventarbilder neu erzeugt: zwei Anzüge und sechs Lacke zeigen jetzt den aktuellen Stand | Bildvergleich |
| K1 | Unter der Stadt gilt ein festes Licht, unabhängig von Uhrzeit und Wetter | neue Prüfung im Teil `districts`. Am unkorrigierten Stand zeigt die Lichtmessung den Fehler, siehe [Licht](LIGHTING_AND_GRAPHICS_OVERHAUL.md) |
| K2 | Regler „Helligkeit“ im Reiter Bild, 70 bis 150 %. Er hebt dunkle Stellen an und lässt helle fast unverändert | neue Prüfung im Teil `light`: Bildmitte 32, 68 und 112 bei 70, 100 und 150 %, helle Stellen bleiben gleich |
| K3 | Leertaste, Strg, Umschalt und Maustasten folgen der Spielsprache | 2 neue Einheitentests |
| K4 | Bosszeile und acht Materialnamen auf Deutsch | 2 neue Einheitentests, vorher schlugen dieselben Bedingungen fehl (fehlende Einträge) |
| K5 | Fünf Messteile: `gait`, `grips`, `reel`, `light` und Zählung der Wörter | nur im Testbetrieb aktiv |
| K6 | Android-Build findet SDK, NDK und JDK, Querformat in beide Richtungen | **ungetestet**, Modul fehlt |

Geschichte, Figuren, Welt, Klassen und Verwandlungen sind unverändert.

## Ein Fehler in meiner eigenen Messung

Die erste Lichtmessung war falsch. Sinkt die Bildrate, setzt das Spiel das Bild aus vorherigen Bildern zusammen. Meine Messkamera nahm deshalb Reste des vorigen Ortes mit auf. Aufgefallen ist es beim Ansehen der Bilder, nicht durch die Zahlen. Die Messung ist repariert, und beide Stände wurden neu gemessen. Zwei Läufe desselben Standes weichen jetzt im Mittel um 4 von 255 voneinander ab. Orte mit bewegten Leuchtbildern (Spielautomat) schwanken stärker.

## Ergebnis der Prüfungen auf 0.2.4

Alle Teile liefen auf **einem** unveränderten Build mit 167 Dateien, Prüfsummen vorher und nachher verglichen.

| Prüfung | Ergebnis |
|---|---|
| Einheitentests in Unity | 105 von 105 bestanden (bisher 101) |
| 21 Spielteile | 574 Prüfungen bestanden, 0 fehlgeschlagen, 0 Fehlermeldungen (bisher 572) |
| Messteil `light` | 2 von 2 bestanden |
| Übersetzung ohne Unity (Simulation) | 0 Fehler |
| Tester-ZIP | alle 167 Dateien nach dem Packen mit dem geprüften Build verglichen, gleich |

**574 oder 576?** Beide Zahlen stimmen, sie zählen Verschiedenes. Die 21 Spielteile enthalten zusammen **574** Prüfungen. Dazu kommen 2 Prüfungen des Messteils `light`, zusammen 576 in 22 Teilen. Als Vergleichszahl gilt ab jetzt nur noch die Zahl der Spielteile: 572 in 0.2.3, 574 in 0.2.4. Messteile werden getrennt genannt.

`gait`, `grips` und `reel` liefen auf einem früheren Zwischenstand von 0.2.4. An Bewegung und Waffen hat sich danach nichts geändert.

**Bildzeiten**, einzeln gespielt, RTX 5060, 1080p, *Ultra*:

| Teil | 0.2.3: Median / 95 % / 99 % in ms | 0.2.4 |
|---|---|---|
| Stadt | 4,6 / 11,0 / 15,1 | 4,1 / 9,6 / 13,2 |
| Viertel | 6,0 / 14,4 / 18,7 | 6,0 / 13,8 / 18,4 |
| Eröffnung | 7,6 / 18,2 / 21,5 | 7,8 / 18,3 / 22,1 |

Die Unterschiede liegen im Bereich normaler Schwankung zwischen zwei Läufen.

Diese Zahlen belegen, dass das Spiel **technisch funktioniert**. Sie sagen nichts darüber, ob es Spaß macht oder gut aussieht, siehe [QUALITY_GATES.md](QUALITY_GATES.md).

## Umfang des Projekts

| Bereich | Umfang |
|---|---|
| Regelkern (`Core`) | 47 Dateien, rund 10.300 Zeilen |
| Spiel (`Runtime`) | rund 112 Dateien, 24.000 Zeilen |
| Generatoren (`Art`) | 66 Skripte, rund 18.000 Zeilen |
| Inhalte | 434 Modelle, 562 Texturdateien, 237 Klangdateien, rund 500 MB |
| Welt | 9.257 Objekte, 744 Lampen, 24 Zonen |
| Geschichte | 6 Kapitel, 4 Nebengeschichten |

## Was gut ist und bleiben muss

Reaktion der Steuerung, Fluggefühl, Explosionen, Mawgrid und das Duell mit Vane, Dialoge und Humor, reproduzierbare Produktion, sauber getrennter Regelkern, vollständig automatisch durchspielbare Kampagne.

## Was diese Prüfung nicht leisten konnte

Kein Test auf einem echten Handy, kein zweiter PC, keine schwächere Grafikkarte, kein Netz außerhalb dieses Rechners, keine Beurteilung von Klang, keine fremden Testpersonen.
