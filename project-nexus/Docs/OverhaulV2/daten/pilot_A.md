# Pilot A: Können völlig verschiedene Wesen auf einer Grundlage laufen?

**Frage:** Trägt eine gemeinsame Architektur Wesen ohne Kopf, ohne Hände, ohne Skelett und in Daumengröße, ohne Sonderfälle im Code?

**Aufbau:** Atelier → Reiter „Effekte“ → „Pilot: sechs Wesen“, oder Startoption `-nexus-pilot a`. Sechs Wesen (Arbeitstitel) stehen auf demselben Feld und sind alle dieselbe Klasse `PilotBody` mit einem anderen `BodyPlan`. Prüfung: `run.py <baum> play pilota`.

| Wesen | Art | Größe, Masse | Tempo | Plätze | Dreiecke | Bewegung | Antwort auf einen Treffer |
|---|---|---|---|---|---|---|---|
| Juno | Mensch | 1,8 m, 62 kg | 5,2 m/s | 11 | 205 280 | vorhandene Clips | vorhandener Treffer-Clip, im Standbild kaum zu sehen |
| Tessel | geometrisch, ohne Kopf und Hände | 2,1 m, 260 kg | 4,6 m/s | 7 | 5 486 | rollt schwebend über seine Kanten | verliert Teile und setzt sich neu zusammen |
| Murmur | Schwarm aus Papieren | 1,9 m, 9 kg | 6,2 m/s | 2 | 3 360 | fliegt als Strom | reißt auf, biegt sich weg |
| Rill | flüssig | 1,7 m, 190 kg | 5,4 m/s | 4 | 16 740 | fließt, wird unter Hindernissen flach | Delle, Tropfen |
| Thimble | winzig | 0,3 m, 0,6 kg | 2,1 m/s | 6 | 28 036 | trippelt | überschlägt sich |
| Sedge | Pflanze, vier Beine | 2,5 m, 210 kg | 5,7 m/s | 7 | 23 740 | setzt jeden Fuß einzeln | Laternen schwingen, Splitter fliegen |

**Ergebnis (24.12.2026, 36 von 36 Prüfungen):**

- Jedes Wesen erreicht genau das Tempo seines Plans, springt und wird getroffen.
- Hindernisse, niemandem gesagt wie: Tor mit 55 cm Höhe, Mauer mit 3 m, Graben.

| | Tor | Mauer | Graben | Weg |
|---|---|---|---|---|
| Juno | 1,7 s | 3,5 s | 5,0 s | klettert |
| Murmur | 1,0 s | 2,0 s | 3,4 s | fliegt |
| Rill | 1,7 s | 2,8 s | 3,5 s | flach hindurch, klettert |
| Thimble | 2,5 s | 7,6 s | 12,2 s | aufrecht hindurch, klettert |
| Sedge | 1,6 s | 2,7 s | 3,7 s | klettert |
| Tessel | nein | nein | nein | passt nicht hindurch, kann nicht klettern |

- Jedes Wesen trifft mit seiner eigenen Fähigkeit über dieselbe Schnittstelle: 57 bis 121 Schaden.
- Die eigene Figur füllt bei allen 47 bis 49 % der Bildhöhe, auch bei 30 cm (Nahebene der Kamera dann 2 cm).

![Die sechs Wesen](../bilder/pilot_A_wesen.jpg)
![Oben Bewegung, Mitte Treffer, unten eigene Fähigkeit](../bilder/pilot_A_bewegung.jpg)

**Grenzen:**

- Juno klettert, hat dafür aber keinen Bewegungsablauf. Es sieht nach Hochgleiten aus.
- Tessel braucht für Hindernisse eine eigene Antwort, zum Beispiel sich zerlegen.
- Murmur ist während seiner Fähigkeit beim Ziel und für einen Moment als Figur nicht zu sehen.
- Rill ist durchsichtig mit einem eigenen Shader (Strahlmarsch). Kosten auf Android und im Browser sind **nicht gemessen**.

**Was es nicht beweist:** dass diese Wesen im normalen Spiel laufen. Waffen, Missionen, Fahrzeuge, Speicherstand und Netz sind nicht angeschlossen. Bildzeiten entstanden bei 60 Bildern je Sekunde Begrenzung, neben anderen Aufgaben des Rechners: Median 16,7 ms, Hauptthread 8,3 ms, Grafikkarte 3,4 ms (RTX 5060, Ultra).
