# Pilot D: Lässt sich eine Welt zerlegen und daraus Neues bauen?

**Frage:** Kann ein Wesen Bauwerk und Boden brechen, das Material sammeln, daraus etwas anderes bauen und schmieden, ohne dass etwas aus nichts entsteht? Und welche Technik eignet sich wofür?

**Aufbau:** Atelier → Reiter „Welt“ → „Welt: Werkhof“. Feuern bricht, Zielen halten sammelt, Nachladen baut, Mausrad wechselt die Form, Waffenwechsel den Stoff, Ansehen erhitzt oder kühlt, Verwandeln schmiedet. Regeln in `Core/Matter`, Bild in `Runtime/Pilots/Matter*.cs`. Prüfung: `run.py <baum> play matter` (Ablauf) und `matterbench` (Vergleich).

**Ergebnis (24.12.2026, 17 von 17 Prüfungen im Ablauf, 14 von 14 Prüfungen im Vergleich):**

- **Brechen:** Ein Schlag nimmt 24 Zellen (19,2 t) aus der Turmwand. Verliert der Turm seinen Halt, fällt der Rest als ein Teil mit 331 Zellen und wird Schutt.
- **Sammeln:** 400,0 t passen in den Beutel, dann ist er voll. 8 Haufen bleiben liegen.
- **Neu bauen:** Aus dem Turm wird eine Brücke (32 Zellen Ziegel). Die Figur läuft darüber auf die andere Seite. Danach eine Mauer als Deckung.
- **Schmieden:** Ein Hammer aus Kupfer wiegt 727 kg, trifft mit 283 Schaden 0,45-mal je Sekunde und hebt die Kraft von 95 auf 234. Er bricht 80 Zellen auf einmal.
- **Verwandeln:** Hitze macht aus 25 Zellen Erde Ziegel.
- **Nichts geht verloren, nichts entsteht:** Boden, Haufen, Beutel und Dinge ergeben nach jedem Schritt dieselbe Summe auf das Gramm.
- **Schutz:** Fremdes Grundstück und Ankunftstor bleiben stehen. 911 geänderte Zellen passen in 1722 Byte.
- **Zurück:** 964 Zellen in 13 ms wiederhergestellt, 0 abweichend. Wer das Material noch hat, schuldet es.

![Bruch, Einsturz, Brücke, Hammer, Boden bei Tag und in der Dämmerung](../bilder/pilot_D.jpg)

**Drei Techniken an derselben Ruine** (96 × 48 × 96 m, dazu eine Mauer aus vorbereiteten Stücken). Alle Werte: [techniken.csv](techniken.csv).

| Gemessen | Klötze | Glatt aus Füllständen | Bruchstücke (Mauer 12 × 6 × 1 m in 150 Teilen) |
|---|--:|--:|--:|
| Netz eines Stücks von 16³ Zellen neu bauen | 0,30 ms | 1,15 ms | vorher einmal 76 ms |
| Kollision eines Stücks neu bauen | 0,37 ms | 0,33 ms | fertig dabei |
| Ein Schlag von 2,2 m, alles sofort: Mitte, längster | 2,5, 26,4 ms | 5,2, 19,6 ms | 24,8 ms |
| Dasselbe mit Nebenthreads: Schlag bis fertiges Bild | 58 ms, drei bis vier Bilder | 49 ms, drei bis vier Bilder | – |
| Speicher je sichtbarem Stück: Netz und Zellen | 117 und 8 KB | 41 und 8 KB | 736 KB für die Mauer |
| Zeichenaufrufe mit Schatten | 170 für die Ruine | 180 für die Ruine | 632 **zusätzlich** nach dem Bruch |
| Hauptthread je Bild für die ruhende Ruine | 1,56 ms | 0,80 ms | nicht einzeln gemessen |
| Grafikkarte je Bild für die Ruine | 0,44 ms | 0,55 ms | nicht einzeln gemessen |
| Physik | alle 39 Collider drehen: 0,47 ms | alle 40: 0,31 ms | 0,88 ms je Schritt im Fallen, ruhig nach 4,6 s |
| Netz je Schlag: Wunsch und Ergebnis | 17 und 51 Byte | 17 und 157 Byte | 19 Byte, mit Endlage 320 |
| Gespeichert je geänderter Zelle | 1,6 Byte | 2,9 Byte | 1 Bit je Teil, dazu die Endlage |

Gelesen heißt das:

- **Ruhend kostet glatter Boden nicht mehr als Klötze.** Beide liegen unter 2 ms. Ein Stück neu zu bauen dauert etwa viermal so lange, das fangen Nebenthreads ab: Beide sind nach 50 bis 60 ms fertig. Ein ruhigerer Lauf am Mittag war je Schlag 10 bis 40 % schneller. Eine frühe Messung mit 6 ms für ruhenden glatten Boden entstand unter hoher Last und gilt nicht mehr.
- **Sofort auf dem Hauptthread** dauert ein Schlag meist 2,5 bis 5,2 ms, im schlimmsten Fall 26 ms. Deshalb immer Nebenthreads.
- **Stücke brechen am schönsten, kosten aber Zeichenaufrufe.** Eine Mauer aus 400 Stücken braucht 86 ms für einen Schlag und 1641 Aufrufe mehr. Empfehlung: höchstens 60 Stücke je Mauer.

**Größe eines Eingriffs:** Der Wunsch eines Spielers misst 17 Byte. Die geänderten Zellen eines Schlags von 2,2 m Radius messen im Mittel 51 (Klötze) bis 157 Byte (glatt), im Speicher bleiben 1,6 bis 2,9 Byte je Zelle. Das ist verpackt und wieder ausgepackt, aber noch nie über ein Netz geschickt.

**Nach den ersten Läufen geändert:** Eine zweite Heilung machte die erste rückgängig (Fehler im Tagebuch, behoben, mit Test). Bauformen richteten sich nach dem Körper statt nach dem Blick, dadurch stand eine Brücke verkehrt herum. Der glatte Boden benutzt jetzt die Flächen der Stadt in ruhigeren Farben.

**Grenzen:**

- **Haufen sind ein starres Modell.** Auf einer Erdspitze ragen sie über den Hang hinaus und scheinen zu schweben.
- Der erste neue Boden eines Gebiets kostet 20 ms je Stück (glatt), Klötze 0,8 ms. Er entsteht deshalb nebenher.
- Einstürze fallen als ein Stück. Es gibt keine Statik: Ein Haus auf einer einzigen Säule steht.
- Sechs Bauformen, drei Dinge zum Schmieden. Türen, Fenster und freie Formen fehlen.
- Die Klotzfassung hat noch das grelle Grün der alten Terrassen.

**Was es nicht beweist:** dass viele Menschen gleichzeitig bauen können, dass eine ganze Region so geht, und wie schnell es auf einem Handy läuft.

**Was daraus folgt:** Glatte Oberfläche für Landschaft, Klötze für Gebautes, vorbereitete Stücke für einmalige Ereignisse. Klötze und glatter Boden teilen einen Kern. Einzelheiten in [WORLD_CREATION_AND_DESTRUCTION.md](../WORLD_CREATION_AND_DESTRUCTION.md).
