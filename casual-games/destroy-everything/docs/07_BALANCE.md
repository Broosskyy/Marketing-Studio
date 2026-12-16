# Balance – World Eater (Stand 16.12.2026)

Werkzeug: `tools/balance_bot.gd` (headless, `godot --headless --path . --script res://tools/balance_bot.gd`).
Der Bot spielt mit einfacher Heuristik: frisst erreichbare Objekte, weicht Bossen, Schüssen, Telegraphen und aktiven Schloten aus, nutzt Puls/Overdrive, wählt Upgrades zufällig. **Ohne Ausrüstung, Heldenstufe oder Werkstatt** – echte Spieler mit Fortschritt sind stärker.
„Skill" = Anteil der Schritte, in denen der Bot seiner Heuristik folgt (Rest: zufällige Richtung). 24 Läufe pro Zelle.

## Gefundene Probleme und Änderungen
1. **Frost (Region 3) startete auf einem Schlot.** Spieler-Startpunkt = Kartenmitte = Schlot-Mitte. Folge: nur 20–54 % Siege im Standard. Der 5. Schlot liegt jetzt bei (820, 1060). Test: „Frost run never starts on top of a vent".
2. **Bosskämpfe dauerten nur ~3 s** (Median, alle Regionen). Schaden auf den Boss: 50 % Auto-Angriff, 43 % Zusatzwaffen, 8 % Puls. Die Boss-LP stammten aus der Zeit vor Fusionen/Zusatzwaffen. Neu: `BOSS_VITALITY = 5.0` (Regionen, Survival, Boss-Jagd) → Kämpfe 10–15 s, fast jeder Sieg erreicht Phase 3, Standard bleibt ~95 % Sieg.
3. **Experte war wirkungslos:** 100 % Siege mit ~70 LP Rest. Neu: `DANGER_HURT = [1.15, 1.25, 1.4]` – erlittener Schaden auf Experte/Hardcore/Albtraum (nach der Boss-Anpassung neu kalibriert). Steht im Schalter- bzw. Gefahrentext.
4. **Boss-Jagd / Große Expedition:** Bosse späterer Stufen werden zäher (`HUNT_THREAT = [1.0, 1.3, 1.6, 1.9, 2.2]`, Große Expedition +10 % je Stufe). Ergebnis: ~11 s pro Boss auf jeder Jagd-Stufe statt immer kürzer.

## Ergebnis nach Änderungen (Siegquote über R0–R4)
| Stufe | ohne Ausrüstung, Skill 0.70 / 0.95 | Mittelspiel-Ausrüstung (`BOT_GEAR=1`), 0.70 / 0.95 |
|---|---|---|
| Standard | 95–100 % / 91–100 % | – |
| Experte | 87–95 % / 70–91 % | 87–100 % / 87–100 % |
| Hardcore | 37–58 % / 20–50 % | 29–75 % / 37–58 % |
| Albtraum | 8–33 % / 12–20 % | 33–66 % / 8–37 % |

Mehrarena-Modi (Skill 0.95, 20 Läufe): Abenteuer 14/20, Große Expedition 19/20, Boss-Jagd 20/20, Endlos Ø 6,7 Sektoren, Survival 3/20 Siege (Ø 1,6 von 3 Bossen).

Bewertung: Standard bleibt zugänglich (Casual-Kern). Gefahrenstufen bilden eine klare Kurve, und Ausrüstung macht einen spürbaren Unterschied – Fortschritt lohnt sich. Survival ist für den Bot am härtesten (er weicht Wellen schlecht aus); Daten aus der Beta abwarten, bevor dort geändert wird. Boss-Jagd ist eher eine Schau-Herausforderung als eine Hürde. Feintuning nach der Beta mit echten Spielerdaten, nicht nach dem Bot allein.
