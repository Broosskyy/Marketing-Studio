# Balance – World Eater (Stand 16.12.2026)

Werkzeug: `tools/balance_bot.gd` (headless, `godot --headless --path . --script res://tools/balance_bot.gd`).
Der Bot spielt mit einfacher Heuristik: frisst erreichbare Objekte, weicht Bossen, Schüssen, Telegraphen und aktiven Schloten aus, nutzt Puls/Overdrive, wählt Upgrades zufällig. **Ohne Ausrüstung, Heldenstufe oder Werkstatt** – echte Spieler mit Fortschritt sind stärker.
„Skill" = Anteil der Schritte, in denen der Bot seiner Heuristik folgt (Rest: zufällige Richtung). 24 Läufe pro Zelle.

## Gefundene Probleme und Änderungen
1. **Frost (Region 3) startete auf einem Schlot.** Spieler-Startpunkt = Kartenmitte = Schlot-Mitte. Folge: nur 20–54 % Siege im Standard. Der 5. Schlot liegt jetzt bei (820, 1060). Test: „Frost run never starts on top of a vent".
2. **Experte war wirkungslos:** 100 % Siege mit ~70 LP Rest. Neu: `DANGER_HURT = [1.3, 1.45, 1.65]` – erlittener Schaden auf Experte/Hardcore/Albtraum. Steht jetzt auch im Schalter- bzw. Gefahrentext.

## Ergebnis nach Änderungen (Siegquote, R0–R4)
| Stufe | Skill 0.70 | Skill 0.95 |
|---|---|---|
| Standard | 100 % überall | 100 % überall |
| Experte | 95–100 % (≈25 % mit Wiederbelebung) | 87–100 % |
| Hardcore | 66–91 % | 50–75 % |
| Albtraum | 50–83 % | 29–58 % |

Bewertung: Standard bleibt bewusst zugänglich (Casual-Kern). Die Gefahrenstufen bilden jetzt eine klare Kurve. Frost ist weiterhin die härteste Region auf Albtraum – gewollt, weil sie spät freigeschaltet wird. Feintuning nach der Beta mit echten Spielerdaten, nicht nach dem Bot allein.
