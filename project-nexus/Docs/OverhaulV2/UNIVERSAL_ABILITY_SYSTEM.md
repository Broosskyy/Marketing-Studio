# Ein System für alle Fähigkeiten

Stand: 24.12.2026. **Läuft in den Piloten** (Spieler, Helfer und Gegner benutzen denselben Zauberer). Das normale Spiel benutzt weiter `Powers.cs`.
Wer sie wirkt: [UNIVERSAL_CHARACTER_ARCHITECTURE.md](UNIVERSAL_CHARACTER_ARCHITECTURE.md). Gemessen: [Pilot B](daten/pilot_B.md), [Pilot F](daten/pilot_F.md).

## Aufbau

```
Taste, Gegner oder Netz ──> Caster.Cast(Fähigkeit, Ziel) ──> Nein + Grund
                                     │ Ja
                       Ansatz ─> Wirkung (Takte) ─> Nachwirkung      Core/Abilities, ohne Unity
                                     │ Cue: Ready, Act, Beat, End, Hit, …
                         Shows, Figure, Klang, Kamera               Runtime, darf nichts entscheiden
```

- **Eine Fähigkeit ist Daten** (`AbilityDef`): Zeiten, Ziel, Bedarf, Kosten und eine Liste von Teilen.
- **Wirkungen sind eine kurze, geschlossene Liste** (`Do`): Schaden, Heilen, Schutz, Stoßen, Ziehen, Heben, Schwere ändern, Versetzen, Zustand, Feld, Beschwören, Materie brechen, nehmen, geben, umwandeln. Eine neue Fähigkeit ist eine neue Mischung. Ein neues Wort ist eine Entscheidung über Regeln.
- **Jeder kann Absender und Ziel sein** (`IActor`): Spieler, Gegner, Mitspieler, Riese, Schwarm.
- **Bild und Regel sind getrennt.** Ohne `Shows` kommen dieselben Zahlen heraus. Darum kann ein Server dasselbe rechnen.
- **Bedarf ist ein Platz oder ein Können**, nie ein Anzug. Fehlt der Platz, kommt die Wirkung aus dem Kern, außer die Fähigkeit besteht darauf (`Strict`).

| Stufe | Regel |
|---|---|
| Ansatz (`Ready`) | kündigt an, ein schwerer Treffer bricht ab, die Kosten kommen zurück |
| Wirkung (`Act`) | in festen Takten; gleich viele, egal wie lange ein Bild dauert |
| Nachwirkung (`After`) | der Preis: Hier ist man offen |

Größe ändert Dauer (höchstens 0,75- bis 1,7-fach), Reichweite (0,6 bis 2,4) und Breite (0,5 bis 3,2), **nie den Schaden**.

Vier Regeln, die erst die Läufe gezeigt haben:

- **Reichweite zählt von Haut zu Haut**, nicht von Körpermitte zu Körpermitte. Sonst verliert ein breiter Körper seine Reichweite an den eigenen Bauch.
- **Gezielt wird von der Höhe des Ziels aus.** Aus der Brust eines 30-m-Riesen gezielt läuft jede Bodenwelle in den Boden vor seinen Füßen.
- **Wer die Welt verlässt, nimmt seine Felder mit** (`CastBoard.Forget`). Wer nur tot ist, bleibt Beteiligter, sein Feld läuft weiter.
- **Glieder eines Riesen verdecken den Riesen nicht**, sind aber Boden für den, der darauf steht.

## Schaden

**Eine Formel** (`Damage.Of`), eine Stelle zum Ändern:

> Grundwert × Kraft × Stoff × Stelle × (1 − Rüstung) × (1 + Offen)

| Faktor | Grenze |
|---|---|
| Kraft des Wirkenden | 0,5 bis 2 |
| Stoff des Ziels (`Toughness`) | aus der Tabelle, Mittel je Stoff 1 |
| getroffene Stelle | 1 bis 2 |
| Rüstung | nimmt höchstens 60 % |
| Zustand *offen* | höchstens +30 % |
| fremde Welt (steckt im Grundwert) | höchstens ±15 % |

**Die Welt ändert, wie etwas wirkt, nie ob.** `Damage.Law` begrenzt jede Aussage einer Welt auf ±15 %, ein Test hält das fest.

### Neun Schadensarten im Code, sechs im alten Text: Vorschlag

**Bei neun bleiben, aber dem Spieler nur zwei zeigen.** Begründung: Die neun Kennungen stecken in Waffen, Gegnern, Effekten und der Stofftabelle. Sechs wären eine zweite Schicht darüber, die man ständig übersetzen muss. Der alte Text will, dass niemand eine Tabelle lernen muss. Das löst die Anzeige: Am Ziel stehen nur **seine eine Schwäche und seine eine Stärke**.

| Alter Text | Code |
|---|---|
| Wucht | `Impact`, `Blast` |
| Schnitt | `Blade` |
| Geschoss | `Kinetic` |
| Hitze | `Energy`, `Shock` |
| Kälte | `Frost` |
| Geist | keine Entsprechung, nichts im Spiel verursacht ihn. Entfällt |
| – | `Gravity`, `Time`: für das Multiversum neu nötig |

### Vier Zustände

| Zustand | Code | Bedeutung für jeden Körper |
|---|---|---|
| gebremst | `Slow` | Anteil des Tempos, der fehlt (negativ: schneller) |
| gebunden | `Hold` | kann nicht weg; ab Stärke 2 auch nicht handeln |
| entflammt | `Burn` | verliert Leben je Sekunde, tötet nicht allein |
| offen | `Open` | nimmt mehr Schaden |

Wie ein Zustand aussieht, ist Sache des Körpers. Was er tut, ist überall gleich.

## Neue Fähigkeiten in den Piloten (Arbeitstitel)

| Kennung | Familie | Ansatz | Wirkung | Was bleibt liegen |
|---|---|---|---|---|
| `lantern_oath` | Magie | fünf Laternen fliegen zu einem Ring | Heilen und Schutz im Ring, am Ende Stoß nach außen | Ring und Blätterkranz sind in den Stein geschnitten und kühlen ab |
| `rootrise` | Wachstum | eine Wurzel läuft sichtbar unter dem Boden zum Ziel | neun Wurzeln halten und werfen hoch | junge Triebe |
| `stitchline` | Technik | Spule lädt | eine Nadel näht bis zu fünf Ziele aneinander, dann zieht der Faden an | Nadeln stecken im Boden |
| `closing_figure` | Form | Kanten eines Körpers werden gezeichnet | der eigene Körper wird zum Käfig und schließt sich | eingeritztes Dreieck |
| `small_eclipse` | Kosmos | Steine zittern, Licht geht zurück | Scheibe, Schwere fällt weg, dann kommt das Licht auf einmal zurück | Steine fallen, Schatten zeigen noch falsch |
| `borrowed_ground` | Materie | Boden bricht auf | ein Stück Boden wird gehoben und geworfen | Loch und Haufen, gleich schwer |
| `undertow`, `thousand_errands`, `loud_little` | Wasser, Schwarm, Klang | | eigene Fähigkeit von Rill, Murmur, Thimble | Pfützen, Briefe, Staub |
| `strike` | Nahkampf | | Ersatz für jeden leeren Platz | |

## Die 15 vorhandenen Kräfte in denselben Worten

Kosten, Abklingzeit, Schaden und Text werden aus `PowerBook` **gelesen**, nicht abgeschrieben. Es gibt also nur eine Wahrheit.

| Kraft | vollständig beschreibbar? | was fehlt |
|---|---|---|
| nano, blink, storm, kindle, rise, well | ja | – |
| seekers, volley, drone, turret | ja | im Pilot einfache eigene Geschosse und Helfer; im Spiel muss `Spawn` die vorhandenen aufrufen |
| aegis | teilweise | Gedächtnis: Aufgefangenes zurückgeben |
| sunbeam | teilweise | zwei Strahlen, die sich treffen |
| corona, bubble | teilweise | Geschosse sind noch keine Ziele |
| frost | teilweise | zweiter Treffer friert ein: Zustände müssten sich aufbauen |

**Seekers und Aegis** verlangten einen Anzug. Jetzt verlangen sie einen Platz: Seekers einen Träger (`Store`, Pflicht), Aegis einen Arm (`Arm`, sonst aus dem Kern). Im Buch der alten Kräfte steht `Suit = true` noch, weil `Powers.cs` es liest.

## Weg von `Powers.cs` hierher

1. `Hero` wird `IActor`. Nichts sichtbar anders.
2. Eine Kraft wechselt, wenn ihre Zahlen im Bot gleich sind. Reihenfolge: storm, blink, nano, rise, well, kindle (vollständig) → Geschosse und Helfer hinter `Spawn` → die vier mit fehlender Regel.
3. Gegner bekommen dieselben Fähigkeiten. `Foe` wird `IActor`.
4. Netz: Der Befehl trägt Platznummer und Ziel, der Server fragt `Caster.Check`. Danach fällt `PowerDef.Suit` weg.

## Materie

`Break, Take, Give, Turn` gehen über eine kleine eigene Schnittstelle (`MatterCall`, `MatterReply` in `Core/Abilities/IActor.cs`). Sie hat dieselbe Form und Reihenfolge wie `IMatter` des Helfers `matter` (Stand 5733454). Beim Zusammenführen wird sie dadurch ersetzt. Gewogen wird in Gramm als ganze Zahl: Was herausgenommen wird, liegt danach irgendwo.

## Grenzen

- Geschosse und Helfer (`Spawn`) laufen im Pilot im Bild, nicht im Regelkern. Ein Server könnte sie so nicht nachrechnen.
- Heben und Werfen durch mehrere Spieler gleichzeitig ist nicht geprüft, nur die Regeln dafür.
- Balance ist nicht das Ziel der Zahlen. Sie sind so gewählt, dass man jede Fähigkeit beurteilen kann.
- Die Netzwerkfähigkeit ist vorbereitet (feste Takte, Kennungen, Prüfung), aber nicht über eine Leitung gelaufen.
