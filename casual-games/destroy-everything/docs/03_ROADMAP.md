# 03 · Roadmap V1.10 → V2.00

Reihenfolge nach technischen Abhängigkeiten. Jedes Paket endet mit grünen Tests, dokumentierten Ergebnissen und einem spielbaren Stand. Veröffentlichung nur auf deine Anweisung.

| Version | Paket | Inhalt | Abhängig von | Grafikwellen |
|---|---|---|---|---|
| **V1.10** 🟡 | Foundation & Consolidation | ✅ main.gd aufgeteilt, ✅ Spielstand-Migration, ✅ Asset-Pipeline + Manifest, ✅ Shop nur Kosmetik, ✅ Tagesaufgaben zusammengelegt, ✅ Deploy manuell. Ursprünglich: `main.gd` in Module aufteilen (Menü, Dialoge, Classic, Shop, Pass); Speicherstand-Migrationsgerüst mit Versionsnummern; Asset-Manifest und Lader mit Fallback; Asset-Pipeline (Blätter schneiden, prüfen, einsortieren); Shop-Katalog auf Kosmetik umstellen; „Tägliche Herausforderungen“ zusammenfassen; Deploy-Trigger manuell (erledigt) | – | – |
| **V1.20** | Visual & Interface | Welle 1 + 2 integrieren (Mech, Bosse, Gegner, UI-Icons); Ergebnisbildschirm, Pause-Menü, Ladebildschirm, Modusauswahl als Karten; Musik und Soundpaket | V1.10 (Manifest) | W1, W2 |
| **V1.30** 🟡 | World Eater Expansion | ✅ Materialien, ✅ Kettenreaktionen, ✅ Zufallsherausforderungen (Blitz); ✅ Adventure mit Weltkarte (ersetzt Expedition); ✅ Hardcore; ✅ Boss Hunt; ✅ Nightmare | V1.20 | W3 |
| **V1.40** 🟡 | Hero, RPG & Farming | ✅ 7 Helden mit Level/Sternen/Fähigkeiten (12 + Evolution offen); 6 Ausrüstungsslots mit Migration; ✅ Sockel (Kernsockel), ✅ Zerlegen, Baupläne; Heldensplitter, ✅ Bossmaterial; Farming-Modus; ✅ Pity-System | V1.30 | W4, W5 |
| **V1.50** | Online Foundation | ✅ WebSocket-Server; ✅ Cloud-Spielstand; ✅ Account-Wiederherstellung; ✅ Rate-Limits; ✅ Server-Paket (Paket 106); ✅ vier Arena-Schauplätze und Zeichen (Paket 107); Hosting (Freigabe nötig); ✅ Lasttest (lokal) | V1.10 | W6 (Ranglisten-UI) |
| **V1.60** | Competitive Multiplayer | Ranked World Eater (Seed + Eingabeprotokoll, Server-Nachsimulation); ✅ FFA/TDM über WebSocket; Domination; Saisons, Titel | V1.50 | W6 |
| **V1.70** | Guilds, Co-op & Raids | Koop-World-Eater; Gildenlevel, Gildenmissionen, Gildenboss, Guild Wars; Dungeons; Raid-Prototyp | V1.60 | W7 |
| **V1.80** | Factory, Research & Idle | Basis mit 8 Gebäuden; Forschung; Classic als Factory; Heldenexpeditionen; Energiekerne | V1.40 | W8 |
| **V1.90** | Content & Endgame | Welten 6–8 (Cyber City, Mondkolonie, Alienwelt); 30 Helden; Erfolgssystem (300); Sandbox; Events | V1.80 | W9, W10 |
| **V2.00** | Public Release | Store-Auftritt, AdMob/Käufe (Freigabe), Datenschutz, Altersfreigabe, Soft Launch Android, danach iOS und Web-Portale | alle | W11 |

## Zielwerte (Orientierung, Qualität vor Menge)

| | Heute | V2.00 | danach |
|---|---|---|---|
| Welten | 5 (WE) + 8 (Classic) | 8 vereinheitlicht | 10–15 |
| Helden | 1 (+7 Kits) | 30 | 50 |
| Zerstörbare Objekte | ~60 | 200 | |
| Ausrüstungsteile | 15 | 150 | |
| Bosse | 5 (WE) + Classic-Bosse | 15 | 30+ |
| Gegnertypen | 6 | 30 | 50+ |
| Talente | 3 × 5 | 100 | |
| Modi/Varianten | 16 (teils doppelt) | 13 | 16 |
| Erfolge | Medaillen | 300 | |
| Kosmetik | 4 Farben | 60 | 100+ |

## Nächste große Pakete (Empfehlung)

1. **V1.10 jetzt starten.** Ohne Modularisierung und Asset-Manifest wird jedes weitere Paket teurer. Die Asset-Pipeline ist in diesem Paket schon vorbereitet (`tools/asset_pipeline.py`).
2. **Parallel: Grafikwelle 1 mit ChatGPT erzeugen** (Prompts in `docs/assets/WELLE_01.md`). Wenn sie fertig ist, integriere ich sie in V1.20.
3. **V1.30 vor V1.40:** Erst muss sich die Runde großartig anfühlen (Materialien, Ketten, Adventure), dann lohnt sich das Farming-Metasystem.
4. **Online (V1.50) erst, wenn du einen Anbieter freigibst.** Bis dahin bleibt Daily Endless lokal.
