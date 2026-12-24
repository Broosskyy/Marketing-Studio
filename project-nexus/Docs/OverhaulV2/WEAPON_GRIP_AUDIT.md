# Waffen in der Hand: Prüfung und Lösung

**Stand:** 24. Dezember 2026, Fassung 0.3 in Arbeit, Zweig `p1/grips`. Gemessen im Windows-Build dieses Zweigs, nicht auf Android: Schusswaffen und Nahaufnahmen auf `be7c18a`, Klingen auf `f8a01cd`. Dazwischen änderte sich nur die Trefferregel der Klingen.

**Kurz:** Die Hände liegen jetzt an den Griffen und der Schaft an der Schulter, bei Juno, HALCYON, BASALT, Gegnern, Postmaster und Mitspielern. 730 von 759 geprüften Haltungen halten alle Grenzwerte ein, 29 nicht. **Freigegeben ist nichts davon:** Das kann nur ein Mensch, der die Bilder und das Spiel ansieht.

## Was falsch war und was heute gilt

| Fehler | Ursache | Heute |
|---|---|---|
| Waffe stand 40 bis 64° schräg in der Faust | Nur die Waffe wurde zum Ziel gedreht, nicht die Hand | Der Körper zielt, die Waffe liegt fest im Griff |
| Linke Hand bis 16 cm neben dem Vordergriff | Eine Haltung für alle Körper | Hand sucht den Griff. Reicht der Arm nicht, dreht sich der Brustkorb ein |
| Schaft neben dem Helm | Schulterpunkt fehlte | Schaft liegt in der Schultertasche, je Körper gemessen |
| Beim Nachladen griff die Hand ins Leere | Keine Kontaktpunkte | Hand führt das Magazin, Verschluss und Pumpe bewegen sich mit |
| Waffen verschwanden | `Holster()` blendete sie aus | Sie hängen sichtbar am Körper |
| Hammer in einer Hand, Klinge zeigte beim Schlag irgendwohin | Clip legte nur die Hand fest | Beidhändige Schläge, Klinge führt die Bewegung |
| Treffer unabhängig von der Klinge | Kegel vor dem Körper | Getroffen wird, was die Klinge überstreicht |
| Kolben steckte beim Zielen bis 56 mm im Kinn, bei Rüstungen bis 42 mm in der Brustplatte, beim Betrachten bis 54 mm im Oberarm | Brust, Kinn und Oberarm kamen im System nicht vor | Brustform jedes Körpers und Schaftform jeder Waffe sind gemessene Daten. Die Wange liegt auf dem Schaft, der Arm weicht aus |
| **Erster Schlag der Doppelklingen traf nie** | Der Sprung zum Ziel galt als schneller Lauf. Das Bremsrutschen ersetzte den Schlag | Ein Schlag rutscht nicht, und der Held bleibt am Ziel stehen, statt hindurchzulaufen |
| Säbel traf bei BASALT manchmal auch, wer **hinter** dem Helden stand | 70 ms vor dem Treffer ist die Klinge noch über der Schulter. Ob das zählte, hing von der Bildrate ab | Bis zum Auftreffen zählt hinter dem Helden nichts, außer bei Rundumschlägen |
| **Rechte Hand löste sich vom Arm**, etwa 6 mm je Schuss, dauerhaft | `RigBody.cs` addiert den Rückstoß jeden Frame auf die Hand und nimmt ihn nie zurück | Hand kehrt in jedem Bild an den Arm zurück |

Der Fehler mit der Hand steckt **auch in der veröffentlichten Fassung 0.2.4**. Nach 40 Schüssen fehlen dort mehr als 20 cm zwischen Hand und Unterarm.

## Zahlen

| Wert | 0.2.4, schlechtester | 0.3, 95 % liegen unter | 0.3, schlechtester | Ziel |
|---|---:|---:|---:|---:|
| Waffe schräg in der Hand | 64° | 4,4° | 7,9° | 8° |
| Rechte Handfläche zum Griff | 44 mm | 0 mm | 0 mm | 15 mm |
| Linke Handfläche zum Kontakt, auch beim Nachladen | 650 mm | 0 mm | 29 mm | 20 mm |
| Schaft zur Schultertasche beim Zielen | nicht gemessen | 22 mm | 22 mm | 25 mm |
| Handgelenk gebeugt | 49° | 28° | 30° | 35° |
| Mündung zum Ziel | 5° | 0,0° | 0,0° | 1° |
| Waffe im Körper | nicht gemessen | 9 mm | 41 mm | 10 mm |

Gezählt sind drei Körper, elf Waffen-Zustände und je 21 bis 24 Haltungen. Die alten Werte stammen aus 396 Messungen mit zwölf Haltungen. Beim Schuss selbst weicht die Mündung bis 1,1° ab, das ist der Rückstoß. Während sich die Rüstung aufbaut, steckt die Waffe kurz bis 18 mm im Körper. Diese Haltung bewertet die Prüfung nicht. Die 0 mm der rechten Hand folgen aus der Bauweise: Die Waffe wird in die Hand gelegt. Ob die Finger gut schließen, zeigen nur die Bilder. In Bewegung schwanken die Werte von Lauf zu Lauf, beim Sprint bis 15 mm.

**Nicht im Grenzwert:**

| Waffe | Körper | Was | Haltung | Schlechtester Wert |
|---|---|---|---|---:|
| GRAVEL | Juno | steckt im Körper | Zielen tief | 16,4 mm |
| TRIAD Form 3 | Juno | steckt im Körper | Ausweichen | 12,1 mm |
| GRAVEL | HALCYON | linke Handfläche | Ausweichen, Sprung | 29,3 mm |
| LARK | BASALT | steckt im Körper | Betrachten 2 | 10,5 mm |
| LARK | BASALT | Unterarm verdreht | Betrachten 2 | 64,4° |
| LARK, Evolution | BASALT | steckt im Körper | Betrachten 2 | 11,0 mm |
| LARK, Evolution | BASALT | Unterarm verdreht | Betrachten 2 | 64,5° |
| GRAVEL | BASALT | steckt im Körper | Schuss, Zielen seitwärts, Schweben und Zielen, Zielen, Zielen tief, Ausweichen, Sprint | 22,7 mm |
| LONGSHORE | BASALT | steckt im Körper | Sprint, Zielen, Laufen, Zielen tief | 26,5 mm |
| ARCLIGHT | BASALT | steckt im Körper | Betrachten 2, Laufen, Zielen tief | 16,6 mm |
| TRIAD | BASALT | steckt im Körper | Sprint | 10,6 mm |
| TRIAD Form 2 | BASALT | linke Handfläche | Gehen | 20,7 mm |
| TRIAD Form 2 | BASALT | steckt im Körper | Zielen, Zielen seitwärts, Zielen hoch, Schweben und Zielen, Schuss, Zielen tief, Sprint | 40,8 mm |

**Die Tiefenmessung war viermal blind und meldete 0 mm.** Zuletzt bei LONGSHORE und TRIAD Form 2, weil das Zielfernrohr die Waffe ausblendet. Seitdem gilt „nicht messbar“ als Fehler, und bei jedem Körper werden zur Gegenprobe zwei Waffen absichtlich in die Brust geschoben. Die Messung zeigt dort 87 bis 109 mm.

![Matrix](bilder/waffen_matrix.png)

Jede Zelle als Zahl: [grips_nachher.csv](daten/grips_nachher.csv). Stand davor: [grips_vorher.csv](daten/grips_vorher.csv).

## Nahkampf

Alle 96 Schläge (vier Waffen, drei Körper, je acht) treffen das Ziel mit der sichtbaren Klinge, höchstens 178 mm daneben. Erlaubt sind 300 mm Zugabe zur Klinge. Niemand hinter dem Helden wird getroffen, außer bei Rundumschlägen. Mit einem Ruckler vor jedem Schlag (16 Schläge) und an einem Körper ohne Hände (8 Schläge) treffen auch alle, höchstens 267 mm daneben.

| Waffe | 0.2.4 | 0.3 | Sieht noch nicht gut aus |
|---|---|---|---|
| TIDEBLADE | Klinge schräg vor dem Körper | tief an der Seite, im Block schräg vor dem Körper | im Stand hängt sie schlaff am Bein |
| GAVEL | großer Hammer in einer Hand | beide Hände am Stiel, auch in jedem Schlag | |
| TWINFANGS | Klingen kreuzen vor dem Bauch | tief an beiden Seiten | bei Juno stehen die Klingen dicht vor den Oberschenkeln |
| BULWARK | flach wie ein Tablett | steht am Arm und deckt im Block den Körper | kippt im dritten Schlag fast in die Waagerechte |

## Gegner, Postmaster, Mitspieler

Alle benutzen denselben Griff wie der Held. Bei Mitspielern sind die Haltungen gemessen, beim Postmaster beide Hände am Hammer, beides im Grenzwert. Bei den vier bewaffneten Gegnern ist gemessen, dass die zweite Hand nicht hinter den Rücken greift. Der Rest ist nur in Nahaufnahmen betrachtet: Gewehr und Scharfschützengewehr sitzen glaubwürdig.

## Bilder

| | Vorher und nachher | Alle Waffen aus der Nähe |
|---|---|---|
| Juno | [Teil 1](bilder/waffen_vergleich_juno_1.jpg), [Teil 2](bilder/waffen_vergleich_juno_2.jpg) | [Bild](bilder/waffen_nah_juno.jpg) |
| HALCYON | [Bild](bilder/waffen_vergleich_halcyon.jpg) | [Bild](bilder/waffen_nah_halcyon.jpg) |
| BASALT | [Bild](bilder/waffen_vergleich_basalt.jpg) | [Bild](bilder/waffen_nah_basalt.jpg) |
| Nahkampf | [vorher](bilder/nahkampf.jpg) | [nachher](bilder/nahkampf_nachher.jpg) |
| Gegner | [vorher](bilder/waffen_gegner.jpg) | [nachher](bilder/waffen_gegner_nachher.jpg) |

## Die Lösung: ein Griff-System aus Daten

Alle Zahlen stehen jetzt an zwei Stellen, nicht mehr verstreut in fünf Dateien:

| Datei | Inhalt |
|---|---|
| `Core/Body/Grips.cs` | je Waffe: Griff, Vordergriff, Schaftpunkt, Visierlinie, Abzug, Magazin, bewegliches Teil, Klinge, Tragplatz. Je Waffenart: Haltung im Stand, im Lauf, beim Rollen, Nachladen und Betrachten |
| `Core/Body/FitDef.cs` | je Körper: Schultertasche, Dicke von Rücken, Gürtel und Oberschenkel, Handgröße, Magazintasche |

**Reihenfolge in jedem Bild:** Haltung und Füße → Waffe von der Schulter aus an ihren Platz → rechte Hand an den Griff → linke Hand an Vordergriff, Magazin oder Verschluss → Finger schließen → Rückstoß bewegt Waffe und Körper gemeinsam. Reicht der linke Arm nicht, dreht sich der Brustkorb weiter ein. Die Mündung zeigt dabei immer genau dorthin, wohin der Schuss geht.

Held, Gegner, Postmaster und Mitspieler benutzen denselben Code (`Runtime/Kit/Grip*.cs`).

### Nachladen

Ein Ablauf für jede Waffe: Hand ans Magazin → herausziehen → fallen lassen → neues aus der Gürteltasche → einsetzen → Verschluss, Schlitten, Deckel oder Pumpe betätigen → zurück an den Vordergriff. Das Magazin hängt in dieser Zeit wirklich an der Hand, die Teile bewegen sich mit.

### Nahkampf

- Die Schläge sind neu gebaut. Vorher legte der Clip nur die Hand fest, die Klinge zeigte irgendwohin: Beim Überkopfschlag landete der Hammerkopf **neben der Hüfte** statt vor dem Gegner. Jetzt sagt jeder Schlag, wohin Klinge und Schneide zeigen, und Handgelenk und Ellbogen folgen daraus (`Art/anim_edge.py`).
- Der Hammer hat einen eigenen Satz **beidhändiger** Schläge und schlägt mit der Schlagfläche statt mit den Düsen.
- Getroffen wird, was die **sichtbare Klinge** im Schlagfenster überstreicht, mit 30 cm Zugabe.
- Der Postmaster benutzt dieselbe Technik. Dauer und Trefferzeit seiner Angriffe sind unverändert.

### Tragen

Waffen verschwinden nicht mehr. Pistole am Oberschenkel, Maschinenpistole an der Hüfte, lange Waffen gekreuzt auf dem Rücken, Säbel am Gürtel, Doppelklingen im Kreuz, Schild und Hammer auf dem Rücken. Ziehen und Wegstecken sind sichtbare Wege der Hand.

### Vorbereitet für künftige Arten

Haltungsklassen mit Grundwerten gibt es schon für: Armbrust, Werfer, Bogen, Stab, Zauberstab, Kugel, Buch, Großschwert, Großaxt, Speer, Dolch. Eine neue Waffe braucht nur eine Zeile in `Grips.cs`. Großschwert und Großaxt übernehmen die beidhändigen Schläge des Hammers. Für Bogen, Stab, Kugel und Buch fehlen noch eigene Bewegungen, weil es diese Waffen noch nicht gibt.

### Körper ohne Hände

Eine Hand ist nur eine von mehreren Arten zu tragen. Steht im Körper `Hands = false` oder fehlen die Armgelenke, hält eine **Halterung** die Waffe: Sie schwebt neben dem Körper, zielt genauso genau und schlägt selbst zu (`Runtime/Kit/GripMount.cs`). Dafür muss eine Waffe drei Dinge mitbringen:

| Was | Wozu | Feld in `Grips.cs` |
|---|---|---|
| Mitte | der Punkt, an dem die Halterung greift | `Middle` |
| Wirkstelle | Mündung für Schüsse, sichtbare Klinge für Schläge | Knoten `muzzle` oder `EdgeA`, `EdgeB` |
| Art | ob sie zielt, schlägt oder schützt | `Class` |

Griff, Vordergriff, Schaft und Magazin sind nur für Hände nötig. Wer eine neue Waffe baut und nur diese drei Angaben macht, bekommt eine Waffe, die an jeder Halterung funktioniert, aber noch in keiner Hand. Kreisen, Erscheinen lassen und Aufnehmen (Orbit, Manifest, Absorb) sind nicht gebaut.

## Prüfen

| Befehl | Was er prüft |
|---|---|
| `run.py <Baum> play grips_juno,grips_halcyon,grips_basalt -- -nexus-hold "gun=vesper,lark,lark_evo,sirocco,gravel,longshore"`, danach dasselbe mit `gun=helix,arclight,triad,triad_2,triad_3` | jede Schusswaffe × Körper × Bewegung mit Urteil je Zeile. In zwei Hälften, weil HALCYON am Stück 605 s braucht |
| `play holds_juno,holds_halcyon,holds_basalt,holds_enemies` | Nahaufnahmen von fünf Seiten, dazu Traglage auf dem Rücken |
| `play edges` | jeder Schlag gegen ein stehendes Ziel, dazu ein Ruckler vor jedem Schlag und ein Körper ohne Hände |
| `play hands` | Mitspieler, Postmaster, Rechenzeit |
| `play holds -- -nexus-hold "body=juno;gun=lark;pose=aim;see=hand"` | eine einzelne Nahaufnahme |
| `-nexus-grips <Datei>` | andere Griffzahlen ohne neuen Build |

Die Matrix zeichnet `Tools/grip_matrix.py` aus der Tabelle.

## Offen

**Sieht noch schlecht aus oder ist messbar falsch**

| Was | Wie schlimm |
|---|---|
| **TRIAD Form 2 bei BASALT:** Der Schaft steckt beim Zielen im rechten Oberarm | bis 41 mm. In der eigenen Kamera verdeckt, weil das Fernrohr die Waffe ausblendet. Für Mitspieler und im Fotomodus dürfte es sichtbar sein, dort nicht nachgesehen |
| GRAVEL und LONGSHORE bei BASALT: dasselbe | 23 und 27 mm |
| GRAVEL bei HALCYON: Linke Hand verliert beim Springen und Ausweichen die Pumpe | 24 und 29 mm |
| LARK bei BASALT, Betrachten von der anderen Seite: Unterarm verdreht | 65° statt 60° |
| Die Stulpen von BASALT sind dicker als die Lücke zwischen Arm und Waffe | in fast allen Nahaufnahmen eng |
| Linke Hand liegt von unten am Vordergriff, Daumen und Finger stehen teils ab, statt zu greifen | bei LARK, GRAVEL, LONGSHORE und ARCLIGHT sichtbar |
| Arme beim Zielen fast gestreckt, vor allem bei Juno | wirkt steif, dafür gibt es keinen Grenzwert |
| Auge und Visierlinie liegen auseinander | im Mittel 104 mm, höchstens 163 mm. Dafür gibt es keinen Grenzwert |
| Breacher hält die Schrotflinte hinter dem Schild fast senkrecht | er zielt sichtbar nicht. Auch der Engineer hält die Pistole im Bild „Zielen“ gesenkt |
| Rechenzeit des Griffs je Figur und Bild | 212 bis 559 µs auf dem PC bei Last durch andere Spiele. **Ziel von 150 µs verfehlt**, in Ruhe nicht nachgemessen |

**Nicht geprüft**

- Android, Browser und Steuerung am Handy
- Freigabe durch einen Menschen
- Waffenwechsel und Rückstoß als Film, nur als Einzelbilder
- Trooper in Ruhe: Das Bild ist verdeckt
- Eigene Körperformen aus dem Atelier mit jeder Waffe

**Wunsch an die Bewegung:** In `RigBody.cs` die Zeile `T[handR].position +=` entfernen. Der Griff gleicht sie heute nur aus.
