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

## Nachtrag: Survival und Endlos (Bot 2)
- Der Bot weicht jetzt auch Mörser-Zielzonen und Projektilen seitlich aus (wie ein Mensch, der die Warnungen sieht). **Survival** gewinnt er damit in 9–12 von 20 Läufen statt 3–5 – Survival war fair, der alte Bot hat nur die Warnungen ignoriert. Keine Spieländerung.
- **Endlos, Sektor 5:** 8 von 20 Läufen endeten genau dort. Ursache: Schlote und Reparaturstationen lagen auf festen Koordinaten, während Endlos-Karten mitwachsen – in Sektor 5 (Magma, 1,48×) startete man direkt auf einem Schlot. Jetzt werden Schlote, Stationen und Wahrzeichen mit der Karte skaliert, und jeder Schlot hält Abstand zum Startpunkt (`SPAWN_CLEARANCE`). Danach: 1 statt 8 Tode in Sektor 5, Median ~14 Sektoren.
- Endlos-Bosse haben jetzt dieselbe Basis-LP in jeder Region (`ENDLESS_BOSS_BASE = 1400`), damit die Reihenfolge der Regionen keine Sprünge erzeugt.

## Nachtrag: Belohnungen bei Niederlage (UI-Soak, 3 Durchgänge)
- **Problem:** Münzen = min(Deckel, Punkte). In Expeditionen liegt die Punktzahl schnell über dem Deckel, daher brachte ein Tod in der **ersten** Abenteuer-Arena 30 000 Münzen – dreimal so viel wie ein Regionssieg (10 000). Große Expedition: 50 000, Boss-Jagd: 30 000, Endlos ohne Sektor: 20 000.
- **Neu:** Bei Niederlage oder Extraktion wächst der Deckel mit dem Fortschritt: `lerp(10 000, voller Deckel, geschaffte Arenen / Länge)`, ebenso für EP (350 → voller EP-Deckel). Nur ein vollständiger Sieg zahlt den vollen Deckel. Endlos startet bei 10 000 + 12 000 je Sektor (vorher 20 000 + 12 000).
- Beispiele: Große Expedition, Tod nach 3/5 → 34 000 statt 50 000. Abenteuer, Tod in Arena 1 → 10 000 statt 30 000. Siege unverändert.
- Tests: „first-arena expedition loss pays no more than a region win", „expedition loss after half the arenas pays half way to the cap", „finished expedition pays the full cap".
- **Survival** genauso: Niederlage zahlt `lerp(10 000, 40 000, besiegte Bosse / 3)` Münzen (EP 350 → 1 200). Vorher brachte ein Tod nach einem Boss bereits ~40 000. Test: „survival loss after one boss pays a third of the way to the cap".
- Zwischen den Arenen zeigt der Nachschub-Bildschirm jetzt den exakten Münzwert einer Extraktion („Jetzt extrahieren: 26 000 Münzen"); Vorschau und Auszahlung nutzen dieselbe Funktion `coin_payout()`.

## Fortschrittstempo (Kostensumme aus dem Code, Stand 16.12.)
| Senke | Münzen | Schrott | Kerne |
|---|---|---|---|
| Werkstatt 4 × Stufe 10 (`1500·1,6^L`) | 1,09 Mio | – | – |
| Ausrüstung 3 Slots × 5 Seltenheiten × Rang 10 | 3,21 Mio | 4 050 | – |
| Mythisch herstellen 3 × | 75 000 | 360 | 18 |
| Sockel 3 × Stufe 50 (Endspiel) | 15,3 Mio | 59 625 | 1 014 |

Einnahmen: Region ~10–12 k Münzen + ~11 Schrott (8 + Truhen-Duplikate), Expedition 30–50 k + 20–40.
- Nach 10 Runden (~100 k) sind alle vier Werkstatt-Linien auf Stufe 5 erreichbar → spürbarer Fortschritt in der ersten Stunde.
- Ausrüstung komplett: allein über Runden-Schrott ~370 Regionsrunden; fehlender Schrott lässt sich im Laden gegen verdiente Münzen tauschen (18 000 → 60, also 300 Münzen je Schrott), Münzen bleiben damit die eigentliche Grenze.
- Sockel bis 50 sind bewusst eine lange Endspiel-Senke; Sockel 10 auf allen drei Slots kosten ~2 900 Schrott (~100 Expeditionen).
- Material-Tausch nur gegen verdiente Münzen; Bosskerne nur durch Bosssiege. Kein Echtgeld-Kauf beschleunigt Fortschritt (kein Pay-to-win). Nach der Beta mit echten Spielzeiten nachjustieren.
- **Sieg muss sich lohnen (UI-Soak, 2 Durchgänge):** In Einzelregionen zahlte eine Niederlage gleich viel wie ein Sieg (beide 10 000, da die Punkte fast immer darüber liegen). Neu: jede Niederlage startet bei `LOSS_COIN_BASE = 7 500` und wächst mit dem Fortschritt (Expeditionen: Arenen, Survival: Bosse); nur ein Sieg zahlt den vollen Deckel. Siege unverändert. Test: „A won region pays more coins than a lost one".

## Leistung tiefer Endlos-Sektoren (16.12.)
Gemessen unter xvfb mit Software-Rendering (llvmpipe), 540×1170, ohne VSync, 300 Frames: Sektor 0 (64 Objekte) 29,9 ms/Frame, Sektor 14 (Karte 2,44×, 93 Objekte) 31,5 ms/Frame → +5 %. Die Kosten wachsen also kaum mit der Tiefe (Zeichnen nur des sichtbaren Ausschnitts). Absolute Werte gelten nicht für echte GPUs; die Gerätemessung folgt in der Beta.

## Skills nach Heldenstufe (22.12., Paket 91)
Bot (`tools/balance_bot.gd`, `BOT_LEVEL=<Stufe>`), ohne Ausrüstung und Werkstatt, je 10 Läufe pro Region und zwei Spielstärken (0,7 / 0,95). Siegquote über alle sechs Regionen, Spanne in Klammern:

| Einstellung | ohne Skills | Stufe 10 | Stufe 20 | Stufe 35 |
|---|---|---|---|---|
| Standard | 100 % | 99 % (90–100) | 99 % (90–100) | 100 % |
| Experte | 97 % (80–100) | 98 % (90–100) | 100 % | 100 % |
| Hardcore | 63 % (40–90) | 63 % (30–90) | 74 % (20–100) | 83 % (70–100) |
| Albtraum | 38 % (10–80) | 48 % (20–70) | 63 % (40–80) | 69 % (40–90) |

Endlos (6 Läufe): im Schnitt Sektor 14,5 ohne Skills, 16,8 mit Stufe 20, 17,4 mit Stufe 50. Skills machen also vor allem die harten Einstellungen erreichbar, ohne sie zu verschenken. Bei 10 Läufen pro Feld schwanken Einzelwerte stark.
