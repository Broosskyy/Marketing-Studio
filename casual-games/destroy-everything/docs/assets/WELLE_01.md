# Grafikwelle 1 · 10 Blätter (generiert aus `tools/wave_specs.py`)

Jedes Blatt: **ein Bild 1536 × 1024 px (Querformat 3:2)**, Hintergrund transparent (falls ChatGPT das nicht liefert: reines Magenta #FF00FF, die Pipeline stanzt es aus). Datei unverändert als `art/incoming/wave01_sheetNN.png` ablegen und `python3 tools/asset_pipeline.py wave 1` ausführen.

Gemeinsame Felder: **Welle 1 · Transparenz: ja (Alpha) · Stilreferenz: `docs/assets/STYLEGUIDE.md` + `docs/assets/referenz_bestand.png` · Format im Spiel: WebP mit Alpha, quadratisch, Objekt per Anker platziert**.

## Blatt 01 · Spieler-Mech Evolution  (Priorität A)

- Raster: **4×2** (8 Assets), Zelle 384×512 px
- Perspektive/Blickrichtung: 3/4-Draufsicht, Mech schaut nach rechts
- Palette: Spieler: je Stufe eigene Lackfarbe (MK1 Stahlblau #4a6f8f, MK2 Rot #c8452f, MK3 Gelb #f2b62a, MK4 Weiß-Rot #e8e4dc/#c8452f, MK5 Grün #3fd174, MK6 Lila-Gold #9b6dff/#ffb52e); immer cyan leuchtendes Visier #5ff2ff + Warnstreifen
- Stilreferenz: Rundlicher Kampf-Mech, Spielzeug-Robustheit, große Schulterpanzer
- Datei: `art/incoming/wave01_sheet01.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | player_mk1 | small round steel-blue robot mech with a cyan glowing visor, stubby arms, hazard stripes on the chest | rechts | 512×512 | 1:1 | `player_mk1.webp` | `art/wave01/player/` | Spieler Stufe 1 | World Eater (alle) | art/world_eater/player_mk1.webp | Mitte unten (0.5, 0.85) | Kreis r=0.32 | – |
| 2 (Z1/S2) | player_mk2 | same robot grown bulkier, red paint, armored shoulders, cyan visor, red chevron stripes | rechts | 512×512 | 1:1 | `player_mk2.webp` | `art/wave01/player/` | Spieler Stufe 2 | World Eater | art/world_eater/player_mk2.webp | (0.5, 0.85) | Kreis r=0.34 | – |
| 3 (Z1/S3) | player_mk3 | heavy yellow mech with a lightning bolt emblem on the chest plate, big fists, cyan visor | rechts | 512×512 | 1:1 | `player_mk3.webp` | `art/wave01/player/` | Spieler Stufe 3 | World Eater | art/world_eater/player_mk3.webp | (0.5, 0.85) | Kreis r=0.36 | – |
| 4 (Z1/S4) | player_mk4 | titan mech in white and red armor, huge spiked shoulder pads, cyan visor, glowing chest vents | rechts | 512×512 | 1:1 | `player_mk4.webp` | `art/wave01/player/` | Spieler Stufe 4 | World Eater | art/world_eater/player_mk4.webp | (0.5, 0.85) | Kreis r=0.38 | – |
| 5 (Z2/S1) | player_mk5 | colossal green-armored walking fortress mech, four legs, twin shredder jaws, cyan visor | rechts | 512×512 | 1:1 | `player_mk5.webp` | `art/wave01/player/` | Spieler Stufe 5 (Endless ab Sektor 4) | World Eater Endless | – (neu) | (0.5, 0.85) | Kreis r=0.40 | – |
| 6 (Z2/S2) | player_mk6 | world-eater apex form, planet-crusher mech with a glowing maw and orbiting debris rings | rechts | 512×512 | 1:1 | `player_mk6.webp` | `art/wave01/player/` | Spieler Stufe 6 (Endless ab Sektor 8) | World Eater Endless | – (neu) | (0.5, 0.85) | Kreis r=0.42 | – |
| 7 (Z2/S3) | player_dash | the red mech (stage 2) in a forward ramming lunge pose with speed streaks and dust behind it | rechts | 512×512 | 1:1 | `player_dash.webp` | `art/wave01/player/` | Dash-Pose | World Eater | art/world_eater/dash_00..03 (Pose statt Animation) | (0.5, 0.85) | keine (Pose) | Speed-Streaks Teil des Objekts |
| 8 (Z2/S4) | player_hit | the red mech (stage 2) recoiling from a hit, sparks flying, one leg lifted | rechts | 512×512 | 1:1 | `player_hit.webp` | `art/wave01/player/` | Treffer-Pose | World Eater | – (bisher nur Farbblitz) | (0.5, 0.85) | keine (Pose) | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: evolution stages of the player's scrap-eating robot mech, each stage a different paint color but clearly the same robot family. Facing: every mech faces right.
Cells in reading order (left to right, top row first):
1. small round steel-blue robot mech with a cyan glowing visor, stubby arms, hazard stripes on the chest
2. same robot grown bulkier, red paint, armored shoulders, cyan visor, red chevron stripes
3. heavy yellow mech with a lightning bolt emblem on the chest plate, big fists, cyan visor
4. titan mech in white and red armor, huge spiked shoulder pads, cyan visor, glowing chest vents
5. colossal green-armored walking fortress mech, four legs, twin shredder jaws, cyan visor
6. world-eater apex form, planet-crusher mech with a glowing maw and orbiting debris rings
7. the red mech (stage 2) in a forward ramming lunge pose with speed streaks and dust behind it
8. the red mech (stage 2) recoiling from a hit, sparks flying, one leg lifted
```

## Blatt 02 · Basisgegner  (Priorität A)

- Raster: **4×2** (8 Assets), Zelle 384×512 px
- Perspektive/Blickrichtung: 3/4-Draufsicht, Gegner schauen nach links (zum Spieler)
- Palette: Gegner: Rot #ff5d62 / #b3263a, Stahlgrau #5b6680, Glow-Augen Orange #ff9a3c
- Stilreferenz: Feindliche Bauroboter, kantiger als der Spieler, rote Signallichter
- Datei: `art/incoming/wave01_sheet02.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | enemy_scout | small fast wheeled drone robot with one red eye | links | 384×384 | 1:1 | `enemy_scout.webp` | `art/wave01/enemies/` | Schneller Nahkämpfer | World Eater | art/world_eater/scout.webp | (0.5, 0.8) | Kreis r=0.30 | – |
| 2 (Z1/S2) | enemy_shooter | turret robot on tracks with a twin blaster | links | 384×384 | 1:1 | `enemy_shooter.webp` | `art/wave01/enemies/` | Fernkämpfer | World Eater | art/world_eater/shooter.webp | (0.5, 0.8) | Kreis r=0.32 | – |
| 3 (Z1/S3) | enemy_heavy | bulky bulldozer robot with a riveted front blade | links | 384×384 | 1:1 | `enemy_heavy.webp` | `art/wave01/enemies/` | Tank | World Eater | art/world_eater/heavy.webp | (0.5, 0.8) | Kreis r=0.36 | – |
| 4 (Z1/S4) | enemy_shield_guard | robot holding a large hexagonal energy shield | links | 384×384 | 1:1 | `enemy_shield_guard.webp` | `art/wave01/enemies/` | Schildwache | World Eater | art/expansion_v070/shield_guard.svg | (0.5, 0.8) | Kreis r=0.34 | – |
| 5 (Z2/S1) | enemy_mortar | squat artillery robot with an upward mortar tube | links | 384×384 | 1:1 | `enemy_mortar.webp` | `art/wave01/enemies/` | Mörser | World Eater | art/expansion_v070/mortar_unit.svg | (0.5, 0.8) | Kreis r=0.32 | – |
| 6 (Z2/S2) | enemy_swarm | tiny insect-like hovering drone | links | 384×384 | 1:1 | `enemy_swarm.webp` | `art/wave01/enemies/` | Schwarm (neu) | World Eater / Endless | – (neu) | (0.5, 0.7) | Kreis r=0.22 | – |
| 7 (Z2/S3) | enemy_bomber | round walking bomb robot with a lit fuse antenna | links | 384×384 | 1:1 | `enemy_bomber.webp` | `art/wave01/enemies/` | Kamikaze (neu) | World Eater | – (neu) | (0.5, 0.8) | Kreis r=0.28 | – |
| 8 (Z2/S4) | enemy_repair | support drone with a wrench arm and a green repair beam emitter | links | 384×384 | 1:1 | `enemy_repair.webp` | `art/wave01/enemies/` | Reparaturdrohne | World Eater Reaktor | art/world_eater/repair.webp | (0.5, 0.7) | Kreis r=0.26 | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: hostile construction robots. Facing: every robot faces left.
Cells in reading order (left to right, top row first):
1. small fast wheeled drone robot with one red eye
2. turret robot on tracks with a twin blaster
3. bulky bulldozer robot with a riveted front blade
4. robot holding a large hexagonal energy shield
5. squat artillery robot with an upward mortar tube
6. tiny insect-like hovering drone
7. round walking bomb robot with a lit fuse antenna
8. support drone with a wrench arm and a green repair beam emitter
```

## Blatt 03 · Bosse I  (Priorität A)

- Raster: **3×2** (6 Assets), Zelle 512×512 px
- Perspektive/Blickrichtung: 3/4-Draufsicht, frontal leicht nach links
- Palette: Boss: Rot #ff5d62, Lila #9b6dff, dunkles Metall #2a3146, Weltakzent je Boss
- Stilreferenz: Riesenmaschinen, bedrohlich aber cartoonhaft, klar lesbarer Schwachpunkt (leuchtender Kern)
- Datei: `art/incoming/wave01_sheet03.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | boss_colossus | giant iron colossus made of scrap metal, rusty, glowing red chest core | links | 512×512 | 1:1 | `boss_colossus.webp` | `art/wave01/bosses/` | Boss Schrottplatz | World Eater | art/world_eater/colossus.webp | (0.5, 0.88) | Kreis r=0.42 | – |
| 2 (Z1/S2) | boss_sentinel | reactor sentinel, tall robot with energy coils and a blue-violet reactor core | links | 512×512 | 1:1 | `boss_sentinel.webp` | `art/wave01/bosses/` | Boss Reaktor | World Eater | art/world_eater/sentinel.webp | (0.5, 0.88) | Kreis r=0.40 | – |
| 3 (Z1/S3) | boss_leviathan | harbor leviathan, crab-like crane machine with container claws | links | 512×512 | 1:1 | `boss_leviathan.webp` | `art/wave01/bosses/` | Boss Hafen | World Eater | art/world_eater/leviathan.webp | (0.5, 0.88) | Kreis r=0.44 | – |
| 4 (Z2/S1) | boss_frost_warden | frost warden, armored ice-crystal golem machine with frosty vents | links | 512×512 | 1:1 | `boss_frost_warden.webp` | `art/wave01/bosses/` | Boss Frost | World Eater | art/arena_v060/frost_warden.svg | (0.5, 0.88) | Kreis r=0.42 | – |
| 5 (Z2/S2) | boss_magma_titan | magma titan, forge machine with lava cracks and molten hammer arms | links | 512×512 | 1:1 | `boss_magma_titan.webp` | `art/wave01/bosses/` | Boss Magma | World Eater | art/arena_v062/magma_titan.svg | (0.5, 0.88) | Kreis r=0.44 | – |
| 6 (Z2/S3) | boss_vault_keeper | armored treasure vault robot with a golden safe door belly | links | 512×512 | 1:1 | `boss_vault_keeper.webp` | `art/wave01/bosses/` | Tresor-Miniboss (neu) | World Eater / Boss Hunt | – (bisher Kreis) | (0.5, 0.88) | Kreis r=0.38 | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 6 separate objects in a strict 3 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: giant boss machines. Facing: bosses face slightly left toward the viewer.
Cells in reading order (left to right, top row first):
1. giant iron colossus made of scrap metal, rusty, glowing red chest core
2. reactor sentinel, tall robot with energy coils and a blue-violet reactor core
3. harbor leviathan, crab-like crane machine with container claws
4. frost warden, armored ice-crystal golem machine with frosty vents
5. magma titan, forge machine with lava cracks and molten hammer arms
6. armored treasure vault robot with a golden safe door belly
```

## Blatt 04 · Zerstörbares · Schrottplatz  (Priorität A)

- Raster: **4×2** (8 Assets), Zelle 384×512 px
- Perspektive/Blickrichtung: 3/4-Draufsicht, keine Blickrichtung
- Palette: Weltobjekte: gedeckte Materialfarben (Rost #b8643a, Holz #a8743f, Beton #8d94a3, Metall #6f7b94) + 1 Signalfarbe
- Stilreferenz: Gemütlich-chaotischer Schrott, gut erkennbare Formen
- Datei: `art/incoming/wave01_sheet04.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | prop_crate | wooden crate with metal corners | – | 256×256 | 1:1 | `prop_crate.webp` | `art/wave01/props/` | Kleinkram | World Eater / Classic | world_props.webp Zelle crate | (0.5, 0.8) | Rechteck 0.7x0.5 | – |
| 2 (Z1/S2) | prop_barrel_explosive | red explosive barrel with a hazard stripe (no symbols) | – | 256×256 | 1:1 | `prop_barrel_explosive.webp` | `art/wave01/props/` | Kettenreaktion | World Eater | world_props.webp barrel | (0.5, 0.85) | Kreis r=0.28 | Rot als Gefahrensignal |
| 3 (Z1/S3) | prop_car_wreck | rusty flattened car wreck | – | 384×384 | 1:1 | `prop_car_wreck.webp` | `art/wave01/props/` | Fahrzeug | World Eater | world_props.webp car | (0.5, 0.75) | Rechteck 0.85x0.5 | – |
| 4 (Z1/S4) | prop_scrap_pile | pile of scrap metal, pipes and gears | – | 256×256 | 1:1 | `prop_scrap_pile.webp` | `art/wave01/props/` | Kleinkram | World Eater | junk_variants.webp | (0.5, 0.8) | Kreis r=0.35 | – |
| 5 (Z2/S1) | prop_tire_stack | stack of three old tires | – | 256×256 | 1:1 | `prop_tire_stack.webp` | `art/wave01/props/` | Kleinkram | World Eater | world_props.webp tires | (0.5, 0.85) | Kreis r=0.28 | – |
| 6 (Z2/S2) | prop_fridge | dented old fridge lying slightly tilted | – | 256×256 | 1:1 | `prop_fridge.webp` | `art/wave01/props/` | Kleinkram | World Eater / Classic | objects.webp | (0.5, 0.85) | Rechteck 0.5x0.4 | – |
| 7 (Z2/S3) | prop_container_small | small rusty shipping container | – | 384×384 | 1:1 | `prop_container_small.webp` | `art/wave01/props/` | Mittelgroß | World Eater | world_props.webp container | (0.5, 0.75) | Rechteck 0.9x0.5 | – |
| 8 (Z2/S4) | prop_crusher | scrapyard car crusher machine | – | 384×384 | 1:1 | `prop_crusher.webp` | `art/wave01/props/` | Mittelgroß | World Eater | – (neu) | (0.5, 0.75) | Rechteck 0.85x0.6 | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: destructible junkyard objects. Facing: no facing, neutral 3/4 view.
Cells in reading order (left to right, top row first):
1. wooden crate with metal corners
2. red explosive barrel with a hazard stripe (no symbols)
3. rusty flattened car wreck
4. pile of scrap metal, pipes and gears
5. stack of three old tires
6. dented old fridge lying slightly tilted
7. small rusty shipping container
8. scrapyard car crusher machine
```

## Blatt 05 · Zerstörbares · Industrie & Hafen  (Priorität A)

- Raster: **4×2** (8 Assets), Zelle 384×512 px
- Perspektive/Blickrichtung: 3/4-Draufsicht
- Palette: Weltobjekte: gedeckte Materialfarben (Rost #b8643a, Holz #a8743f, Beton #8d94a3, Metall #6f7b94) + 1 Signalfarbe
- Stilreferenz: Industrieanlagen, Signalfarben Gelb/Schwarz ohne Text
- Datei: `art/incoming/wave01_sheet05.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | prop_truck | yellow cargo truck | rechts | 384×384 | 1:1 | `prop_truck.webp` | `art/wave01/props/` | Fahrzeug | World Eater Hafen | art/world_eater/truck.webp | (0.5, 0.75) | Rechteck 0.9x0.45 | – |
| 2 (Z1/S2) | prop_container_stack | two stacked blue shipping containers | – | 384×384 | 1:1 | `prop_container_stack.webp` | `art/wave01/props/` | Gebäude-klein | World Eater Hafen | world_structures.webp | (0.5, 0.75) | Rechteck 0.9x0.55 | – |
| 3 (Z1/S3) | prop_fuel_tank | round white fuel tank with a pipe ladder | – | 384×384 | 1:1 | `prop_fuel_tank.webp` | `art/wave01/props/` | Kettenreaktion | World Eater | – (neu) | (0.5, 0.8) | Kreis r=0.38 | – |
| 4 (Z1/S4) | prop_forklift | orange forklift | rechts | 256×256 | 1:1 | `prop_forklift.webp` | `art/wave01/props/` | Fahrzeug | World Eater Hafen | – (neu) | (0.5, 0.8) | Rechteck 0.6x0.45 | – |
| 5 (Z2/S1) | prop_generator | humming power generator box with cables | – | 256×256 | 1:1 | `prop_generator.webp` | `art/wave01/props/` | Energiequelle | World Eater Reaktor | art/world_eater/vent.webp | (0.5, 0.8) | Rechteck 0.6x0.45 | – |
| 6 (Z2/S2) | prop_pipe_stack | stack of large steel pipes | – | 256×256 | 1:1 | `prop_pipe_stack.webp` | `art/wave01/props/` | Kleinkram | World Eater | – (neu) | (0.5, 0.8) | Rechteck 0.8x0.4 | – |
| 7 (Z2/S3) | prop_crate_pallet | pallet with plastic-wrapped crates | – | 256×256 | 1:1 | `prop_crate_pallet.webp` | `art/wave01/props/` | Kleinkram | World Eater | – (neu) | (0.5, 0.8) | Rechteck 0.7x0.5 | – |
| 8 (Z2/S4) | prop_dock_crane | small dock crane base with an arm | – | 384×384 | 1:1 | `prop_dock_crane.webp` | `art/wave01/props/` | Mittelgroß | World Eater Hafen | – (neu) | (0.5, 0.85) | Kreis r=0.40 | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: destructible industrial and harbor objects. Facing: vehicles face right, others neutral.
Cells in reading order (left to right, top row first):
1. yellow cargo truck
2. two stacked blue shipping containers
3. round white fuel tank with a pipe ladder
4. orange forklift
5. humming power generator box with cables
6. stack of large steel pipes
7. pallet with plastic-wrapped crates
8. small dock crane base with an arm
```

## Blatt 06 · Große Gebäude  (Priorität B)

- Raster: **3×2** (6 Assets), Zelle 512×512 px
- Perspektive/Blickrichtung: 3/4-Draufsicht
- Palette: Weltobjekte: gedeckte Materialfarben (Rost #b8643a, Holz #a8743f, Beton #8d94a3, Metall #6f7b94) + 1 Signalfarbe
- Stilreferenz: Gebäude als Endziel einer Runde, sichtbar größer und massiver
- Datei: `art/incoming/wave01_sheet06.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | building_factory | brick factory hall with a smokestack | – | 512×512 | 1:1 | `building_factory.webp` | `art/wave01/buildings/` | Großziel Schrottplatz | World Eater | world_structures.webp | (0.5, 0.82) | Rechteck 0.9x0.6 | – |
| 2 (Z1/S2) | building_reactor | reactor dome building with cooling fins and a cyan glow | – | 512×512 | 1:1 | `building_reactor.webp` | `art/wave01/buildings/` | Großziel Reaktor | World Eater | world_structures.webp | (0.5, 0.82) | Kreis r=0.44 | – |
| 3 (Z1/S3) | building_warehouse | harbor warehouse with a big roll door | – | 512×512 | 1:1 | `building_warehouse.webp` | `art/wave01/buildings/` | Großziel Hafen | World Eater | world_structures.webp | (0.5, 0.82) | Rechteck 0.9x0.6 | – |
| 4 (Z2/S1) | building_frost_tower | frozen foundry tower covered in ice crystals | – | 512×512 | 1:1 | `building_frost_tower.webp` | `art/wave01/buildings/` | Großziel Frost | World Eater | art/arena_v060/frost_tower.svg | (0.5, 0.85) | Kreis r=0.38 | – |
| 5 (Z2/S2) | building_magma_tower | forge tower with molten lava channels | – | 512×512 | 1:1 | `building_magma_tower.webp` | `art/wave01/buildings/` | Großziel Magma | World Eater | art/arena_v062/magma_tower.svg | (0.5, 0.85) | Kreis r=0.38 | – |
| 6 (Z2/S3) | building_fortress | fortified gate bunker with armored walls | – | 512×512 | 1:1 | `building_fortress.webp` | `art/wave01/buildings/` | Endless Festung | World Eater Endless | – (neu) | (0.5, 0.82) | Rechteck 0.95x0.65 | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 6 separate objects in a strict 3 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: large destructible buildings. Facing: neutral 3/4 view.
Cells in reading order (left to right, top row first):
1. brick factory hall with a smokestack
2. reactor dome building with cooling fins and a cyan glow
3. harbor warehouse with a big roll door
4. frozen foundry tower covered in ice crystals
5. forge tower with molten lava channels
6. fortified gate bunker with armored walls
```

## Blatt 07 · Beute & Pickups  (Priorität A)

- Raster: **4×2** (8 Assets), Zelle 384×512 px
- Perspektive/Blickrichtung: leicht schräg, frontal
- Palette: Beute: Gold #ffb52e, Blau #3d9bff, Lila #9b6dff, Grün #3fd174, helle Glanzpunkte
- Stilreferenz: Glänzend, verlockend, sofort erkennbar auf dunklem Boden
- Datei: `art/incoming/wave01_sheet07.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | loot_energy | glowing green energy cell | – | 256×256 | 1:1 | `loot_energy.webp` | `art/wave01/loot/` | Energie-Pickup | World Eater | art/world_eater/loot_energy.webp | Mitte (0.5, 0.5) | Kreis r=0.30 | – |
| 2 (Z1/S2) | loot_coin | big shiny gold coin with an embossed gear | – | 256×256 | 1:1 | `loot_coin.webp` | `art/wave01/loot/` | Münzen | alle | rewards.webp | (0.5, 0.5) | Kreis r=0.30 | – |
| 3 (Z1/S3) | loot_crystal | cluster of blue-violet crystals | – | 256×256 | 1:1 | `loot_crystal.webp` | `art/wave01/loot/` | Kristalle | alle | rewards.webp | (0.5, 0.6) | Kreis r=0.30 | – |
| 4 (Z1/S4) | loot_scrap | bundle of shiny scrap bolts and plates | – | 256×256 | 1:1 | `loot_scrap.webp` | `art/wave01/loot/` | Schrott | alle | rewards.webp | (0.5, 0.6) | Kreis r=0.30 | – |
| 5 (Z2/S1) | loot_chest_common | sturdy metal loot chest, closed | – | 256×256 | 1:1 | `loot_chest_common.webp` | `art/wave01/loot/` | Truhe normal | alle | rewards.webp | (0.5, 0.75) | – | – |
| 6 (Z2/S2) | loot_chest_epic | ornate purple-gold loot chest, closed, glowing seams | – | 256×256 | 1:1 | `loot_chest_epic.webp` | `art/wave01/loot/` | Truhe episch | alle | rewards.webp | (0.5, 0.75) | – | – |
| 7 (Z2/S3) | loot_repair | green repair kit canister with a wrench | – | 256×256 | 1:1 | `loot_repair.webp` | `art/wave01/loot/` | Heilung | World Eater | art/world_eater/repair.webp | (0.5, 0.6) | Kreis r=0.28 | – |
| 8 (Z2/S4) | loot_magnet | horseshoe magnet power-up with blue sparks | – | 256×256 | 1:1 | `loot_magnet.webp` | `art/wave01/loot/` | Magnet-Pickup (neu) | World Eater | – (neu) | (0.5, 0.55) | Kreis r=0.28 | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: collectible loot and pickups. Facing: front view, slightly tilted.
Cells in reading order (left to right, top row first):
1. glowing green energy cell
2. big shiny gold coin with an embossed gear
3. cluster of blue-violet crystals
4. bundle of shiny scrap bolts and plates
5. sturdy metal loot chest, closed
6. ornate purple-gold loot chest, closed, glowing seams
7. green repair kit canister with a wrench
8. horseshoe magnet power-up with blue sparks
```

## Blatt 08 · Kampfeffekte  (Priorität B)

- Raster: **4×2** (8 Assets), Zelle 384×512 px
- Perspektive/Blickrichtung: Draufsicht, radial
- Palette: Effekte: Weiß-Gelb Kern #fff6c8, Orange #ff9a3c, Rot #ff5d62; Frost #8fe3ff; Rauch #5b6680 halbtransparent
- Stilreferenz: Kräftige Cartoon-Explosionen, klare Formen, keine Fotorealistik
- Datei: `art/incoming/wave01_sheet08.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | fx_explosion_small | small cartoon explosion puff | – | 256×256 | 1:1 | `fx_explosion_small.webp` | `art/wave01/fx/` | Treffer | alle | combat_fx.webp | (0.5, 0.5) | – (Effekt, 1 Frame, Code skaliert/blendet) | weiche Ränder erlaubt |
| 2 (Z1/S2) | fx_explosion_big | big cartoon fireball explosion with debris | – | 384×384 | 1:1 | `fx_explosion_big.webp` | `art/wave01/fx/` | Gebäudezerstörung | alle | blast_00..11.webp | (0.5, 0.5) | – (Effekt) | – |
| 3 (Z1/S3) | fx_shockwave | circular white-blue shockwave ring, top-down | – | 384×384 | 1:1 | `fx_shockwave.webp` | `art/wave01/fx/` | Schockwelle | World Eater | combat_fx.webp | (0.5, 0.5) | – (Effekt) | Ring, Mitte leer |
| 4 (Z1/S4) | fx_sparks | burst of yellow metal sparks | – | 256×256 | 1:1 | `fx_sparks.webp` | `art/wave01/fx/` | Metalltreffer | alle | combat_fx.webp | (0.5, 0.5) | – (Effekt) | – |
| 5 (Z2/S1) | fx_debris | scattered chunks of rubble and metal pieces | – | 256×256 | 1:1 | `fx_debris.webp` | `art/wave01/fx/` | Trümmer | alle | effects.webp | (0.5, 0.5) | – (Effekt) | – |
| 6 (Z2/S2) | fx_smoke | soft grey cartoon smoke puff | – | 256×256 | 1:1 | `fx_smoke.webp` | `art/wave01/fx/` | Rauch | alle | combat_fx.webp | (0.5, 0.5) | – (Effekt) | halbtransparent |
| 7 (Z2/S3) | fx_frost_burst | icy crystal burst with frost shards | – | 256×256 | 1:1 | `fx_frost_burst.webp` | `art/wave01/fx/` | Frost-Element | World Eater | – (neu) | (0.5, 0.5) | – (Effekt) | – |
| 8 (Z2/S4) | fx_electric | crackling electric arc burst, cyan | – | 256×256 | 1:1 | `fx_electric.webp` | `art/wave01/fx/` | Elektro-Element | World Eater | – (neu) | (0.5, 0.5) | – (Effekt) | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: cartoon combat effects, isolated on the background. Facing: radial, seen from above.
Cells in reading order (left to right, top row first):
1. small cartoon explosion puff
2. big cartoon fireball explosion with debris
3. circular white-blue shockwave ring, top-down
4. burst of yellow metal sparks
5. scattered chunks of rubble and metal pieces
6. soft grey cartoon smoke puff
7. icy crystal burst with frost shards
8. crackling electric arc burst, cyan
```

## Blatt 09 · UI-Icons · Upgrades  (Priorität A)

- Raster: **4×2** (8 Assets), Zelle 384×512 px
- Perspektive/Blickrichtung: frontal, Icon-Stil
- Palette: UI-Icons: Spielfamilien-Farben Grün/Gold/Blau/Lila/Rot, weißer Glanz, dunkle Kontur
- Stilreferenz: Mobile-Game-Icons, dick, glänzend, lesbar bei 48 px
- Datei: `art/incoming/wave01_sheet09.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | icon_damage | crossed metal fists with impact spark | – | 256×256 | 1:1 | `icon_damage.webp` | `art/wave01/icons/` | Upgrade Schaden | World Eater / Werkstatt | ui_icons.webp | (0.5, 0.5) | – | – |
| 2 (Z1/S2) | icon_speed | winged boot made of metal | – | 256×256 | 1:1 | `icon_speed.webp` | `art/wave01/icons/` | Upgrade Tempo | World Eater / Werkstatt | ui_icons.webp | (0.5, 0.5) | – | – |
| 3 (Z1/S3) | icon_energy | lightning bolt battery | – | 256×256 | 1:1 | `icon_energy.webp` | `art/wave01/icons/` | Upgrade Energie | World Eater / Werkstatt | ui_icons.webp | (0.5, 0.5) | – | – |
| 4 (Z1/S4) | icon_radius | expanding concentric target rings | – | 256×256 | 1:1 | `icon_radius.webp` | `art/wave01/icons/` | Upgrade Radius | World Eater | ui_icons.webp | (0.5, 0.5) | – | – |
| 5 (Z2/S1) | icon_magnet | red-silver horseshoe magnet | – | 256×256 | 1:1 | `icon_magnet.webp` | `art/wave01/icons/` | Upgrade Magnet | World Eater | ui_icons.webp | (0.5, 0.5) | – | – |
| 6 (Z2/S2) | icon_drone | small helper drone with propellers | – | 256×256 | 1:1 | `icon_drone.webp` | `art/wave01/icons/` | Upgrade Drohne | World Eater | ui_icons.webp | (0.5, 0.5) | – | – |
| 7 (Z2/S3) | icon_shield | blue hexagon energy shield | – | 256×256 | 1:1 | `icon_shield.webp` | `art/wave01/icons/` | Upgrade Schild | World Eater | ui_icons.webp | (0.5, 0.5) | – | – |
| 8 (Z2/S4) | icon_fusion | two glowing gears merging with a purple spark | – | 256×256 | 1:1 | `icon_fusion.webp` | `art/wave01/icons/` | Fusion | World Eater | ui_icons.webp | (0.5, 0.5) | – | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: mobile game upgrade icons. Facing: front view icons.
Cells in reading order (left to right, top row first):
1. crossed metal fists with impact spark
2. winged boot made of metal
3. lightning bolt battery
4. expanding concentric target rings
5. red-silver horseshoe magnet
6. small helper drone with propellers
7. blue hexagon energy shield
8. two glowing gears merging with a purple spark
```

## Blatt 10 · UI-Icons · Währungen & Navigation  (Priorität A)

- Raster: **4×2** (8 Assets), Zelle 384×512 px
- Perspektive/Blickrichtung: frontal, Icon-Stil
- Palette: UI-Icons: Spielfamilien-Farben Grün/Gold/Blau/Lila/Rot, weißer Glanz, dunkle Kontur
- Stilreferenz: Wie Blatt 9, einheitliche Strichstärke
- Datei: `art/incoming/wave01_sheet10.png`

| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 (Z1/S1) | icon_coin | stack of gold coins | – | 256×256 | 1:1 | `icon_coin.webp` | `art/wave01/icons/` | Währung Münzen | alle | Unicode/Inline-SVG | (0.5, 0.5) | – | – |
| 2 (Z1/S2) | icon_crystal | single faceted blue-violet crystal | – | 256×256 | 1:1 | `icon_crystal.webp` | `art/wave01/icons/` | Währung Kristalle | alle | Inline-SVG | (0.5, 0.5) | – | – |
| 3 (Z1/S3) | icon_scrap | gear and bolt pile | – | 256×256 | 1:1 | `icon_scrap.webp` | `art/wave01/icons/` | Material Schrott | alle | Inline-SVG | (0.5, 0.5) | – | – |
| 4 (Z1/S4) | icon_hero_shard | glowing green hexagonal hero shard fragment | – | 256×256 | 1:1 | `icon_hero_shard.webp` | `art/wave01/icons/` | Heldensplitter (V1.40) | Meta | – (neu) | (0.5, 0.5) | – | – |
| 5 (Z2/S1) | icon_boss_core | cracked red boss core orb | – | 256×256 | 1:1 | `icon_boss_core.webp` | `art/wave01/icons/` | Bossmaterial (V1.40) | Meta | – (neu) | (0.5, 0.5) | – | – |
| 6 (Z2/S2) | icon_trophy | golden trophy cup with a mech head | – | 256×256 | 1:1 | `icon_trophy.webp` | `art/wave01/icons/` | Rangliste/Erfolge | Menü | Unicode | (0.5, 0.5) | – | – |
| 7 (Z2/S3) | icon_workshop | wrench and hammer crossed over a gear | – | 256×256 | 1:1 | `icon_workshop.webp` | `art/wave01/icons/` | Werkstatt/Basis | Menü | Unicode | (0.5, 0.5) | – | – |
| 8 (Z2/S4) | icon_settings | chunky metal cog | – | 256×256 | 1:1 | `icon_settings.webp` | `art/wave01/icons/` | Einstellungen | Menü | Unicode | (0.5, 0.5) | – | – |

**Prompt (in ChatGPT einfügen):**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: mobile game currency and menu icons. Facing: front view icons.
Cells in reading order (left to right, top row first):
1. stack of gold coins
2. single faceted blue-violet crystal
3. gear and bolt pile
4. glowing green hexagonal hero shard fragment
5. cracked red boss core orb
6. golden trophy cup with a mech head
7. wrench and hammer crossed over a gear
8. chunky metal cog
```
