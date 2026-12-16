# Grafikwelle 2 · Start-Welle · 10 Blätter + 7 Einzelbilder (generiert aus `tools/wave02_specs.py`)

Reihenfolge: zuerst Priorität A (Blätter 1, 2, 5, 6, 7, 8, 9), dann B. Einzelbilder (Böden, App-Icon, Store-Grafik) jederzeit.

Blätter: **1536 × 1024 px**, transparent (sonst reines Magenta #FF00FF). Ablegen als `art/incoming/wave02_sheetNN.png`, dann `python3 tools/asset_pipeline.py wave 2`. Einzelbilder als `art/incoming/<name>.png` – die binde ich von Hand ein.

## Blatt 01 · Fehlende Gegner & Elite  (Priorität A)

- Raster **4×2** · Perspektive: 3/4-Draufsicht, Gegner schauen nach links · Palette: Gegner: Rot #ff5d62 / #b3263a, Stahlgrau #5b6680, Glow-Augen Orange #ff9a3c
- Datei: `art/incoming/wave02_sheet01.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | enemy_heavy | bulky bulldozer robot with a riveted front blade and red warning lights | Tank | heavy |
| 2 | enemy_repair_drone | hovering support drone with a wrench arm and a green repair beam emitter | Reparaturdrohne | repair |
| 3 | elite_scout | elite version of a small fast wheeled drone robot, gold armor plates, glowing orange core | Elite Scout | – (neu) |
| 4 | elite_shooter | elite tracked turret robot with gold armor and a triple blaster | Elite Schütze | – (neu) |
| 5 | elite_brute | elite heavy brawler robot with gold armor and huge hydraulic fists | Elite Brute | – (neu) |
| 6 | nightmare_scout | corrupted dark purple version of a small wheeled drone robot with glowing magenta cracks | Albtraum-Variante | – (neu) |
| 7 | nightmare_brute | corrupted dark purple heavy robot with glowing magenta cracks and spikes | Albtraum-Variante | – (neu) |
| 8 | loot_drone | small gold flying cargo drone carrying a glowing crate, propellers | Beutedrohne | enemy_carrier |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: hostile construction robots and their elite versions. Facing: every robot faces left.
Cells in reading order (left to right, top row first):
1. bulky bulldozer robot with a riveted front blade and red warning lights
2. hovering support drone with a wrench arm and a green repair beam emitter
3. elite version of a small fast wheeled drone robot, gold armor plates, glowing orange core
4. elite tracked turret robot with gold armor and a triple blaster
5. elite heavy brawler robot with gold armor and huge hydraulic fists
6. corrupted dark purple version of a small wheeled drone robot with glowing magenta cracks
7. corrupted dark purple heavy robot with glowing magenta cracks and spikes
8. small gold flying cargo drone carrying a glowing crate, propellers
```

## Blatt 02 · Regions-Gebäude  (Priorität A)

- Raster **3×2** · Perspektive: 3/4-Draufsicht, neutral · Palette: Weltobjekte: gedeckte Materialfarben (Rost #b8643a, Holz #a8743f, Beton #8d94a3, Metall #6f7b94) + 1 Signalfarbe
- Datei: `art/incoming/wave02_sheet02.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | frost_tower | frozen industrial cooling tower covered in ice and icicles, cyan lights | Frost-Gebäude | FROST_TOWER_ART |
| 2 | frost_relay | heat relay pylon glowing orange inside a block of ice | Frost-Relais | FROST_RELAY_ART |
| 3 | magma_tower | volcanic foundry tower with lava pouring from vents, dark basalt and orange glow | Magma-Gebäude | – (neu) |
| 4 | magma_smelter | giant smelting crucible building tilted, molten metal glow | Magma-Schmelze | – (neu) |
| 5 | harbor_crane | harbor container crane base with yellow steel legs | Hafenkran | – (neu) |
| 6 | reactor_tower | reactor cooling tower with glowing green core rings and pipes | Reaktorturm | – (neu) |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 6 separate objects in a strict 3 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: large destructible region landmark buildings. Facing: neutral 3/4 view.
Cells in reading order (left to right, top row first):
1. frozen industrial cooling tower covered in ice and icicles, cyan lights
2. heat relay pylon glowing orange inside a block of ice
3. volcanic foundry tower with lava pouring from vents, dark basalt and orange glow
4. giant smelting crucible building tilted, molten metal glow
5. harbor container crane base with yellow steel legs
6. reactor cooling tower with glowing green core rings and pipes
```

## Blatt 03 · Props Reaktor & Hafen  (Priorität B)

- Raster **4×2** · Perspektive: 3/4-Draufsicht · Palette: Weltobjekte: gedeckte Materialfarben (Rost #b8643a, Holz #a8743f, Beton #8d94a3, Metall #6f7b94) + 1 Signalfarbe
- Datei: `art/incoming/wave02_sheet03.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | prop_console | reactor control console with green screens glow | Reaktor-Prop | console |
| 2 | prop_coolant | coolant canister tank with blue liquid window | Reaktor-Prop | coolant |
| 3 | prop_reactor_core | small reactor core cylinder with glowing green rings | Reaktor-Prop | reactor_core |
| 4 | prop_cables | bundle of thick industrial cables on a spool | Reaktor-Prop | cables |
| 5 | prop_shipping_crate | small blue shipping container crate | Hafen-Prop | shipping_crate |
| 6 | prop_bollard | iron mooring bollard with rope | Hafen-Prop | bollard |
| 7 | prop_buoy | red and white harbor buoy lying on its side | Hafen-Prop | buoy |
| 8 | prop_truck | yellow cargo truck with a container, facing right | Transporter | truck |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: destructible reactor and harbor objects. Facing: neutral 3/4 view.
Cells in reading order (left to right, top row first):
1. reactor control console with green screens glow
2. coolant canister tank with blue liquid window
3. small reactor core cylinder with glowing green rings
4. bundle of thick industrial cables on a spool
5. small blue shipping container crate
6. iron mooring bollard with rope
7. red and white harbor buoy lying on its side
8. yellow cargo truck with a container, facing right
```

## Blatt 04 · Props Frost & Magma  (Priorität B)

- Raster **4×2** · Perspektive: 3/4-Draufsicht · Palette: Weltobjekte: gedeckte Materialfarben (Rost #b8643a, Holz #a8743f, Beton #8d94a3, Metall #6f7b94) + 1 Signalfarbe
- Datei: `art/incoming/wave02_sheet04.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | prop_ice_crate | metal crate frozen in a block of ice | Frost-Prop | – (neu) |
| 2 | prop_frozen_barrel | barrel covered with frost and icicles | Frost-Prop | – (neu) |
| 3 | prop_ice_crystal | cluster of sharp blue ice crystals | Frost-Prop | – (neu) |
| 4 | prop_snow_generator | snow-covered generator with a frozen fan | Frost-Prop | – (neu) |
| 5 | prop_lava_rock | cracked basalt boulder with glowing lava veins | Magma-Prop | – (neu) |
| 6 | prop_slag_cart | mine cart full of glowing molten slag | Magma-Prop | – (neu) |
| 7 | prop_heat_vent | volcanic floor vent spewing orange heat haze | Magma-Prop / Vent | vent |
| 8 | prop_ingot_stack | stack of glowing hot metal ingots | Magma-Prop | – (neu) |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: destructible frozen and volcanic objects. Facing: neutral 3/4 view.
Cells in reading order (left to right, top row first):
1. metal crate frozen in a block of ice
2. barrel covered with frost and icicles
3. cluster of sharp blue ice crystals
4. snow-covered generator with a frozen fan
5. cracked basalt boulder with glowing lava veins
6. mine cart full of glowing molten slag
7. volcanic floor vent spewing orange heat haze
8. stack of glowing hot metal ingots
```

## Blatt 05 · Material-Objekte  (Priorität A)

- Raster **4×2** · Perspektive: 3/4-Draufsicht · Palette: Weltobjekte: gedeckte Materialfarben (Rost #b8643a, Holz #a8743f, Beton #8d94a3, Metall #6f7b94) + 1 Signalfarbe
- Datei: `art/incoming/wave02_sheet05.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | mat_explosive_crate | red crate with a yellow-black explosive warning flame symbol, no text | Explosiv | explosive |
| 2 | mat_fuel_barrel | red fuel barrel with a flame symbol, leaking | Explosiv | barrel |
| 3 | mat_battery_bank | large battery pack with blue electric sparks and a lightning symbol | Elektrisch | battery |
| 4 | mat_tesla_coil | small tesla coil with crackling blue arcs | Elektrisch | – (neu) |
| 5 | mat_engine_block | massive grey engine block, very heavy looking | Schwer | engine |
| 6 | mat_steel_dumpster | dented heavy steel dumpster | Schwer | dumpster |
| 7 | mat_glass_tank | fragile glass tank with green liquid and cracks | Zerbrechlich | soda |
| 8 | mat_vending_machine | cracked vending machine with glowing glass front | Zerbrechlich | – (neu) |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: destructible objects that clearly show their material: explosive, electric, heavy, fragile. Facing: neutral 3/4 view.
Cells in reading order (left to right, top row first):
1. red crate with a yellow-black explosive warning flame symbol, no text
2. red fuel barrel with a flame symbol, leaking
3. large battery pack with blue electric sparks and a lightning symbol
4. small tesla coil with crackling blue arcs
5. massive grey engine block, very heavy looking
6. dented heavy steel dumpster
7. fragile glass tank with green liquid and cracks
8. cracked vending machine with glowing glass front
```

## Blatt 06 · Abenteuer-Kartenknoten  (Priorität A)

- Raster **4×2** · Perspektive: Frontal, runde Abzeichen · Palette: UI-Icons: Spielfamilien-Farben Grün/Gold/Blau/Lila/Rot, weißer Glanz, dunkle Kontur
- Datei: `art/incoming/wave02_sheet06.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | node_fight | round metal badge with crossed swords symbol, blue rim | Kampf | – (neu) |
| 2 | node_elite | round metal badge with a red skull with horns, red rim | Elite | – (neu) |
| 3 | node_rest | round metal badge with a green wrench and heart, green rim | Rast | – (neu) |
| 4 | node_forge | round metal badge with a glowing anvil and hammer, gold rim | Schmiede | – (neu) |
| 5 | node_treasure | round metal badge with an open treasure chest and coins, purple rim | Schatz | – (neu) |
| 6 | node_boss | large round badge with a menacing robot boss face, red and black rim | Boss | – (neu) |
| 7 | node_current | glowing cyan location pin marker | Aktuelle Position | – (neu) |
| 8 | node_locked | dark grey round badge with a padlock | Unerreichbar | – (neu) |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: round map node badges for a branching adventure route. Facing: front view icons.
Cells in reading order (left to right, top row first):
1. round metal badge with crossed swords symbol, blue rim
2. round metal badge with a red skull with horns, red rim
3. round metal badge with a green wrench and heart, green rim
4. round metal badge with a glowing anvil and hammer, gold rim
5. round metal badge with an open treasure chest and coins, purple rim
6. large round badge with a menacing robot boss face, red and black rim
7. glowing cyan location pin marker
8. dark grey round badge with a padlock
```

## Blatt 07 · Modus-Kartenbilder  (Priorität A)

- Raster **3×2** · Perspektive: 3/4, dramatisch · Palette: Boss: Rot #ff5d62, Lila #9b6dff, dunkles Metall #2a3146, Weltakzent je Boss
- Datei: `art/incoming/wave02_sheet07.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | mode_adventure | a winding route on a mini map with flags and a robot mech marching | Abenteuer | – (neu) |
| 2 | mode_boss_hunt | five boss machine silhouettes lined up behind a crosshair | Bossjagd | – (neu) |
| 3 | mode_survival | robot mech surrounded by a ring of enemy robots with an hourglass | Überleben | – (neu) |
| 4 | mode_endless | a giant mech climbing an endless spiral of growing arenas | Endlos | – (neu) |
| 5 | mode_daily | calendar-like metal plate with a glowing star and a robot fist | Täglich | – (neu) |
| 6 | mode_grand | convoy of supply crates and a mech on a long road toward a volcano | Großexpedition | – (neu) |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 6 separate objects in a strict 3 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: hero illustrations for game mode cards, each a small dramatic scene object. Facing: three-quarter view.
Cells in reading order (left to right, top row first):
1. a winding route on a mini map with flags and a robot mech marching
2. five boss machine silhouettes lined up behind a crosshair
3. robot mech surrounded by a ring of enemy robots with an hourglass
4. a giant mech climbing an endless spiral of growing arenas
5. calendar-like metal plate with a glowing star and a robot fist
6. convoy of supply crates and a mech on a long road toward a volcano
```

## Blatt 08 · HUD-Steuerung  (Priorität A)

- Raster **4×2** · Perspektive: Frontal · Palette: UI-Icons: Spielfamilien-Farben Grün/Gold/Blau/Lila/Rot, weißer Glanz, dunkle Kontur
- Datei: `art/incoming/wave02_sheet08.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | hud_joystick_base | round translucent metal joystick base ring with four direction notches | Joystick-Ring | – (neu) |
| 2 | hud_joystick_knob | round chunky joystick knob, cyan glow center | Joystick-Knopf | – (neu) |
| 3 | hud_btn_dash | round action button with a forward double-arrow dash symbol, blue | Dash | – (neu) |
| 4 | hud_btn_pulse | round action button with a radiating shockwave ring symbol, purple | Impuls | – (neu) |
| 5 | hud_btn_overdrive | round action button with a flaming lightning bolt symbol, orange | Overdrive | – (neu) |
| 6 | hud_btn_pause | round button with a pause symbol (two bars), dark steel | Pause | – (neu) |
| 7 | chest_open | open treasure chest with golden light beams shooting out | Truhe offen | – (neu) |
| 8 | chest_mythic | ornate mythic chest in red and gold with floating runes | Mythische Truhe | – (neu) |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: mobile game touch controls and action buttons. Facing: front view.
Cells in reading order (left to right, top row first):
1. round translucent metal joystick base ring with four direction notches
2. round chunky joystick knob, cyan glow center
3. round action button with a forward double-arrow dash symbol, blue
4. round action button with a radiating shockwave ring symbol, purple
5. round action button with a flaming lightning bolt symbol, orange
6. round button with a pause symbol (two bars), dark steel
7. open treasure chest with golden light beams shooting out
8. ornate mythic chest in red and gold with floating runes
```

## Blatt 09 · Herausforderungs- & Stufen-Icons  (Priorität A)

- Raster **4×2** · Perspektive: Frontal · Palette: UI-Icons: Spielfamilien-Farben Grün/Gold/Blau/Lila/Rot, weißer Glanz, dunkle Kontur
- Datei: `art/incoming/wave02_sheet09.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | icon_expert | silver shield with one star | Experte | – (neu) |
| 2 | icon_hardcore | cracked red shield with a skull | Hardcore | – (neu) |
| 3 | icon_nightmare | dark purple shield with glowing horned demon eyes | Albtraum | – (neu) |
| 4 | icon_blitz | yellow lightning bolt inside a stopwatch | Blitz | – (neu) |
| 5 | icon_chain | three linked explosions forming a chain | Kettenreaktion | – (neu) |
| 6 | icon_pity | glowing purple star inside a gear-shaped progress ring | Truhen-Garantie | – (neu) |
| 7 | medal_bronze | bronze medal with a gear emblem and ribbon | Medaille | – (neu) |
| 8 | medal_gold | gold medal with a crown emblem and ribbon | Medaille | – (neu) |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 8 separate objects in a strict 4 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: mobile game challenge and difficulty icons. Facing: front view icons.
Cells in reading order (left to right, top row first):
1. silver shield with one star
2. cracked red shield with a skull
3. dark purple shield with glowing horned demon eyes
4. yellow lightning bolt inside a stopwatch
5. three linked explosions forming a chain
6. glowing purple star inside a gear-shaped progress ring
7. bronze medal with a gear emblem and ribbon
8. gold medal with a crown emblem and ribbon
```

## Blatt 10 · Bossmaterialien  (Priorität B)

- Raster **3×2** · Perspektive: Frontal leicht gekippt · Palette: Beute: Gold #ffb52e, Blau #3d9bff, Lila #9b6dff, Grün #3fd174, helle Glanzpunkte
- Datei: `art/incoming/wave02_sheet10.png`

| Pos | Name | Motiv | Zweck | ersetzt |
|---|---|---|---|---|
| 1 | core_colossus | rusty iron power core in a clawed metal setting, orange glow | Bossmaterial Koloss | – (neu) |
| 2 | core_sentinel | green reactor power core in a clawed setting | Bossmaterial Wächter | – (neu) |
| 3 | core_leviathan | deep blue sea-glass power core in a clawed setting | Bossmaterial Leviathan | – (neu) |
| 4 | core_frost | icy cyan crystal power core in a clawed setting | Bossmaterial Frost | – (neu) |
| 5 | core_magma | molten orange lava power core in a clawed setting | Bossmaterial Magma | – (neu) |
| 6 | core_overlord | dark purple and gold void power core with lightning | Bossmaterial Overlord | – (neu) |

**Prompt:**

```
Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees (three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, no border lines between cells.
Arrange exactly 6 separate objects in a strict 3 columns x 2 rows grid on a 1536x1024 canvas. Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or overlaps a cell edge, all objects at a consistent scale. Background: fully transparent background (PNG with alpha).
Theme of this sheet: rare boss crafting materials, one glowing core per boss. Facing: front view, slightly tilted.
Cells in reading order (left to right, top row first):
1. rusty iron power core in a clawed metal setting, orange glow
2. green reactor power core in a clawed setting
3. deep blue sea-glass power core in a clawed setting
4. icy cyan crystal power core in a clawed setting
5. molten orange lava power core in a clawed setting
6. dark purple and gold void power core with lightning
```

## Einzelbilder

### floor_scrapyard · 1024 px

```
Detailed stylized cartoon game art in a gritty industrial sci-fi look, soft cel shading, light from the top-left, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame. seamless tileable ground texture seen from top-down: cracked dirt with scattered rust flakes, oil stains, tiny bolts.
```

### floor_reactor · 1024 px

```
Detailed stylized cartoon game art in a gritty industrial sci-fi look, soft cel shading, light from the top-left, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame. seamless tileable ground texture seen from top-down: dark metal floor plates with green glowing seams and rivets.
```

### floor_harbor · 1024 px

```
Detailed stylized cartoon game art in a gritty industrial sci-fi look, soft cel shading, light from the top-left, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame. seamless tileable ground texture seen from top-down: worn concrete dock with faded yellow lines, no text.
```

### floor_frost · 1024 px

```
Detailed stylized cartoon game art in a gritty industrial sci-fi look, soft cel shading, light from the top-left, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame. seamless tileable ground texture seen from top-down: frosted metal grating with patches of snow and ice.
```

### floor_magma · 1024 px

```
Detailed stylized cartoon game art in a gritty industrial sci-fi look, soft cel shading, light from the top-left, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame. seamless tileable ground texture seen from top-down: dark basalt with thin glowing lava cracks.
```

### app_icon · 1024 px

```
Detailed stylized cartoon game art in a gritty industrial sci-fi look, soft cel shading, light from the top-left, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame. app icon: the red robot mech (stage 2) crushing a crate, explosion behind, bold and readable at small size, square, full-bleed background in dark navy with orange glow, no text.
```

### store_feature · 1024x500 px

```
Detailed stylized cartoon game art in a gritty industrial sci-fi look, soft cel shading, light from the top-left, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame. wide promo banner: the red robot mech eating a scrapyard, giant boss machine in the background, explosions and flying debris, dramatic lighting, leave the left third calm for a title added later, no text.
```
