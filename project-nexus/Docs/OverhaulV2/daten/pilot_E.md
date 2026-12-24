# Pilot E: Passen sehr verschiedene Stile in ein Bild?

**Frage:** Können Stadt, Blockwelt und Fels mit Wesen aus ganz verschiedenen Bildwelten in einer Szene stehen, ohne wie aus verschiedenen Spielen zu wirken? Und welche Bildsprache leistet das besser?

**Aufbau:** Atelier → Reiter „Effekte“ → „Pilot: Ein Bild“. Eine gepflasterte Stadtecke, eine Terrasse aus Blöcken und ein Schrein der Schlucht, dazwischen 15 Figuren aus neun Bildarten. *Nachladen* wechselt die Bildsprache, *Waffenwechsel* die Tageszeit. Prüfung: `run.py <baum> play pilote`.

| Fassung | Was sich ändert |
|---|---|
| **A Werkstück** | nichts, so sieht das Spiel heute aus |
| **A mit gebranntem Ton** | Rasterwesen leuchten nicht mehr von innen und haben ruhigere Farben |
| **B Gemalt** | halb so viel Oberflächenrelief, wenig Glanz, farbige Schatten |

Alle drei Fassungen benutzen dieselben Körper und dasselbe Licht.

![Sechs Ansichten der Szene](../bilder/pilot_E.jpg)

## Gemessen (24.12.2026)

Jede Figur wurde einzeln vor ihrem Hintergrund gemessen, zu vier Tageszeiten und in drei Fassungen, zusammen 180 Ansichten. „Gut zu erkennen“ heißt: Sie unterscheidet sich im Mittel oder an mindestens 60 % ihres Umrisses vom Hintergrund. Tabelle: [harmonie.csv](harmonie.csv).

- **147 von 180 Ansichten sind gut zu erkennen.** Zwischen A und B gibt es dabei keinen nennenswerten Unterschied: je Tageszeit 12 bis 13 von 15 bei A, 11 bis 13 bei B.
- **Schwarm und Wasser fallen durch.** Der Papierschwarm Murmur ist in allen zwölf Ansichten schwer zu erkennen, das Wasserwesen Rill in sieben von zwölf. Dem Schwarm fehlt ein fester Umriss, das Wasser nimmt die Farbe dahinter an.
- **Feste Körper bestehen:** 142 von 156. Am schwächsten ist der blau-violette Lanzer, der knapp unter der Grenze liegt.
- **Das innere Leuchten fällt nachts auf.** Der große Pixelriese ist nachts dreimal so hell, wie es das Licht vor Ort erlaubt. Als gebrannter Ton nicht mehr.
- **Bildzeit:** im Mittel 17,5 ms bei 1920 × 1080, neben anderer Arbeit auf demselben Rechner.

## Mein Eindruck

Das ist eine Einschätzung, keine Messung.

- **A trägt.** Mensch, Steinriese und Klotzwesen stehen glaubwürdig auf demselben Boden, weil Licht, Schatten und Material gemeinsam sind.
- **B ist ruhiger, aber nah an A.** Hier ändern sich nur Oberflächen und Schatten. Eine wirklich gemalte Fassung bräuchte neue Texturen und wäre deutlich teurer. Wie sie aussehen könnte, zeigen die [Entwürfe](../welten/bogen_bildsprachen.jpg).
- **Das Gras der Terrasse ist zu grell** und fällt mehr heraus als jede Figur.
- **Wo es noch hakt:** Die Szene ist eine Bühne und kein gestalteter Ort. Sie zeigt, ob Stile sich vertragen, nicht wie schön eine fertige Welt wird.

## Was daraus folgt

1. **Empfehlung: A mit gebranntem Ton.** Es behält fast alles Vorhandene und behebt den einzigen Bruch, das Leuchten der Rasterwesen.
2. **Neue Regel für die Bildsprache:** Schwärme brauchen einen dichten Kern oder einen klaren Rand, durchsichtige Wesen eine helle Kante. Sonst sieht man sie im Kampf nicht.
3. Das Grün der Blockwelt wird gedämpft, bevor dort weitergebaut wird.

**Was es nicht beweist:** dass die Mischung gefällt. Das entscheidest du.
