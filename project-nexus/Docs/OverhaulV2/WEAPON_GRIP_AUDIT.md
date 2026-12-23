# Prüfung aller Waffen

Geprüft im echten Windows-Build (Zwischenstand 0.2.4, Haltung wie in 0.2.3): **11 Schusswaffen-Zustände × 3 Körper × 12 Haltungen = 396 Messungen**, dazu Nahaufnahmen von zwei Seiten, vier Nahkampfwaffen auf drei Körpern und vier bewaffnete Gegner. Tabelle: [grips_vorher.csv](daten/grips_vorher.csv).

## Antwort auf deine Frage

**Nein, die Waffen sitzen nicht alle richtig.** Aus der normalen Spielkamera wirken sie brauchbar, und der Lauf zeigt beim Zielen auf ein halbes Grad genau. Aus der Nähe stimmen aber die Verbindungen zwischen Hand, Schulter und Waffe bei fast allen langen Waffen nicht.

| Rang | Fehler | Betrifft | Beleg |
|---:|---|---|---|
| 1 | Waffe steht **schräg in der Faust**, weil nur die Waffe zum Ziel gedreht wird, nicht die Hand | alle Schusswaffen beim Zielen | 40° bei Pistole und Maschinenpistole, 63 bis 64° bei allen anderen |
| 2 | **Linke Hand erreicht den Vordergriff nicht** | SIROCCO bei allen, GRAVEL bei Juno und HALCYON, LARK und ARCLIGHT bei Juno | 7 bis 16 cm Abstand |
| 3 | Schaft liegt **über der Schulter neben dem Helm** statt in der Schulter | alle langen Waffen | Nahaufnahmen |
| 4 | Beim **Nachladen** steckt der Schaft im Oberarm, die linke Hand greift ins Leere | GRAVEL, LONGSHORE, HELIX, TRIAD | Nahaufnahmen, Hand 30 bis 65 cm von der Waffe entfernt |
| 5 | Waffe ist beim Laufen und Stehen **unsichtbar**, bis man zielt. Es gibt weder Holster noch Rückenhalterung | alle Schusswaffen | `Arsenal.Holster()` blendet aus |
| 6 | Hand umfasst den **Schaft statt der Handfläche**: Das Handgelenk liegt auf dem Griffpunkt | linke Hand, alle | Handfläche immer rund 44 mm daneben |
| 7 | Beim Zielen mit Fernrohr ist die Figur unsichtbar, die Waffe schwebt | LONGSHORE, TRIAD 2 | So gewollt für die eigene Kamera, fällt aber in Fotomodus und Aufnahmen auf |

## Kompatibilitätsmatrix: linke Hand am Vordergriff beim Zielen

Abstand in Millimetern. Gut heißt bis 20, knapp bis 50.

| Waffe | Juno | HALCYON | BASALT | Waffe schräg in der Faust |
|---|---|---|---|---:|
| VESPER (Pistole) | gut (18) | gut (0) | gut (0) | 40° |
| LARK (Gewehr) | **fehlt** (75) | knapp (45) | gut (6) | 64° |
| LARK, Evolution | **fehlt** (75) | knapp (45) | gut (6) | 64° |
| SIROCCO (Maschinenpistole) | **fehlt** (159) | **fehlt** (129) | **fehlt** (90) | 40° |
| GRAVEL (Schrotflinte) | **fehlt** (110) | **fehlt** (79) | knapp (39) | 64° |
| LONGSHORE (Scharfschütze) | gut (13) | gut (0) | gut (0) | 63° |
| HELIX (Energie) | gut (10) | gut (0) | gut (0) | 64° |
| ARCLIGHT (Ladegeschütz) | **fehlt** (72) | knapp (32) | gut (0) | 64° |
| TRIAD Form 1 | gut (0) | gut (0) | gut (0) | 64° |
| TRIAD Form 2 | gut (0) | gut (0) | gut (0) | 63° |
| TRIAD Form 3 | gut (0) | gut (0) | gut (0) | 64° |

Juno schneidet am schlechtesten ab. Wahrscheinliche Ursache ist die Reichweite der Arme: Alle Körper nutzen dieselbe Haltung, aber nicht dieselben Maße.

**Jede Spalte bleibt trotzdem auf „visuell nicht abgenommen“**, weil die Fehler 1, 3 und 4 auch dort gelten, wo die linke Hand passt.

## Nahkampf

| Waffe | Stand | Lauf | Schlag | Urteil |
|---|---|---|---|---|
| TIDEBLADE | Klinge schräg vor dem Körper | Klinge senkrecht nach oben | gut lesbar | brauchbar, Laufhaltung unnatürlich |
| GAVEL | großer Hammer waagerecht in **einer** Hand | ebenso | beidhändiger Schwung fehlt | wirkt gewichtslos, braucht zweite Hand |
| TWINFANGS | beide Klingen kreuzen dicht vor dem Bauch | besser | gut | Ruhehaltung ändern |
| BULWARK | Schild seitlich am Arm, deckt den halben Körper | ebenso | Schild wird beim Ziehen flach wie ein Tablett gehalten | Blockhaltung gut, Übergang falsch |

## Gegner

Gegner nutzen eine Kopie derselben Griffzahlen (`Human.cs`). Sichtbar: Der Schildträger hält seinen Schild in der Bereitschaft fast waagerecht, erst beim Vorrücken steht er richtig. Gewehr, Pistole und Scharfschützengewehr sitzen im Stand glaubwürdiger als bei Juno. Auch bei ihnen dreht das Spiel aber die Waffe und nicht die Hand. Ihre Handabstände sind nicht gemessen, nur betrachtet.

## Bilder

![Waffen in Junos Händen](bilder/waffen_juno_1.jpg)
![Waffen in den Händen von HALCYON](bilder/waffen_halcyon.jpg)
![Waffen in den Händen von BASALT](bilder/waffen_basalt.jpg)
![Nahkampf](bilder/nahkampf.jpg)
![Gegner](bilder/waffen_gegner.jpg)

Weitere: [Juno, zweiter Satz](bilder/waffen_juno_2.jpg)

## Woran es liegt

- **Eine einzige feste Griffangabe für alle Waffen**, an drei Stellen kopiert: `Player/Arsenal.cs`, `Enemies/Human.cs`, `Net/NetBody.cs`. Nahkampf hat eigene Zahlen in `Blade.cs` und `Postmaster.cs`.
- Das Waffenmodell kennt nur vier Punkte: linke Hand, Mündung, Visier, Auswurf. Schulter, Griffachse, Magazin und Halterung fehlen.
- Die Anpassung der linken Hand ist beim Nachladen, Untersuchen und Blocken abgeschaltet.

## Lösung: ein Griff-System aus Daten

```
Grip (je Waffe)
  main        Lage und Achse des Griffs, Fingerhaltung, Zeigefinger am Abzug
  support     Lage, Achse, Fingerhaltung, Pflicht oder wahlweise
  stock       Punkt, der in die Schulter gehört
  sight, muzzle, eject, magazine
  carry       Halterung: Hüfte, Rücken links/rechts, Brust, Arm (Exo-Waffen), keine
  hold        Haltungsfamilie: pistol, long, heavy, blade, greatblade, polearm, bow, staff, shield
  reload      Ablauf und Weg der linken Hand

BodyFit (je Körper)
  Schulterpunkt, Armlänge, Handgröße, Platz für Halterungen, Sperrzonen (Schulterplatten, Pack)
```

**Reihenfolge je Bild:** Haltung aus der Animation → Waffe mit Schaft an die Schulter → rechte Hand an den Griff → linke Hand an den Vordergriff → Finger → Rückstoß obendrauf. Heute ist es umgekehrt: Die Waffe hängt an der Hand und wird danach weggedreht.

Dasselbe System nutzen Held, Gegner, Mitspieler und Atelier. Kommt eine Waffe hinzu, die nicht passt, meldet das die Prüfung und nicht der Spieler.

### Vorbereitet für künftige Arten

| Art | Haltung | Besonderheit |
|---|---|---|
| Zweihandschwert, Hammer, Axt | greatblade | linke Hand gleitet am Stiel |
| Speer, Stab | polearm, staff | zwei freie Griffpunkte, Tragen auf dem Rücken |
| Bogen | bow | rechte Hand an der Sehne, Pfeil aus Köcher |
| Armbrust | long | wie Gewehr, eigener Nachladeweg |
| Schild | shield | am Unterarm, zugleich mit Einhandwaffe |
| Exo-Waffe | arm | sitzt am Unterarm, keine Fingerhaltung |

## Abnahme

| Wert | Heute | Ziel |
|---|---:|---:|
| Schräglage der Waffe in der Hand | 40 bis 64° | höchstens 8° |
| Linke Handfläche am Vordergriff | 31 bis 128 mm | höchstens 15 mm |
| Schaft zur Schultertasche | nicht gemessen | höchstens 25 mm |
| Handgelenk links gebeugt | 33 bis 49° | höchstens 35° |
| Waffe im Körper beim Nachladen | sichtbar | keine Durchdringung über 10 mm |
| Mündung zum Ziel | unter 1°, beim Zielen nach unten bis 5° | unter 1° |

Die Messwerte allein reichen nicht. Freigabe erst nach deiner Durchsicht der Nahaufnahmen.

## Noch nicht geprüft

Rückstoß in Nahaufnahme, Waffenwechsel, Zustand während einer Verwandlung und Ausweichen mit Waffe. Das Messteil `grips` bekommt dafür im ersten Arbeitspaket zusätzliche Haltungen.
