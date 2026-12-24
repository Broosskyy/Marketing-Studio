# Pilot B: Bekämpfen drei Arten denselben Gegner verschieden?

**Frage:** Können ein Pflanzenwesen, ein geometrischer Körper und eine Maschine gegen denselben Gegner kämpfen, jedes auf seine Art, ohne eigene Kampfregeln?

**Was gebaut ist:** Atelier → Reiter „Effekte“ → „Pilot: drei gegen einen“, oder Startoption `-nexus-pilot b`. Gegner ist Tor, ein Steinriese von 6 m. Alle vier benutzen dieselbe Klasse für Fähigkeiten (`Caster`) und dieselben Regeln in `Core/Abilities`. Prüfung: `run.py <baum> play pilotb`. Erst kämpft jedes Wesen 20 s allein, dafür mit 900 Leben, danach alle drei zusammen mit je 400.

## Messwerte (24.12.2026, zwei Läufe auf demselben Build: 10 von 10 und 10 von 10 Prüfungen, keine Fehler)

| Wesen | Art | benutzt | Schaden allein in 20 s | dabei eingesteckt | Schaden zusammen | Leben am Ende |
|---|---|---|---|---|---|---|
| Sedge | Pflanze | Rootrise, Lantern Oath | 351 bis 353 | 58 bis 115 | 354 bis 485 | 118 und 330 von 400 |
| Tessel | geometrisch | Closing Figure, Small Eclipse | 457 | 423 bis 425 | 519 bis 639 | 8 und 0 von 400 |
| Gimbal | Maschine | Stitchline, Seekers | 1578 | 79 bis 85 | 1476 bis 1727 | 400 und 160 von 400 |

- Zusammen gewinnen die drei in beiden Läufen, nach 24,3 bis 24,5 s. Tessel ist danach am Ende: 8 und 0 Leben.
- Keine Fähigkeit kommt bei zwei Wesen vor.
- Bildzeit, Median und 95 % der Bilder: 16,7 / 25,4 und 16,7 / 16,9 ms, neben anderer Arbeit auf demselben Rechner.

![Je Zeile ein Wesen allein, unten alle drei zusammen](../bilder/pilot_B_kampf.jpg)

**Nach dem ersten Lauf geändert:** Er blieb stehen, weil ein Feld für ein Wesen weiterwirkte, das die Welt schon verlassen hatte. Jetzt nimmt jeder seine Felder mit. Ein Test zeigt beides, mit und ohne diese Regel.

## Was nicht stimmt

- **Die Zahlen sind nicht ausgewogen.** Gimbal macht allein gut dreimal so viel Schaden wie der Nächstbeste, fast alles mit den Seekers.
- **Small Eclipse ist eine glatte schwarze Scheibe.** Sie wirkt aufgeklebt und verdeckt den Gegner.
- **Im gemeinsamen Kampf gehen Streben und Faden unter.** Man sieht vor allem Wurzeln, Goldlinien und die schwarze Scheibe.
- In einem früheren Lauf färbte sich der Riese bei einem Treffer ganz rot. In den Bildern dieser Läufe war das nicht so, die Ursache ist nicht gesucht.
- Gegner und Helfer denken einfach: nächstes Ziel, Abstand halten, eine Fähigkeit nach der anderen.
- Rüstung steht in den Piloten auf 0. Geschosse und Helfer laufen nur im Bild, nicht im Regelkern.

## Urteil

| | |
|---|---|
| **Technisch bewiesen** | Drei völlig verschiedene Körper kämpfen nach denselben Regeln gegen einen vierten. Keiner braucht dafür eine Ausnahme |
| **Sieht plausibel aus** (meine Durchsicht der Standbilder) | Wurzeln, Streben und Faden sind in den Einzelkämpfen ohne Text zu unterscheiden |
| **Braucht dein Urteil** | Ob sich die drei verschieden **anfühlen**, ob der Kampf Spaß macht und ob die Wirkungen gefallen. Gekämpft haben bisher nur Programme, kein Mensch |

**Nicht geprüft:** Steuerung mit Maus, Controller und Finger in diesem Kampf, Android, Spiel über ein Netz.
