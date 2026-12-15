# Asset-Masterkatalog · Destroy Everything

Status: ✅ vorhanden/nutzbar · 🔧 vorhanden, verbessern · 📦 vorhanden, nicht integriert · ❌ fehlt · 🗑 nicht mehr benötigt
Welle = geplante Produktionswelle (`docs/assets/WELLEN.md`). Stil: `docs/assets/STYLEGUIDE.md`. Welle 1 im Detail: `docs/assets/WELLE_01.md`.
Neue Grafiken: Blatt nach `art/incoming/`, dann `python3 tools/asset_pipeline.py wave 1` (siehe `docs/ASSET_PIPELINE.md`).

| Kat. | Asset | Datei / Quelle | Status | Welle |
|---|---|---|---|---|
| **A Spieler** | Mech MK1–MK4 | `art/world_eater/player_mk1..4.webp` (256 px) | 🔧 zu klein | 1 |
| A | Mech MK5, MK6 (Endless) | – | ❌ | 1 |
| A | Laufanimation 8 Frames | `art/world_eater/run_00..07.webp` | 🔧 | 2 |
| A | Dash 4 Frames | `art/world_eater/dash_00..03.webp` | 🔧 → Pose | 1 |
| A | Treffer-Pose | – | ❌ | 1 |
| **B Helden** | Kits Scout/Bulwark/Engineer/Demolisher/Reactor/Phantom | `art/kits_v076/*.svg` | 🔧 Stilbruch | 4 |
| B | Helden 7–30, Porträts, Evolutionen | – | ❌ | 4, 9 |
| **C Gegner** | Scout, Shooter, Heavy | `art/world_eater/*.webp` | 🔧 | 1 |
| C | Schildwache, Mörser | `art/expansion_v070/*.svg` | 🔧 Stilbruch | 1 |
| C | Reparaturdrohne | `world_eater/repair.webp`, `arena_v060/repair_drone.svg` | 🔧 doppelt | 1 |
| C | Schwarm, Bomber | – | ❌ | 1 |
| C | Elite-Varianten | – | ❌ | 2 |
| **D Bosse** | Eisenkoloss, Reaktorwächter, Leviathan | `art/world_eater/*.webp` | 🔧 | 1 |
| D | Frostwächter, Magmatitan | `arena_v060/frost_warden.svg`, `arena_v062/magma_titan.svg` | 🔧 Stilbruch | 1 |
| D | Tresor-Miniboss | Kreis im Code | ❌ | 1 |
| D | Boss-Hunt-, Raid-Bosse | – | ❌ | 3, 7 |
| D | Classic-Bosse | Inline-SVG `ui/classic_expansion.gd` | ✅ | – |
| **E Props** | Requisiten-Atlas (21) | `art/world_eater/world_props.webp` | ✅ (wird ersetzt) | 1 |
| E | LKW, Ventil | `truck.webp`, `vent.webp` | 🔧 | 1 |
| E | Schrott/Objekte Classic | `art/generated/junk_variants.webp`, `objects.webp` | ✅ | – |
| E | Explosivfass, Tank, Crusher, Gabelstapler, Kran | – | ❌ | 1 |
| E | Materialvarianten | – | ❌ | 3 |
| **F Gebäude** | Strukturen-Atlas | `art/world_eater/world_structures.webp` | ✅ (wird ersetzt) | 1 |
| F | Frost-/Magma-Türme, Relais, Kristall | `arena_v060/*`, `arena_v062/*` | 🔧 | 1, 2 |
| F | Festung, Megastrukturen | – | ❌ | 1, 3 |
| **G Welten** | Böden Schrott/Reaktor/Hafen/Frost/Magma | `arena_v06x/*_floor.svg` | 🔧 flach | 2 |
| G | Welten 6–10 | – | ❌ | 9 |
| G | Classic-Hintergründe (8) | Inline im Code | ✅ | – |
| **H Beute** | Energie | `art/world_eater/loot_energy.webp` | 🔧 | 1 |
| H | Belohnungen, Truhen, Abzeichen | `art/generated/rewards.webp`, `reward_fx2.webp`, `badges.webp` | ✅ | 1 |
| H | Magnet, Einzel-Pickups | – | ❌ | 1 |
| **I Effekte** | Kampf-FX-Atlas (20) | `art/world_eater/combat_fx.webp` | ✅ | 1 ergänzt |
| I | Explosion 12 Frames | `art/world_eater/blast_00..11.webp` | ✅ | – |
| I | Effekte, Auren, Extra | `art/generated/effects/auras/extra_fx.webp` | ✅ | – |
| I | Frost-, Elektro-, Feuer-, Gravitations-FX | – | ❌ | 1, 3 |
| **J UI** | Buttons, Panels | Code (`ui/world_eater_skin.gd`) | ✅ bewusst Code | – |
| J | UI-Rahmen-Atlas | `art/world_eater/ui_frames.webp` | 📦 ungenutzt | 🗑 |
| J | Joystick | `joystick_base/knob.webp` | ✅ | 2 |
| **K Icons** | Icon-Atlas | `art/world_eater/ui_icons.webp` | 🔧 | 1 |
| K | Währungs-/Navi-Icons | Unicode/Emoji | 🔧 plattformabhängig | 1 |
| K | Fähigkeits-, Talent-, Forschungsicons | – | ❌ | 4, 5, 8 |
| **L Ausrüstung** | 3 Slots × 5 Seltenheiten | Code-Symbole | 🔧 | 4 |
| L | 6 Slots, Sockel, Set-Embleme | – | ❌ | 4 |
| **M Basis** | Werkstatt | nur Dialog | 🔧 | 8 |
| M | 8 Gebäude × 3 Stufen | – | ❌ | 8 |
| **N Online** | Ranked-Stufen, Saison-Abzeichen, Arena-Karten | – | ❌ | 6 |
| **O Gilden** | Wappen, Halle, Banner | – | ❌ | 7 |
| **P Kosmetik** | 4 Mech-Farben | Code-Tint | ✅ | – |
| P | Skins, Explosions-Skins, Spuren, Rahmen | – | ❌ | 10 |
| **Q Menübilder** | Vorschauen | `art/world_eater/preview_*.webp` | ✅ | 2 |
| Q | Final-Art, Expansion | `art/generated/final_art.webp`, `expansion.webp` | ✅ | – |
| Q | Modus-Karten, Ladebildschirme | – | ❌ | 2 |
| **R Store** | App-Icon | `icon.svg` | 🔧 | 11 |
| R | Splash | `art/splash.png` | ✅ | 11 |
| R | Feature-Grafik, Screenshots | – | ❌ | 11 |
| **S Musik** | Menü/Kampf/Boss | – | ❌ (lizenzfrei oder Auftrag) | V1.20 |
| **T SFX** | Soundeffekte | im Code erzeugt (`AudioStreamWAV`) | 🔧 | V1.20 |
| **U Schriften** | Lilita One, Nunito | `ui/fonts/*.ttf` (OFL) | ✅ | – |
| **V Veraltet** | SVG-Kits/-Gegner/-Bosse | `kits_v076`, `expansion_v070`, `arena_v06x` Figuren | 🗑 nach Ersatz | – |
| V | `ui_frames.webp`, `world_eater/README.md` | ungenutzt bzw. alte Notiz | 🗑 | – |

**Regel:** Alte Dateien werden erst gelöscht, wenn der Ersatz über das Manifest geladen wird und alle Tests grün sind. Bis dahin fällt das Spiel automatisch auf die alte Datei zurück (`core/asset_registry.gd`).
