# Pilot C: Wechselt ein Wesen die Welt, ohne etwas zu verlieren?

**Frage:** Kommt ein Wesen mit Fortschritt, Ausrüstung, Zustand und laufenden Wirkungen in Welten mit anderen Gesetzen an, auch nach Speichern und Laden? Und was muss ein Server dabei prüfen?

**Aufbau:** Atelier → Reiter „Welt“ → „Welt: …“, oder Startoption `-nexus-pilot` ohne Buchstaben, dann stehen drei Tore am Platz. Regeln in `Core/Realms`, Bild in `Runtime/Pilots/RealmStage.cs`. Prüfung: `run.py <baum> play realms`. Der Spielstand bleibt unberührt, die Pilotwelten haben eine eigene Datei.

| Welt (Arbeitstitel) | Schwere | Zeit | Besonderheit |
|---|---|---|---|
| Meridian | nach unten, 1 | 1 | die Stadt, nicht formbar |
| Terrassen | nach unten, 1 | 1 | Klötze, eigene Kopie der alten Insel |
| Kiesel | zur Mitte, 0,22 | 4-fach | 60 m Durchmesser, rundum begehbar, eigener Himmel |
| Werkhof | nach unten, 1 | 1 | Ruine zum Zerlegen, siehe [Pilot D](pilot_D.md) |

**Ergebnis (24.12.2026, 24 von 24 Prüfungen):**

- **Drei Wechsel, zwei fremde Welten, dieselbe Figur:** Stadt → Klotzinsel → runder Kleinplanet → Stadt. Stufe, Ausrüstung, Aufgaben und Geld danach Zeichen für Zeichen gleich. Leben, Ladung, verstärkte Form und ruhende Fähigkeiten laufen in der Zeit des Wesens weiter.
- **Zu Fuß um den Kiesel:** 239 m in 17 s mit 4 Sprüngen über Hindernisse, die Figur steht dabei immer aufrecht. Ein Sprung trägt 10,6 m hoch, in der Stadt 2,3 m.
- **Mitten auf dem Kiesel gespeichert, alles aus dem Speicher entfernt, geladen:** gleicher Ort (0,000 m Abweichung), gleicher Zustand, 80 von 80 veränderten Zellen. Der ganze Eintrag misst 1215 Byte, davon 234 für den Boden.
- **Gegrabenes bleibt an der Grenze:** 60,2 t gegraben, 5,0 t mitgenommen, 55,2 t warten in der Welt.
- **Ohne Erlaubnis kein Durchgang:** zu weit weg, falscher Ort und kurz nach einem Treffer werden abgelehnt. Was man verdient, während sich das Tor öffnet, kommt mit.
- 13 Wechsel im ganzen Lauf, keiner schlug fehl. Schwere, Himmel, Licht und Sprunghöhe der Stadt sind danach wie vorher.

| Wechsel | Andere Seite bereit | Längstes Bild davor | Wechsel selbst | Speichern | Längstes Bild in der Sekunde danach |
|---|--:|--:|--:|--:|--:|
| Meridian → Terrassen, erstes Mal | 0,28 s | 54 ms | 13,8 ms | 24 ms | 91 ms |
| Terrassen → Kiesel, erstes Mal | 0,02 s | 17 ms | 5,9 ms | 16 ms | 451 ms |
| Meridian → Kiesel, 5-mal | 0,02 s | 42 ms | 3,0, höchstens 5,2 ms | 18, höchstens 36 ms | 113, höchstens 191 ms |
| Kiesel → Meridian, 6-mal | 0,02 s | 17 ms | 1,4, höchstens 2,7 ms | 16, höchstens 24 ms | 77, höchstens 108 ms |

Alle Einzelwerte: [weltwechsel.csv](weltwechsel.csv).

![Stadt, Terrassen und Kiesel mit derselben Figur](../bilder/pilot_C.jpg)

**Was ein Server prüfen muss.** Alles davon steht im Kern (`Core/Realms/Crossing.cs`) und ist mit Tests belegt:

| Beim Verlassen | Beim Ankommen |
|---|---|
| Das Wesen ist in der Welt, aus der der Weg führt | Die Karte ist unterschrieben, für dieses Wesen und diesen Weg |
| nahe genug am Tor (1 m Zugabe für die Verzögerung) | nicht älter als 60 s und noch nie benutzt |
| Bedingung erfüllt, klein genug für die andere Seite | Besitz und Fortschritt genau wie beim Verlassen, sonst wird noch einmal von vorn geprüft |
| 5 s ohne Treffer | An der Grenze einer eigenen Welt: Mitgebrachtes und 5 t je Woche dürfen hinaus |
| dort ist Platz, nur ein Wechsel zugleich | Erst jetzt gilt die neue Welt, vorher bleibt alles beim Alten |

**Nach dem ersten gemeinsamen Lauf geändert:** Änderte sich der Besitz, während sich das Tor öffnete, etwa die Erfahrung durch einen fallenden Gegner, brach der Wechsel ohne Erklärung ab. Jetzt schaut das Tor in diesem Fall noch einmal hin, und der Gewinn kommt mit. Wer am Tor angegriffen wird, liest, wie viele Sekunden ohne Treffer noch fehlen.

**Grenzen:**

- **Der erste Blick auf einen Boden kostet einmal Zeit.** Der Grafiktreiber übersetzt dann den Shader. Das geschieht jetzt beim Öffnen der Piloten (742 ms längstes Bild) statt beim ersten Wechsel, wo es vorher bis zu 7,4 s waren. Im Spiel gehört es auf den Ladebildschirm.
- **Ruckler bleiben:** In der Sekunde nach einem Wechsel dauert ein Bild meist 98 ms, höchstens 451 ms, gemessen neben anderer Arbeit. Angestrebt sind 33 ms.
- Runde Welten gehen so nur für **eine** Person, weil sich der Boden unter ihr dreht.
- Die Pilotwelten speichern getrennt vom Spielstand. Im Spiel muss daraus ein Speicher werden.
- Tiere, Gegner und Fahrzeuge in fremder Schwere sind nicht erprobt.

**Was es nicht beweist:** dass zwei Menschen zusammen reisen können. **Über ein Netz ist nichts gelaufen**, der „Server“ steht im selben Programm. Auf einem Handy ist nichts gemessen.

**Was daraus folgt:** Die Aufteilung in Datensatz einer Welt, Karte und Zustand eines Wesens trägt und wird übernommen. Runde Welten klein halten. Einzelheiten in [WORLD_AND_DIMENSION_ARCHITECTURE.md](../WORLD_AND_DIMENSION_ARCHITECTURE.md).
