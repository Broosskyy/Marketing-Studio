# 01 · Bestandsaufnahme Destroy Everything

Stand: 15.12.2026, `main` nach V1.06 (PR #43) plus Branch `claude/serene-tesla-m4znho` (Daily Endless, Deploy-Sperre, diese Doku).
Grundlage: Quellcode, 43 Remote-Branches, Tests, Online-Server, CI-Workflows, Assets, bisherige Doku (README, MONETIZATION.md, online/README.md, art/world_eater/README.md).

## 1. Branches und ältere Entwicklungsstände

| Branch | Status | Bewertung |
|---|---|---|
| 40 Feature-Branches (v03 … v101, v10-rpg … v23-core, world-eater-v030, mobile-ui) | vollständig in `main` | nichts offen |
| `feature/destroy-everything-v105` | inhaltlich in `main` (Merge b9c9d2b, danach weiterentwickelt) | nichts offen |
| `destroy-everything/v0.24-polish` (10 Commits, 14.12.) | nicht gemergt | **überholt**: Talente, Wochenmissionen, Sets, Boss Rush, Bulk-Upgrades und Circuits sind in späteren Versionen neu und umfangreicher in `main` umgesetzt (z. B. `weekly_sync`, `set_bonuses`, `circuit_reward`). Nicht zusammenführen, sonst entstehen Konflikte mit neueren Ständen. |
| `feature/destroy-everything-v13-polish` (1 Commit) | nicht gemergt | **überholt**: Typkorrektur im Test ist in `main` bereits enthalten (`loot_art_ok: bool`, jetzt 15 statt 12 Bilder). |

**Ergebnis:** Kein älterer Stand muss noch zusammengeführt werden. Empfehlung: Die 42 alten Branches nach deiner Freigabe archivieren bzw. löschen, damit die Übersicht steigt.

## 2. Code-Umfang

| Datei | Zeilen | Inhalt |
|---|---|---|
| `main.gd` | ~3.250 | Classic-Modus, Hauptmenü, alle Dialoge (Held, Inventar, Schmiede, Shop, Pass, Sammlung, Missionen, Rekorde, Einstellungen, Werkstatt), Speicherlogik |
| `core/world_eater.gd` | ~1.430 | World-Eater-Simulation (alle Varianten) |
| `ui/world_eater_view.gd` | ~1.950 | World-Eater-Darstellung, HUD, Eingabe, Effekte |
| `core/progress_store.gd` | ~420 | Speicherstand, Migration, Tages-/Wochenlogik |
| `core/hero_progress.gd` | ~270 | Held, Ausrüstung, Truhen, Talente, Sets |
| `core/destroyer_rush.gd` + View | ~590 | Rush, Boss Rush, Daily Rush |
| `core/destroyer_pass.gd`, `eater_career.gd` | ~250 | Pass, Karriere/Meisterschaft/Kits |
| `ui/online_view.gd`, `online_arena_field.gd` | ~500 | Online-Client |
| `online/server.py`, `arena.py` | ~570 | Python-Server (Accounts, Freunde, Gilden, Lobbys, Matchmaking, Live-Arena) |
| `tests/gameplay_checks.gd` | ~1.850 | 898 automatische Prüfungen |
| `online/test_*.py` | ~260 | Server-Tests |

## 3. Spielsysteme: Status

Legende: ✅ fertig und getestet · 🟡 teilweise · 🧩 vorbereitet, nicht integriert · ❌ fehlt · ⚠️ fehlerhaft/problematisch

### Spielmodi

| Modus | Status | Details |
|---|---|---|
| Classic | ✅ | Klicken/Zerstören, Power- und Drohnen-Upgrades (x1/x10/MAX), 8 Welten, Prestige, Circuits als Endgame, Offline-Ertrag |
| World Eater Standard | ✅ | 5 Arenen (Schrottplatz, Reaktor, Hafen, Frost, Magma), 4 Mech-Stufen, 16 Upgrades inkl. 6 Fusionen, Elite-Gegner, Stationen, Tresor, Events (Meteorsturm, Goldrausch), mehrphasige Bosse |
| World Eater Expert | ✅ | +30 % Belohnung, freischaltbar pro Arena |
| Expedition (3) / Große Expedition (5) | ✅ | Bosskette mit Nachschub und Extraktion |
| Survival 180 s | ✅ | Wellen, 3 Bosse |
| Endless | ✅ | unendliche Sektoren, wachsende Karten, Bedrohungsskalierung (V1.06) |
| Daily Endless | ✅ | gleicher Tagesseed, ohne Werkstatt (Branch, noch nicht in `main`) |
| Destroyer Rush | ✅ | 45 s, 3 Wellen |
| Boss Rush | ✅ | 60 s, 3 Bosse |
| Daily Rush | ✅ | Tagesseed, einmalige Belohnung, Zeitmanipulationsschutz |
| Online 1v1 rundenbasiert | ✅ (lokal) | Angriff/Block/Aufladen, Elo-Saison |
| Live FFA / Koop / 2v2 TDM | ✅ (lokal) | Seit Paket 105: Dauerverbindung (WebSocket), Spielersuche, Lobby-Code, Boss. Server-Paket fertig (Paket 106), nicht gehostet |
| Duelle privat | ✅ (lokal) | über Lobby |
| Adventure, Hardcore, Farming, Boss Hunt, Sandbox, Dungeons, Raids, Battle Royale, Guild Wars, Domination | ❌ | geplant, siehe Konzept |

### Progression und Meta

| System | Status | Details |
|---|---|---|
| Heldenlevel/XP | ✅ | ein globaler Held |
| Ausrüstung | ✅ | 3 Slots (Waffe, Rüstung, Amulett) × 5 Seltenheiten, Sets, Schmiede/Crafting, Duplikat-Umwandlung |
| Truhen | ✅ | nur erspielbar, nicht kaufbar |
| Talente | ✅ | 3 Zweige × 5 Ränge |
| World-Eater-Kits | ✅ | 7 Kits (Standard, Scout, Bulwark, Engineer, Demolisher, Reactor, Phantom), freischaltbar |
| Werkstatt (World Eater) | ✅ | 5 Upgrades × 10 Stufen (Panzerung seit Paket 96) |
| Destroyer Pass | ✅ | 30 Stufen, Gratis-Spur aktiv, Premium nur Vorschau |
| Tages-/Wochenmissionen | ✅ | 3 Tages-, 6 Wochenziele |
| Sammlung, Meisterschaft, Medaillen, Karriere | ✅ | |
| Mehrere Helden (30–50) | ❌ | nur ein Held, Kits sind Loadouts ohne eigene Progression |
| Basis, Forschung, Produktion, Heldenexpeditionen | ❌ | |
| Erfolge (300+) | 🟡 | Medaillen und Karriere-Meilensteine, kein eigenes Erfolgssystem |
| Skins | 🟡 | 4 Farbvarianten über den Pass |

### Online und Soziales

| System | Status | Details |
|---|---|---|
| Registrierung/Login | ✅ (lokal) | scrypt-Hashes, 24-h-Bearer-Sessions |
| Account-Wiederherstellung | ❌ | |
| Freunde, Einladungen, Lobbys (bis 4) | ✅ (lokal) | |
| Gilden | 🟡 | Erstellen, Beitreten, Rollen, Kick, Rangliste; keine Gildenlevel, Missionen, Bosse, Kriege |
| Ranglisten | 🟡 | PvP-Spieler und Gilden serverseitig; keine World-Eater-Ranglisten (lokale Rekorde sind nicht serververifiziert) |
| Cloud-Spielstand | ❌ | |
| Hosting | ❌ | nur lokal (`127.0.0.1`), bewusst später |
| Chat, Moderation, Anti-Cheat, Monitoring, Backups | ❌ | |

### Monetarisierung

| System | Status |
|---|---|
| Rewarded Ads (Revive, ×2 Münzen) | 🧩 Platzhalter `core/ads.gd`, keine SDK |
| Käufe | 🧩 Shop-Vorschau, alles deaktiviert |

## 4. Offene Baustellen und Probleme

### Technisch
1. ⚠️ **`main.gd` ist zu groß (~3.250 Zeilen)** und mischt Classic, Menü und alle Dialoge. Das ist das größte Risiko bei neuen Systemen. → Aufteilen in V1.10.
2. ⚠️ **Shop-Katalog widerspricht „kein Pay-to-win“:** `hero_progress.gd` CATALOG bietet Münzpakete (bis 100.000 Münzen). Münzen kaufen seit V1.06 Werkstatt-Stärke. → Vor jeder Live-Schaltung durch kosmetische Angebote ersetzen (Konzept, Kap. Monetarisierung).
3. ✅ Live-Multiplayer lief über HTTP-Polling (150 ms). Seit Paket 105 WebSocket mit Vorausberechnung der eigenen Figur.
4. 🟡 Speicherstand nur lokal und JSON; kein Schema-Versionsfeld pro System außer `version: 1`. Migrationen funktionieren additiv, ein explizites Migrationsgerüst fehlt.
5. 🟡 Classic-Grafiken sind inline-SVG-Strings im Code (`ui/arcade_art.gd`, `ui/classic_expansion.gd`, ~70 KB). Für Grafiker nicht austauschbar. → In Dateien auslagern (Asset-Pipeline).
6. ✅ Leistung gemessen (V1.06): World-Eater-Simulation und Zeichnen < 2 ms/Frame bei 100 Gegnern (Desktop-CPU). Echtgeräte-Messung fehlt.

### Deployment
7. ✅ **Behoben in diesem Paket:** GitHub Pages veröffentlichte automatisch bei jedem Push auf `main`. Jetzt nur noch manuell (Actions → „Casual Games web preview“ → Run workflow auf `main`).
8. ✅ **Behoben in diesem Paket:** Vercel ist per GitHub-App verbunden (Check „Vercel Preview Comments“). `vercel.json` mit `"git": {"deploymentEnabled": false}` liegt jetzt im Repo-Wurzelverzeichnis und im Projektordner. Ob Vercel das Projekt aus einem dieser Ordner liest, lässt sich von hier nicht prüfen, siehe Hinweis unten.
9. ⚠️ Das Repository ist **öffentlich** (laut README nicht gewünscht).

### Grafik
10. ⚠️ Stilmix: KI-generierte WebP-Grafiken (World Eater), handgeschriebene SVGs (Frost/Magma/Kits/Classic) und generierte Atlas-Bilder passen nicht vollständig zusammen.
11. ⚠️ Auflösung: Spielfiguren 192–256 px, auf Handys mit 3× Pixeldichte unscharf.
12. 🧩 `art/world_eater/ui_frames.webp` (Button-/Panel-Rahmen) wird seit dem neuen UI-Design nicht mehr angezeigt.
13. ❌ Keine Musik, Sounds sind synthetisch erzeugt.

### Überschneidungen
14. Daily Rush und Daily Endless sind zwei Tagesherausforderungen. Das ist sinnvoll (kurz/lang), sollte aber unter einem Menüpunkt „Tägliche Herausforderungen“ zusammengefasst werden.
15. Expedition 3, Expedition 5 und Endless nutzen dieselbe Mechanik. Empfehlung: Expedition 3/5 als „Adventure-Kapitel“ in die geplante Weltkarte überführen, Endless bleibt der offene Modus.
16. Classic hat 8 eigene Welten, World Eater 5 Arenen mit anderen Namen. Empfehlung: Weltliste vereinheitlichen (Konzept, Kap. Welten).

## 5. Tests (Stand dieses Pakets)

- `tests/gameplay_checks.gd`: 0 Fehler (Godot 4.8 headless, ~3 s).
- `online/test_server.py`, `test_arena.py`: OK.
- CI: Development-Checks, native Builds (Windows, Android-APK), Online-Checks, Web-Export grün auf `main` (V1.06).

## 6. Hinweise, die nur du erledigen kannst

- **Vercel:** Im Vercel-Dashboard prüfen, ob das Projekt mit dem Repo verbunden ist. Falls ja: Settings → Git → „Ignored Build Step“ auf `exit 0` setzen oder die Verbindung trennen. `vercel.json` greift nur, wenn das Projekt aus dem Wurzel- oder Projektordner gebaut wird.
- **Repository-Sichtbarkeit:** Settings → General → Change visibility.
