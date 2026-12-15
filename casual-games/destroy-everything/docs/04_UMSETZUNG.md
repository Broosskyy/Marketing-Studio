# 04 · Umsetzungsprotokoll

## Paket 1 (Masterplan V1.10 bis V2.00, erstes Arbeitspaket) · 2026-12-15

### Änderungen
| Bereich | Änderung | Datei(en) |
|---|---|---|
| Veröffentlichungsschutz | Pages-Deploy nur noch per manuellem Start auf `main` (vorher bei jedem Push auf main) | `.github/workflows/casual-games-web.yml` |
| Veröffentlichungsschutz | Vercel-Git-Deployments deaktiviert | `vercel.json` (Repo-Wurzel + Spielordner) |
| Doku | Bestandsaufnahme, Konzept, Roadmap, Asset-Katalog, Wellen, Welle 1 (10 Blätter, 76 Assets, Prompts), Styleguide, Referenzbild | `docs/`, `ASSETS.md` |
| Werkzeug | Asset-Spezifikation als einzige Quelle | `tools/wave_specs.py` |
| Werkzeug | Asset-Pipeline (freistellen, schneiden, prüfen, skalieren, benennen, Manifest, Bericht) | `tools/asset_pipeline.py` |
| Spiel | Manifest-Ebene mit Fallback vor der bisherigen Grafiksuche | `art/asset_manifest.gd`, `ui/world_eater_skin.gd` |
| Projekt | `docs/`, `tools/`, `art/incoming/` per `.gdignore` aus dem Godot-Import und Export ausgeschlossen | `.gdignore` |

Spielinhalte, Balancing und Speicherstände sind unverändert. Das Manifest ist leer, das Spiel sieht also aus wie vorher.

### Testergebnisse
| Suite | Ergebnis |
|---|---|
| Godot `tests/gameplay_checks.gd` | 900 PASS, 0 FAIL (2 neue Manifest-Checks) |
| Pipeline `tools/test_asset_pipeline.py` | 7/7 OK (1,5 s) |
| Server `online/test_server`, `test_arena` | OK |
| End-to-End | Testblatt (Magenta, 4×2) → Pipeline → Godot-Import → Spieler-Sprite im laufenden Spiel ersetzt (Screenshot geprüft), danach zurückgesetzt |

### Offene Punkte, die nur du erledigen kannst
- **Vercel-Dashboard:** Projekt prüfen bzw. Git-Verbindung trennen. `vercel.json` greift erst, wenn es auf dem verbundenen Branch liegt.
- **Repo-Sichtbarkeit:** Das Repo ist öffentlich, laut README unerwünscht. GitHub → Settings → Danger Zone → Private. Achtung: GitHub Pages braucht bei privaten Repos einen kostenpflichtigen Plan.
- **Grafikwelle 1** in ChatGPT erzeugen (Prompts in `docs/assets/WELLE_01.md`).
