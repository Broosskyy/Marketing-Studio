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

## Paket 2 · V1.10 Foundation (Teil 1) · 2026-12-15

### Änderungen
| Bereich | Änderung | Datei(en) |
|---|---|---|
| **Spielstand-Sicherheit** | Vorher wurde ein Spielstand mit anderer Versionsnummer als 1 verworfen und beim nächsten Speichern durch einen leeren ersetzt. Jetzt: `SAVE_VERSION` + `migrate()` (schrittweise, unbekannte Felder bleiben erhalten, Lücken werden abgelehnt statt geraten). Ein Spielstand einer **neueren** Version wird nie überschrieben, sondern vorher nach `progress.future.json` kopiert. Version bleibt 1, damit ältere installierte Builds nichts falsch lesen. | `core/progress_store.gd` |
| **Fairer Shop** | Münz- und XP-Pakete entfernt. Vorschau nur mit Kosmetik (Gründerpaket, Chrom-Skin, Neon-Explosionen). Werbehinweis: Videos nur nach der Runde. | `core/hero_progress.gd`, `main.gd`, `ui/localization.gd` |
| **main.gd aufgeteilt** | 3243 Zeilen → 5 Schichten über eine Vererbungskette: `game/game_base.gd` (Zustand, Helfer), `game/classic_board.gd` (Classic-Brett), `game/meta_ui.gd` (Held, Inventar, Schmiede, Shop, Pass, Belohnungen, Karriere), `game/modes.gd` (World Eater, Rush, Werkstatt), `main.gd` (Start, Menü, Spielschleife). Die Zuordnung wurde aus dem Aufrufgraphen berechnet. 19 zentrale Funktionen haben Platzhalter in der Basis. Geprüft: Keine einzige Codezeile ging verloren, hinzu kamen nur Kopfzeilen und Platzhalter. | `game/*.gd`, `main.gd` |
| **Tagesaufgaben** | Daily Rush und Daily Endless unter einem Menüpunkt „Tagesaufgaben“ mit Anzeige „N offen“ | `main.gd` |

### Testergebnisse
| Suite | Ergebnis |
|---|---|
| Godot `tests/gameplay_checks.gd` | **910 PASS, 0 FAIL** (+10: Shop nur Kosmetik, Migration in Reihenfolge, Migrationslücke abgelehnt, aktueller Stand unverändert, neuere Version nicht falsch gelesen und gesichert, 4 × Tagesaufgaben) |
| Screenshots | Menü, Shop-Vorschau und Tagesaufgaben-Dialog nach der Aufteilung geprüft |

### Bekannt / nächster Schritt
- Dialoge nutzen die volle Höhe auch bei wenig Inhalt → Dialog-Redesign in V1.20.
- `game/meta_ui.gd` ist mit 1293 Zeilen noch die größte Schicht. Weiter zerlegen, wenn Helden und Ausrüstung in V1.40 umgebaut werden.
