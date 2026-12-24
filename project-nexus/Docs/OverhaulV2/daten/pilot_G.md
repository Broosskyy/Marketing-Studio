# Pilot G: Gehen 0,3 bis 30 m zusammen?

**Frage:** Halten Bewegung, Kamera, Treffer und Physik, wenn ein Wesen 30 cm und ein anderes 30 m groß ist?

**Was gebaut ist:** Atelier → Reiter „Effekte“ → „Pilot: Größen“, oder Startoption `-nexus-pilot g`. Thimble (0,3 m), Juno (1,8 m) und Tor in 6 m und 30 m stehen auf demselben Boden. Tempo, Reichweite, Schrittdauer und Kamera folgen aus der Größe (`Core/Beings/Sizes.cs`). Prüfung: `run.py <baum> play pilotg`, dazu eine Messreihe mit neun Größen.

## Messwerte (24.12.2026, zwei Läufe auf demselben Build: 30 von 30 und 30 von 30 Prüfungen, keine Fehler)

| Größe | Masse | Tempo | in Körperhöhen je Sekunde | größter Sprung im Tempo | Anteil am Bild |
|---|---|---|---|---|---|
| 0,2 m | 0,18 kg | 1,7 m/s | 8,6 | 0,0 bis 0,1 m/s | 47 % |
| 0,3 m | 0,6 kg | 2,1 m/s | 7,1 | 0,0 bis 0,1 m/s | 47 % |
| 0,6 m | 4,8 kg | 3,0 m/s | 5,0 | 0,1 m/s | 47 % |
| 1,8 m | 62 kg | 5,2 m/s | 2,9 | 0,1 m/s | 49 % |
| 3 m | 160 kg | 5,4 m/s | 1,8 | 0,1 m/s | 48 % |
| 6 m | 1280 kg | 7,7 m/s | 1,3 | 0,1 m/s | 49 % |
| 12 m | 10 t | 10,8 m/s | 0,9 | 0,2 m/s | 51 % |
| 30 m | 160 t | 17,1 m/s | 0,6 | 27,8 bis 30,0 m/s | 53 % |
| 60 m | 1280 t | 24,2 m/s | 0,4 | 11,7 bis 12,7 m/s | 55 % |

- Jede Größe erreicht genau das Tempo ihres Plans und steht ohne Zittern.
- **Klettern und Mitfahren:** Thimble klettert in 25 s 5,9 bis 6,1 m am Bein des Riesen hoch. Auf der Schulter bleibt es stehen, während er 11 s im Kreis geht. Größte Abweichung im Bild: 0,00 bis 0,01 m.
- **Treffer:** 0,3 m trifft 6 m mit 70 Schaden, 6 m trifft 0,3 m mit 137 von 400.
- **Tritt:** kostet Juno 136 von 400 Leben. Für diese Messung stellt die Prüfung Juno unter den Fuß, von selbst trifft er nur zufällig.
- **Stoß:** Derselbe Stoß wirft 0,6 kg 15,4 bis 16,0 m weit, 62 kg 4,3 bis 4,7 m, 1280 kg 2,2 m. 160 t bewegen sich nicht.
- **Lose Dinge:** 30 Kisten unter dem gehenden Riesen, schnellste 3,4 bis 5,8 m/s, keine durch den Boden gedrückt.
- Bildzeit, Median und 95 % der Bilder: 17,4 / 37,6 und 16,7 / 46,5 ms, neben anderer Arbeit auf demselben Rechner.

**Warum die festen Zahlen der heutigen Figur nicht reichen**, dieselbe Steuerung bei anderer Größe:

| Größe | schwebt über dem Boden | steigt über Stufen bis |
|---|---|---|
| 0,2 m | 40 % der Körperhöhe | 100 % der Körperhöhe |
| 0,3 m | 27 % | 100 % |
| 1,8 m | 4 % | 23 % |
| 30 m | 0 % | 1 % |

![Größen, Klettern, Schulter, Tritt, Kampf](../bilder/pilot_G_groessen.jpg)

**Beim Messen gefunden und behoben:**

- Wer auf dem Riesen stand, war im Bild immer ein Bild zu spät dran. Gemessen waren bis zu 1,6 m Abstand.
- Derselbe Tritt kostete 0 oder 136 Leben, je nachdem, wo ein Bild endete.
- In der Prüfung `bodies` rutschten die Füße eines 50 m hohen Zweibeiners um 6 bis 10 % seines Wegs. Ein steifer Fuß rollte über ein Zehengelenk ab, das er nicht hat. Jetzt sind es 0,3 bis 1,7 %.

## Was nicht stimmt

- **Ab 30 m wird es unruhig.** Im vollen Tempo hat der Riese in 46 bis 47 % der Bilder keinen Bodenkontakt, sein Tempo springt um bis zu 30 m/s (60 m: 39 bis 42 %, 13 m/s). Die Ursache ist nicht untersucht. Das Feld ist mit 46 m Radius für so große Wesen klein.
- **Kleine Kistentürme fallen um:** acht Kisten von 0,03 m und 0,1 m stehen nicht, von 2 m und 5 m schon, von 0,5 m nur in einem von zwei Läufen. Kleinteilige Physik braucht eigene Einstellungen oder muss wegbleiben.
- **Neben dem Riesen findet man das kleinste Wesen nicht.** Das Spiel braucht dafür einen Hinweis im Bild.
- **Nach dem Tritt steht Juno auf dem Fuß des Riesen**, statt weggestoßen zu werden (Bild unten links). Der Schaden stimmt, das Bild nicht.
- **Die Kamera des Riesen klebt manchmal an seiner Schulter.** Auf freier Fläche passt sie. Im letzten Bild der Prüfung (unten rechts) steht sie viel zu nah, und das in zwei verschiedenen Builds. Ich vermute den Kraterrand hinter ihm, untersucht ist es nicht.
- **Die Bildzeit schwankt:** 5 % der Bilder brauchen länger als 37,6 und 46,5 ms, angestrebt sind 33 ms. Allein auf dem Rechner ist das nicht gemessen.

## Urteil

| | |
|---|---|
| **Technisch bewiesen** | 0,3 bis 12 m laufen auf derselben Grundlage sauber. Klein und groß treffen sich bis 6 m, bei 30 m halten Tritt, Klettern und Mitfahren. Das Laufen im vollen Tempo hält nicht, die Kamera nur auf freier Fläche |
| **Sieht plausibel aus** (meine Durchsicht der Standbilder) | Der Riese wirkt groß, weil Mauerwerk, Moos und das Haus auf seiner Schulter den Maßstab zeigen. Die Sicht von Thimble am Boden trägt |
| **Braucht dein Urteil** | Ob sich der Riese schwer und das kleinste Wesen flink **anfühlt**, ob ein Tritt fair ist und ob Spielende so groß sein dürfen oder Riesen besser Orte und Gegner bleiben |

**Mein Vorschlag:** spielbar bis 12 m planen, 30 m nur langsam und als Gegner oder Ort, 60 m vorerst gar nicht.

**Nicht geprüft:** Ein Kampf mit Fähigkeiten gegen den 30-m-Riesen. Riesen in der Stadt: Häuser, Türen, Wege der Gegner und Fahrzeuge kennen nur Menschengröße. Mehrere Riesen zugleich, Android und Netz sind nicht gemessen.
