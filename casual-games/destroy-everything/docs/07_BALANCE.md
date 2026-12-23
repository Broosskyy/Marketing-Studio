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

## Ganze Laufbahn: Stufen, die fordern (23.12., Paket 96)
Werkzeug: `tools/career_bot.gd`. Der Bot spielt einen neuen Spielstand Lauf für Lauf und gibt die Beute aus (Belohnungen, Truhen, Ausrüstung, Werkstatt, Talente, Sockel). Er schaut alle 0,3 s, handelt nach dem vorigen Blick und übersieht Gefahren mit Wahrscheinlichkeit 1 − Skill. Nur Arena-Stufen, keine anderen Modi, keine Wiederbelebung. „Minuten" = Laufzeit plus 20 s Menü je Lauf.

`godot --headless --path . --script res://tools/career_bot.gd -- LÄUFE SKILL SEED LÄUFE_PRO_TAG [matrix]` mit leerem `user://`. `TUNE=Treffer,Leben,Nachschub` probiert andere Zuschläge je Stufe aus, `STAGES=1,5,9` wählt die Spalten der Matrix.

**Vorher:** 900 von 900 Läufen gewonnen (Skill 0,5 / 0,7 / 0,9). Alle 60 Stufen fielen beim ersten Versuch in rund 80 Minuten, der Pass war nach 13 Läufen voll. Höhere Stufen gaben den Gegnern nur mehr Leben, getroffen wurde man gleich stark. Stärker werden hatte also keine Wirkung auf den Erfolg.

**Neu:** 20 Stufen je Arena. Bis Stufe 20 steigen Gegnerleben auf ×4,0, erlittener Schaden auf ×2,15 und die Gegnerzahl auf ×1,4 (`core/arena_levels.gd`). Ab Stufe 3 hat jede Stufe eine Regel (Pulverfass, Gewitterzellen, Giganten, Raserei, Elitejagd, Meteorregen, Turbo). Werkstatt-Linie Panzerung: bis −25 % Schaden. Bosskerne steigen mit der Stufe (1 bis 4).

Siegquote nach Kampfkraft und Stufe (Skill 0,6, 16 Läufe je Feld, Einzelwerte schwanken deutlich):

| Kampfkraft | St. 1 | 3 | 5 | 7 | 9 | 11 | 14 | 17 | 20 |
|---|---|---|---|---|---|---|---|---|---|
| 824 | 100 % | 56 % | 50 % | 44 % | 0 % | 25 % | 6 % | 0 % | 0 % |
| 1416 | 100 % | 100 % | 69 % | 56 % | 50 % | 44 % | 19 % | 0 % | 6 % |
| 2005 | 100 % | 100 % | 100 % | 69 % | 44 % | 56 % | 50 % | 25 % | 13 % |
| 2664 | 100 % | 100 % | 100 % | 88 % | 63 % | 88 % | 44 % | 38 % | 25 % |
| 3108 | 100 % | 100 % | 100 % | 100 % | 94 % | 81 % | 69 % | 38 % | 31 % |
| 3369 | 100 % | 100 % | 100 % | 100 % | 81 % | 94 % | 75 % | 56 % | 50 % |

Daraus stammt die empfohlene Kampfkraft vor dem Start (`ArenaLevels.POWER`, gerundet, nichts wird dadurch gesperrt).

Verlauf (Skill 0,6 / 0,4): Siegquote meist 60–90 %, im letzten Drittel 30–60 %, einzelne Zehnerblöcke auch bei 10 %. 30 Stufen nach Lauf 39 / 43, 60 nach 77 / 86, 90 nach 113 / 147, alle 120 nach 182 / 217. Pass voll nach 43 / 45 Läufen (bei 6 Läufen am Tag gut eine Woche), danach je 150 Pass-EP eine Bonustruhe.

Bis zum allerersten Sieg tun Treffer 35 % weniger weh: Der erste Lauf ohne jede Verbesserung gelang dem Bot vorher nur in 69 % der Fälle, jetzt in 16 von 16.

**Offen:** Der Bot ist kein Mensch. Nach den ersten Testern prüfen: Wo hören sie auf? Verlieren sie eine Stufe mehr als drei Mal am Stück? Stellschrauben sind `THREAT_TOP`, `HURT_TOP`, `SPAWN_TOP`.

## Herausforderungen mit Stufen, zäherer Wochenboss (23.12., Paket 97)
`career_bot.gd -- LÄUFE SKILL SEED LÄUFE_PRO_TAG modes`, dazu `MODES=dungeon,hunt` und `STAGES=1,4,7,10`. Der Bot spielt die Laufbahn und probiert zwischendurch jeden Modus 12 Mal aus.

**Vorher:** Abenteuer, Dungeon, Großexpedition, Bossjagd, Überleben, Verteidigung und Wochenboss gewann der Bot schon mit Kampfkraft 500 in 92 bis 100 % der Fälle. Danach gab es dort nichts mehr zu erreichen.

**Neu:** je 10 Stufen, Stufe 1 spielt sich wie bisher. Bis Stufe 10 steigen Gegnerleben (×3,3 bis ×4,6), Schaden (×1,75 bis ×2,4) und teils die Gegnerzahl (`MODE_THREAT`, `MODE_HURT`, `MODE_SPAWN` in `core/arena_levels.gd`). Belohnung +15 % je Stufe. Endlos, Endlose Verteidigung, Duell und Wochenboss haben keine Stufen, dort zählt der Rekord.

Siegquote (Skill 0,6, 12 Läufe je Feld, Einzelwerte schwanken stark):

| Modus | Kampfkraft | St. 1 | 4 | 7 | 10 |
|---|---|---|---|---|---|
| Abenteuer | 1541 / 2356 / 3016 | 100 / 100 / 100 % | 100 / 92 / 100 % | 0 / 42 / 100 % | 8 / 17 / 33 % |
| Dungeon | 1541 / 2356 / 3016 | 100 / 100 / 100 % | 100 / 100 / 100 % | 42 / 100 / 100 % | 0 / 33 / 50 % |
| Großexpedition | 1346 / 2223 / 3152 | 100 / 100 / 100 % | 25 / 100 / 100 % | 0 / 50 / 67 % | 0 / 8 / 42 % |
| Bossjagd | 1346 / 2223 / 3152 | 100 / 100 / 100 % | 42 / 100 / 100 % | 8 / 17 / 42 % | 0 / 0 / 50 % |
| Überleben | 1320 / 2173 / 3002 | 100 / 100 / 100 % | 42 / 100 / 100 % | 8 / 50 / 100 % | 0 / 8 / 17 % |
| Verteidigung | 1320 / 2173 / 3002 | 92 / 92 / 100 % | 42 / 67 / 92 % | 17 / 75 / 50 % | 0 / 25 / 17 % |

**Wochenboss:** 20-faches statt 5-faches Bossleben. Mit Kampfkraft 500 bis 700 schafft der Bot rund 70 % des Bosses (Belohnung 1 und 2) und besiegt ihn in 25 bis 42 % der Fälle, mit rund 3000 in 75 bis 83 %. An die Online-Ausgabe werden weiter höchstens 50 000 Punkte gemeldet.

## Meisterstufen und Meisterkern (23.12., Paket 98)
**Vorher:** Werkstatt voll nach rund 70 Läufen, alle 120 Stufen nach rund 220. Danach gab es nichts mehr zu erreichen. Über eine Million Münzen blieben liegen, denn der einzige Abnehmer war der Umweg über Schrott in die Kernsockel (über 10 Mio. Münzen für rund 28 % mehr Grundschaden).

**Neu**
- **Meisterstufen:** Nach Stufe 20 geht jede Arena bis Meister 100 weiter. Immer zwei verschiedene Regeln. Je Stufe +4 % Gegnerleben und +2 % erlittener Schaden (auf die Werte von Stufe 20), +6 % Münzen, alle vier Stufen ein Bosskern mehr. Empfohlene Kampfkraft +50 je Stufe.
- **Meisterkern:** Öffnet, wenn alle fünf Werkstatt-Linien voll sind. 100 Stufen, je +1,5 % Schaden, Treffer durch 1,01 geteilt. Preis 50 000 + 5 000 × Stufe Münzen und 4 + Stufe/10 Bosskerne.

Siegquote nach Kernstufe und Arena-Stufe (Skill 0,55, 18 Läufe je Feld, ein Spielstand nach 230 Läufen):

| Kern | Kampfkraft | St. 20 | Meister 5 | 10 | 20 | 40 | 60 |
|---|---|---|---|---|---|---|---|
| 0 | 3617 | 50 % | 39 % | 28 % | 11 % | 0 % | 0 % |
| 20 | 3917 | 67 % | 61 % | 33 % | 22 % | 6 % | 0 % |
| 50 | 4367 | 100 % | 100 % | 100 % | 44 % | 6 % | 0 % |
| 100 | 5117 | 100 % | 100 % | 100 % | 94 % | 50 % | 6 % |

Verlauf über 410 Läufe (Skill 0,6 / 0,45, 6 Läufe am Tag, gut 9 Stunden Spielzeit): Kern 33 / 31 nach Lauf 210, 65 / 61 nach Lauf 410. Siegquote anfangs meist 60–80 %, gegen Ende 30–70 %. Münzen und Bosskerne werden laufend ausgegeben.

Zwei Fehlversuche, damit sie niemand wiederholt: Ein billiger Kern (30 000 + 3 000 × Stufe) machte das letzte Drittel zu leicht (80–100 % Siege). Ein hoher Kernpreis (4 + Stufe/5) ließ schwächere Spieler festfahren: keine Siege, keine Bosskerne, 4 Mio. Münzen ohne Nutzen.

Der Bot spielt nach drei Niederlagen in Folge eine leichtere, schon gewonnene Stufe. `career_bot.gd … masters` mit `CORES=0,50 STAGES=20,30` misst einzelne Felder, `KEEP=datei` / `FROM=datei` teilt lange Laufbahnen auf.

## Belohnungen außerhalb der Läufe wachsen mit (23.12., Paket 99)
**Vorher:** Ein Sieg auf Stufe 1 bringt rund 10 000 Münzen, auf Stufe 20 rund 33 000, dazu kommt der Scanner-Bonus. Alle drei Tagesaufgaben zusammen brachten immer 1 050. Es waren außerdem jeden Tag dieselben drei.

**Neu:** Faktor = Münzfaktor der höchsten gewonnenen Arena-Stufe (`ArenaLevels.growth`): 1,0 am Anfang, 3,28 bei Stufe 20, 4,48 bei Meister 20. Er gilt für Tagesaufgaben (Grundwert 1 000 / 2 000 / 1 500), Wochenaufgaben, Wochenbonus, Event-Stufen und die Münzen im Login-Kalender. Kristalle, Schrott, Kisten und Kerne wachsen nicht mit.

Gemessen je Lauf (Bot, 63 Läufe): rund 100 zerstörte Objekte, 40 Gegner (später 60–80), 1–3 Elitegegner, Kette 6–12, fast immer ein Tresor. Daran sind die Ziele ausgerichtet: die leichte Aufgabe braucht einen bis zwei Läufe, die Stufen-Aufgabe drei bis vier Siege. Ob Menschen die Ketten so oft schaffen wie der Bot, muss die Beta zeigen.

Laufbahn mit 6 Läufen am Tag (Skill 0,45 / 0,6): Werkstatt voll nach Lauf 68 / 56 (vorher 81–85), Siegquote weiter 60–90 % in den ersten 80 Läufen. Ab Lauf 210 über 60 Läufe: Kern 36 → 44, Siegquote meist 60–80 %, im letzten Zehnerblock 20 %.

## Ausrüstung: seltener ist immer besser (23.12., Paket 100)
**Vorher:** Ein neues legendäres Teil hatte +20, ein ausgebautes episches +37, ein neues mythisches +35 gegen +56. Im Probespiel trug der Bot deshalb nach 450 Läufen und 527 Truhen noch ein episches Amulett, das legendäre und zwei mythische Teile lagen ungenutzt im Inventar. 909 Kristalle waren übrig (der Bot tauschte sie allerdings auch nicht gegen Schrott).

**Neu**
- Ein selteneres Teil startet auf der Stufe, mit der es alle darunter schlägt (`Hero.carried_rank`). Geschenkte Stufen bringen beim Zerlegen keinen Schrott, sonst ließe sich damit Schrott drucken.
- Ein doppelter Fund hebt das Teil um eine Stufe. Ist es voll, zahlt die Truhe 5 statt 2 Schrott und 500 statt 100 Münzen je Seltenheitsstufe.
- Schutz (25 %) und Münzbonus (60 %) der Ausrüstung hatten eine harte Grenze. Darüber waren mythische Rüstung, mythisches Amulett und die letzten Sockelstufen wirkungslos. Jetzt zählt jeder Punkt über der Marke zu 40 %. Höchstwerte: rund 30 % Schutz, 88 % Münzen.
- Ungerade Sockelstufen zählten bisher gar nicht, jetzt +0,5 je Stufe.

Messung (6 Läufe am Tag, Skill 0,45 / 0,6): Kampfkraft nach 80 Läufen 3205 / 3211 (vorher 2895 / 2951). Siegquote über die ersten 80 Läufe im Schnitt 80 / 75 % (vorher 71 / 76 %). Erstes mythisches Teil nach Lauf 47 / 66. Ab Lauf 210 weiter 60–80 %. Der Bot tauscht jetzt überschüssige Kristalle gegen Schrott.

## Trophäen und Pass-Runden (23.12., Paket 101)
**Trophäen:** 30 Trophäen × 6 Stufen × 0,2 % = höchstens +36 % Schaden. Die Ziele richten sich danach, wie oft etwas in einem Lauf vorkommt (Objekte 50 … 35 000, häufige Gegner 20 … 10 000, Bosse 1 … 250). Münzen je Stufe: 500 bis 16 000, verdoppelt sich.

Gemessen (Bot): 71–75 Stufen nach 80–85 Läufen (gut +14 % Schaden), die ersten 19 schon nach 10 Läufen. Es steigt also fast in jedem Lauf etwas auf, später seltener.

**Pass-Runden:** Eine Runde sind 20 Truhen à 150 Pass-EP = 3 000 Pass-EP, bei rund 58 Pass-EP je Lauf etwa 52 Läufe. Stufe 30 war nach Lauf 43 erreicht, nach 85 Läufen standen 2465 / 2325 Punkte der ersten Runde. Die erste Runde endet damit hochgerechnet um Lauf 95, die vierte um Lauf 250.

**Kristalle:** Der Kristall-Satz kostet zusammen 710. Kristalle lassen sich weiter gegen Schrott tauschen und in der Schmiede ausgeben, der Satz ist ein Ziel für Spieler, die lieber sparen.

Vier Laufbahnen (Skill 0,45 einmal, 0,6 dreimal): Siegquote über die ersten 80 Läufe 76 / 83 / 80 / 76 % (Paket 100: 80 / 75 % bei Skill 0,45 / 0,6), Kampfkraft nach 80 Läufen 3180 / 3295 / 3239 / 3270 (vorher 3205 / 3211). Die Unterschiede liegen im Bereich der Streuung, leichter ist das Spiel dadurch nicht spürbar geworden. Ab Lauf 210 über 60 Läufe im Schnitt 73 %, Kern 45. Alle Werte stammen vom Bot, nicht von Menschen.
