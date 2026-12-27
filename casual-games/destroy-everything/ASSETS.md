# Asset-Masterkatalog · Destroy Everything

Status: ✅ vorhanden/nutzbar · 🔧 vorhanden, verbessern · 📦 vorhanden, nicht integriert · ❌ fehlt · 🗑 nicht mehr benötigt
Welle = geplante Produktionswelle (`docs/assets/WELLEN.md`). Stil: `docs/assets/STYLEGUIDE.md`. Welle 1 im Detail: `docs/assets/WELLE_01.md`.
Neue Grafiken: Blatt nach `art/incoming/`, dann `python3 tools/asset_pipeline.py wave 1` (siehe `docs/ASSET_PIPELINE.md`).

| Kat. | Asset | Datei / Quelle | Status | Welle |
|---|---|---|---|---|
| **A Spieler** | Mech MK1–MK4 | `art/wave01/player/player_mk1..4.webp` (512 px, gelbe Linie) | ✅ Welle 1 | 1 |
| A | Skin-Linie Blau MK1–MK4 | `art/wave01/player/player_alt_mk1..4.webp` | 📦 für Kosmetik | 1 |
| A | Mech MK5, MK6 (Endless) | – | ❌ | 1 |
| A | Laufanimation 8 Frames | `art/world_eater/run_00..07.webp` | 🔧 | 2 |
| A | Lauf-/Dash-Frames alt | `art/world_eater/run_*, dash_*` | 🗑 mit neuem Mech abgeschaltet (Code-Animation) | – |
| A | Treffer-Pose | – | ❌ | 1 |
| **B Helden** | Kits Scout/Bulwark/Engineer/Demolisher/Reactor/Phantom | `art/wave01/heroes/hero_*.webp` | ✅ Welle 1 | 1 |
| B | Ranger, Titan | `art/wave01/heroes/` | 📦 für V1.40 | 1 |
| B | Helden 7–30, Porträts, Evolutionen | – | ❌ | 4, 9 |
| **C Gegner** | Scout, Shooter | `art/wave01/enemies/` | ✅ Welle 1 | 1 |
| C | Heavy | `art/world_eater/heavy.webp` | 🔧 nicht geliefert | 2 |
| C | Schildwache, Mörser | `art/wave01/enemies/` | ✅ Welle 1 | 1 |
| C | Reparaturdrohne | `world_eater/repair.webp`, `arena_v060/repair_drone.svg` | 🔧 doppelt | 1 |
| C | Schwarm, Bomber, Transportdrohne, Läufer | `art/wave01/enemies/` | 📦 Gegnertypen fehlen im Code | 1 |
| C | Elite-Varianten | – | ❌ | 2 |
| **D Bosse** | Eisenkoloss, Reaktorwächter, Leviathan | `art/wave01/bosses/` | ✅ Welle 1 | 1 |
| D | Frostwächter, Magmatitan | `art/wave01/bosses/` | ✅ Welle 1 | 1 |
| D | Overlord | `art/wave01/bosses/boss_overlord.webp` | 📦 für Boss Hunt | 1 |
| D | Tresor-Miniboss | Kreis im Code | ❌ | 1 |
| D | Boss-Hunt-, Raid-Bosse | – | ❌ | 3, 7 |
| D | Classic-Bosse | Inline-SVG `ui/classic_expansion.gd` | ✅ | – |
| **E Props** | 16 Requisiten Schrottplatz/Hafen/Reaktor | `art/wave01/props/` | ✅ Welle 1 | 1 |
| E | Rest des alten Atlas (barrel, gears, scrap, reactor_core, cables, containment, pillar) | `world_props.webp` | 🔧 | 2 |
| E | LKW, Ventil | `truck.webp`, `vent.webp` | 🔧 | 1 |
| E | Schrott/Objekte Classic | `art/generated/junk_variants.webp`, `objects.webp` | ✅ | – |
| E | Explosivfass, Tank, Crusher, Gabelstapler, Kran | – | ❌ | 1 |
| E | Materialvarianten | – | ❌ | 3 |
| **F Gebäude** | Werkstatt, Halle, Brecher, Hütte, Container ×2, Reaktorwand, Strahlturm | `art/wave01/buildings/` | ✅ Welle 1 | 1 |
| F | Frost-/Magma-Türme, Relais, Kristall | `arena_v060/*`, `arena_v062/*` | 🔧 | 1, 2 |
| F | Festung, Megastrukturen | – | ❌ | 1, 3 |
| **G Welten** | Böden Schrott/Reaktor/Hafen/Frost/Magma | `arena_v06x/*_floor.svg` | 🔧 flach | 2 |
| G | Welten 6–10 | – | ❌ | 9 |
| G | Classic-Hintergründe (8) | Inline im Code | ✅ | – |
| **H Beute** | Energie | `art/world_eater/loot_energy.webp` | 🔧 | 1 |
| H | Truhen normal/selten/episch, Schrott-Icon | `art/wave01/icons/` | ✅ Welle 1 | 1 |
| H | Gold, Kristalle, Bossmaterial, Bauplan, Chip, Boss-Emblem | `art/wave01/icons/` | 📦 für Wirtschaft V1.40 | 1 |
| H | Magnet, Einzel-Pickups | – | ❌ | 1 |
| **I Effekte** | Meteor, Warnung, Kritisch, Schockwelle, Explosion, Strahl | `art/wave01/fx/` | ✅ Welle 1 | 1 |
| I | Plasma, Blitz, Raketen, Orbit, Mündung, Düse | `art/wave01/fx/` | 📦 noch nicht im Code | 1 |
| I | Explosion 12 Frames | `art/world_eater/blast_00..11.webp` | ✅ | – |
| I | Effekte, Auren, Extra | `art/generated/effects/auras/extra_fx.webp` | ✅ | – |
| I | Frost-, Elektro-, Feuer-, Gravitations-FX | – | ❌ | 1, 3 |
| **J UI** | Buttons, Panels | Code (`ui/world_eater_skin.gd`) | ✅ bewusst Code | – |
| J | UI-Rahmen-Atlas | `art/world_eater/ui_frames.webp` | 📦 ungenutzt | 🗑 |
| J | Joystick | `joystick_base/knob.webp` | ✅ | 2 |
| **K Icons** | Icon-Atlas | `art/world_eater/ui_icons.webp` | 🔧 | 1 |
| K | Währungs-/Navi-Icons | Unicode/Emoji | 🔧 plattformabhängig | 1 |
| K | Fähigkeits-, Talent-, Forschungsicons | – | ❌ | 4, 5, 8 |
| **L Ausrüstung** | 8 Slot-Icons (Waffe, Panzerung, Schild, Reaktor, Antrieb, Drohne, Modul, Artefakt) | `art/wave01/gear/` | 📦 für 6-Slot-System V1.40 | 1 |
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
| **R Store** | App-Icon | `art/icon/` (App, Android adaptiv), `docs/store/screenshots/play_icon_512.png`, Vorschaubild `play_feature_1024x500.png`; Quelle `tools/splash/` | ✅ | 11 |
| R | Startbild | `art/boot_splash.png` (Godot-Startbild), `art/boot_background.webp` (Ladebildschirm); Quelle `tools/splash/` | ✅ | 11 |
| R | Menühintergrund | `art/menu_background.webp` (Hauptmenü, abgedunkelt hinter dem Tower-Defense-Start); Quelle `tools/splash/menu.html` | ✅ | 11 |
| R | Feature-Grafik, Screenshots | `docs/store/screenshots/` (Vorschaubild 1024×500, je 5 Screenshots DE/EN aus dem echten Spiel) | ✅ | 11 |
| **S Musik** | Menü/Kampf/Boss | – | ❌ (lizenzfrei oder Auftrag) | V1.20 |
| **T SFX** | Soundeffekte | im Code erzeugt (`AudioStreamWAV`) | 🔧 | V1.20 |
| **U Schriften** | Lilita One, Nunito | `ui/fonts/*.ttf` (OFL) | ✅ | – |
| **3D-Modelle** | Mech, Gegner, Bosse, Objekte, Gebäude, Türme | im Code gebaut (`ui/models_3d.gd`), eigene Arbeit | ✅ | – |
| **V Veraltet** | SVG-Kits/-Gegner/-Bosse | `kits_v076`, `expansion_v070`, `arena_v06x` Figuren | 🗑 nach Ersatz | – |
| V | `ui_frames.webp`, `world_eater/README.md` | ungenutzt bzw. alte Notiz | 🗑 | – |

**Regel:** Alte Dateien werden erst gelöscht, wenn der Ersatz über das Manifest geladen wird und alle Tests grün sind. Bis dahin fällt das Spiel automatisch auf die alte Datei zurück (`core/asset_registry.gd`).
