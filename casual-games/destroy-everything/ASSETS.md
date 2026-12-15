# Grafik-Liste · Destroy Everything

Diese Liste ist für alle, die neue Grafiken für das Spiel erstellen. Wenn ihr eine Datei **mit gleichem Namen und Seitenverhältnis** ersetzt, übernimmt das Spiel sie ohne Code-Änderung. Neue Dateien bitte nach `art/` legen und Godot einmal öffnen, damit sie importiert werden.

## Stil und Technik

- **Perspektive:** Draufsicht, leicht von schräg oben (wie bisher). Figuren schauen nach **rechts**, links spiegelt das Spiel automatisch.
- **Stil:** kräftiger Cartoon mit dunkler Kontur (3–4 px bei 512 px), klare Silhouetten. Das Spielfeld ist dunkel, Spielfiguren und Beute sollen sich davon abheben.
- **Farben passend zur Oberfläche:** Grün `#3fd174` (Spieler, Aktion), Gold `#ffb52e` (Beute, Belohnung), Blau `#3d9bff`, Lila `#9b6dff` (selten, episch), Rot `#ff5d62` (Gefahr, Boss).
- **Format:** PNG oder WebP mit **transparentem Hintergrund**, Objekt mittig, etwa 8 % Rand.
- **Auflösung:** **512 × 512 px** für Figuren, Bosse und Gebäude. Die bisherigen Dateien sind nur 256 px groß und wirken auf Handys unscharf. Icons in 256 × 256, Bodenkacheln 512 × 512 und nahtlos kachelbar.
- Keine Schrift in Grafiken, weil das Spiel übersetzt wird (DE/EN).

## 1 · Spieler-Mech (höchste Priorität)

Der Mech wächst in vier Stufen. Er ist das, was der Spieler die ganze Zeit sieht.

| Datei | Inhalt | Größe |
|---|---|---|
| `world_eater/player_mk1.webp` | Stufe 1, klein und wendig | 512 × 512 |
| `world_eater/player_mk2.webp` | Stufe 2, gepanzert | 512 × 512 |
| `world_eater/player_mk3.webp` | Stufe 3, schwer bewaffnet | 512 × 512 |
| `world_eater/player_mk4.webp` | Stufe 4, Titan | 512 × 512 |
| `world_eater/run_00` … `run_07.webp` | Laufanimation, 8 Bilder | je 416 × 512 |
| `world_eater/dash_00` … `dash_03.webp` | Sprint/Rammen, 4 Bilder | je 512 × 400 |
| `kits_v076/*.svg` | 6 Ausrüstungs-Varianten: scout, bulwark, demolisher, engineer, phantom, reactor | 384 × 384 |

## 2 · Gegner und Bosse

| Datei | Inhalt |
|---|---|
| `world_eater/scout.webp` | schneller Kleingegner |
| `world_eater/shooter.webp` | Fernkämpfer |
| `world_eater/heavy.webp` | Tank-Gegner |
| `expansion_v070/shield_guard.svg` | Schildwache |
| `expansion_v070/mortar_unit.svg` | Mörser-Einheit |
| `world_eater/colossus.webp` | Boss Schrottplatz: Eisenkoloss |
| `world_eater/sentinel.webp` | Boss Reaktor: Reaktorwächter |
| `world_eater/leviathan.webp` | Boss Hafen: Hafen-Leviathan |
| `arena_v060/frost_warden.svg` | Boss Frostgießerei: Frostwächter |
| `arena_v062/magma_titan.svg` | Boss Magmaschmiede: Magmatitan |

Alle Gegner und Bosse in 512 × 512. Bosse dürfen massiger wirken und brauchen eine deutlich erkennbare „verwundbar“-Stelle, zum Beispiel einen leuchtenden Kern.

## 3 · Gebiete (Böden und Gebäude)

| Datei | Inhalt |
|---|---|
| `arena_v060/scrapyard_floor.svg`, `reactor_floor.svg`, `harbor_floor.svg`, `frost_floor.svg`, `arena_v062/magma_floor.svg` | nahtlose Bodenkacheln, 512 × 512 |
| `world_eater/world_structures.webp` (Atlas) | Gebäude: shack, crusher, workshop, warehouse, container_blue, container_red, reactor_wall, pillar, containment, beam_emitter |
| `arena_v060/frost_tower.svg`, `frost_relay.svg`, `frost_crystal.svg`, `arena_v062/magma_tower.svg`, `cooling_relay.svg` | Gebäude in Frost und Magma |
| `world_eater/vent.webp`, `repair.webp`, `truck.webp`, `arena_v060/repair_drone.svg` | Gefahrenzone, Reparaturstation, LKW, Drohne |

## 4 · Zerstörbare Objekte (Atlas `world_eater/world_props.webp`)

crate, tire, soda, explosive, toolbox, engine, barrel, dumpster, battery, gears, scrap, shipping_crate, bollard, fuel_tank, buoy, console, coolant, plasma_battery, hazard_barrel, reactor_core, cables

Am einfachsten liefert ihr sie **als Einzelbilder** (256 × 256, Dateiname = Name aus der Liste). Das Zusammenfügen zu einem Atlas übernehme ich.

## 5 · Effekte (Atlas `world_eater/combat_fx.webp`)

plasma, lightning, rocket, overdrive, pulse, orbit, muzzle, meteor_impact, meteor_warning, exhaust, critical, sparks, smoke, debris, shockwave, dust, levelup, explosion_small, explosion_large, beam_charge

Dazu kommen `blast_00` … `blast_11.webp` als Explosions-Animation mit 12 Bildern. Effekte bitte hell auf transparentem Hintergrund, sie werden additiv eingeblendet.

## 6 · Icons und Beute (Atlas `world_eater/ui_icons.webp`)

nav_home, nav_collection, nav_missions, nav_shop, nav_records, nav_settings, nav_close, dash_icon, pulse_icon, overdrive_icon, pass_badge, loot_coins, loot_scrap, loot_xp, loot_crystals, chest_common, chest_rare, chest_epic, chest_legendary, boss_token, combo_capsule, minimap_ring

Icons in 256 × 256, einfach und auch klein (40 px) noch lesbar.

## 7 · Store und App

| Datei | Inhalt | Größe |
|---|---|---|
| `icon.svg` (oder `icon.png`) | App-Icon | 1024 × 1024 |
| `art/splash.png` | Startbildschirm (Logo) | 1024 × 1024 |
| Store-Grafik Google Play | Feature-Grafik | 1024 × 500 |
| Store-Screenshots | Hochformat | 1080 × 1920 |

## Nicht mehr nötig

`ui_frames.webp` (Button- und Panel-Rahmen) wird seit dem neuen Design nicht mehr angezeigt. Buttons und Panels zeichnet das Spiel jetzt selbst.

## Reihenfolge-Empfehlung

1. Spieler-Mech (4 Stufen und Laufanimation): der größte Effekt auf den Gesamteindruck
2. Die 5 Bosse
3. Normale Gegner
4. App-Icon und Store-Grafiken
5. Gebiete, Objekte, Effekte
