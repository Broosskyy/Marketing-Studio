#!/usr/bin/env python3
"""Single source for asset-wave specs.

Writes docs/assets/welle_01.json (read by tools/asset_pipeline.py) and
docs/assets/WELLE_01.md (sheet specs + image prompts for the art team).
Run: python3 tools/wave_specs.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHEET_PX = (1536, 1024)  # 3:2 landscape, the native ChatGPT image size

STYLE = ("Detailed stylized cartoon game art for a mobile action game in a gritty industrial sci-fi look (worn painted metal, rust, rivets, yellow-black hazard stripes, glowing cyan lights), top-down view tilted about 30 degrees "
         "(three-quarter top view), chunky readable silhouettes, thick dark navy outline (#0d1424) around every object, "
         "soft cel shading with two tones plus one highlight, light coming from the top-left, small soft contact shadow "
         "under each object, saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame, "
         "no border lines between cells")
GRID_RULE = ("Arrange exactly {n} separate objects in a strict {c} columns x {r} rows grid on a {w}x{h} canvas. "
             "Every object is centered in its own equal cell with about 10 percent empty margin, nothing touches or "
             "overlaps a cell edge, all objects at a consistent scale. Background: {bg}.")
BG_ALPHA = "fully transparent background (PNG with alpha)"
BG_KEY = "flat solid pure magenta #FF00FF background, no gradient, no shadow on the background"

PAL = {
    "player": "Spieler: je Stufe eigene Lackfarbe (MK1 Stahlblau #4a6f8f, MK2 Rot #c8452f, MK3 Gelb #f2b62a, MK4 Weiß-Rot #e8e4dc/#c8452f, MK5 Grün #3fd174, MK6 Lila-Gold #9b6dff/#ffb52e); immer cyan leuchtendes Visier #5ff2ff + Warnstreifen",
    "enemy": "Gegner: Rot #ff5d62 / #b3263a, Stahlgrau #5b6680, Glow-Augen Orange #ff9a3c",
    "boss": "Boss: Rot #ff5d62, Lila #9b6dff, dunkles Metall #2a3146, Weltakzent je Boss",
    "prop": "Weltobjekte: gedeckte Materialfarben (Rost #b8643a, Holz #a8743f, Beton #8d94a3, Metall #6f7b94) + 1 Signalfarbe",
    "loot": "Beute: Gold #ffb52e, Blau #3d9bff, Lila #9b6dff, Grün #3fd174, helle Glanzpunkte",
    "fx": "Effekte: Weiß-Gelb Kern #fff6c8, Orange #ff9a3c, Rot #ff5d62; Frost #8fe3ff; Rauch #5b6680 halbtransparent",
    "ui": "UI-Icons: Spielfamilien-Farben Grün/Gold/Blau/Lila/Rot, weißer Glanz, dunkle Kontur",
}

def a(slot, name, motif, facing, res, folder, purpose, mode, replaces, anchor, coll, special=""):
    return dict(slot=slot, name=name, motif=motif, facing=facing, res=res, folder=folder, purpose=purpose,
                mode=mode, replaces=replaces, anchor=anchor, collision=coll, special=special)

SHEETS = [
  dict(no=1, title="Spieler-Mech Evolution", grid=(4, 2), pal="player", persp="3/4-Draufsicht, Mech schaut nach rechts",
       ref="Rundlicher Kampf-Mech, Spielzeug-Robustheit, große Schulterpanzer", prio="A", assets=[
    a(1, "player_mk1", "small round steel-blue robot mech with a cyan glowing visor, stubby arms, hazard stripes on the chest", "rechts", 512, "art/wave01/player", "Spieler Stufe 1", "World Eater (alle)", "art/world_eater/player_mk1.webp", "Mitte unten (0.5, 0.85)", "Kreis r=0.32"),
    a(2, "player_mk2", "same robot grown bulkier, red paint, armored shoulders, cyan visor, red chevron stripes", "rechts", 512, "art/wave01/player", "Spieler Stufe 2", "World Eater", "art/world_eater/player_mk2.webp", "(0.5, 0.85)", "Kreis r=0.34"),
    a(3, "player_mk3", "heavy yellow mech with a lightning bolt emblem on the chest plate, big fists, cyan visor", "rechts", 512, "art/wave01/player", "Spieler Stufe 3", "World Eater", "art/world_eater/player_mk3.webp", "(0.5, 0.85)", "Kreis r=0.36"),
    a(4, "player_mk4", "titan mech in white and red armor, huge spiked shoulder pads, cyan visor, glowing chest vents", "rechts", 512, "art/wave01/player", "Spieler Stufe 4", "World Eater", "art/world_eater/player_mk4.webp", "(0.5, 0.85)", "Kreis r=0.38"),
    a(5, "player_mk5", "colossal green-armored walking fortress mech, four legs, twin shredder jaws, cyan visor", "rechts", 512, "art/wave01/player", "Spieler Stufe 5 (Endless ab Sektor 4)", "World Eater Endless", "– (neu)", "(0.5, 0.85)", "Kreis r=0.40"),
    a(6, "player_mk6", "world-eater apex form, planet-crusher mech with a glowing maw and orbiting debris rings", "rechts", 512, "art/wave01/player", "Spieler Stufe 6 (Endless ab Sektor 8)", "World Eater Endless", "– (neu)", "(0.5, 0.85)", "Kreis r=0.42"),
    a(7, "player_dash", "the red mech (stage 2) in a forward ramming lunge pose with speed streaks and dust behind it", "rechts", 512, "art/wave01/player", "Dash-Pose", "World Eater", "art/world_eater/dash_00..03 (Pose statt Animation)", "(0.5, 0.85)", "keine (Pose)", "Speed-Streaks Teil des Objekts"),
    a(8, "player_hit", "the red mech (stage 2) recoiling from a hit, sparks flying, one leg lifted", "rechts", 512, "art/wave01/player", "Treffer-Pose", "World Eater", "– (bisher nur Farbblitz)", "(0.5, 0.85)", "keine (Pose)"),
  ]),
  dict(no=2, title="Basisgegner", grid=(4, 2), pal="enemy", persp="3/4-Draufsicht, Gegner schauen nach links (zum Spieler)",
       ref="Feindliche Bauroboter, kantiger als der Spieler, rote Signallichter", prio="A", assets=[
    a(1, "enemy_scout", "small fast wheeled drone robot with one red eye", "links", 384, "art/wave01/enemies", "Schneller Nahkämpfer", "World Eater", "art/world_eater/scout.webp", "(0.5, 0.8)", "Kreis r=0.30"),
    a(2, "enemy_shooter", "turret robot on tracks with a twin blaster", "links", 384, "art/wave01/enemies", "Fernkämpfer", "World Eater", "art/world_eater/shooter.webp", "(0.5, 0.8)", "Kreis r=0.32"),
    a(3, "enemy_heavy", "bulky bulldozer robot with a riveted front blade", "links", 384, "art/wave01/enemies", "Tank", "World Eater", "art/world_eater/heavy.webp", "(0.5, 0.8)", "Kreis r=0.36"),
    a(4, "enemy_shield_guard", "robot holding a large hexagonal energy shield", "links", 384, "art/wave01/enemies", "Schildwache", "World Eater", "art/expansion_v070/shield_guard.svg", "(0.5, 0.8)", "Kreis r=0.34"),
    a(5, "enemy_mortar", "squat artillery robot with an upward mortar tube", "links", 384, "art/wave01/enemies", "Mörser", "World Eater", "art/expansion_v070/mortar_unit.svg", "(0.5, 0.8)", "Kreis r=0.32"),
    a(6, "enemy_swarm", "tiny insect-like hovering drone", "links", 384, "art/wave01/enemies", "Schwarm (neu)", "World Eater / Endless", "– (neu)", "(0.5, 0.7)", "Kreis r=0.22"),
    a(7, "enemy_bomber", "round walking bomb robot with a lit fuse antenna", "links", 384, "art/wave01/enemies", "Kamikaze (neu)", "World Eater", "– (neu)", "(0.5, 0.8)", "Kreis r=0.28"),
    a(8, "enemy_repair", "support drone with a wrench arm and a green repair beam emitter", "links", 384, "art/wave01/enemies", "Reparaturdrohne", "World Eater Reaktor", "art/world_eater/repair.webp", "(0.5, 0.7)", "Kreis r=0.26"),
  ]),
  dict(no=3, title="Bosse I", grid=(3, 2), pal="boss", persp="3/4-Draufsicht, frontal leicht nach links",
       ref="Riesenmaschinen, bedrohlich aber cartoonhaft, klar lesbarer Schwachpunkt (leuchtender Kern)", prio="A", assets=[
    a(1, "boss_colossus", "giant iron colossus made of scrap metal, rusty, glowing red chest core", "links", 512, "art/wave01/bosses", "Boss Schrottplatz", "World Eater", "art/world_eater/colossus.webp", "(0.5, 0.88)", "Kreis r=0.42"),
    a(2, "boss_sentinel", "reactor sentinel, tall robot with energy coils and a blue-violet reactor core", "links", 512, "art/wave01/bosses", "Boss Reaktor", "World Eater", "art/world_eater/sentinel.webp", "(0.5, 0.88)", "Kreis r=0.40"),
    a(3, "boss_leviathan", "harbor leviathan, crab-like crane machine with container claws", "links", 512, "art/wave01/bosses", "Boss Hafen", "World Eater", "art/world_eater/leviathan.webp", "(0.5, 0.88)", "Kreis r=0.44"),
    a(4, "boss_frost_warden", "frost warden, armored ice-crystal golem machine with frosty vents", "links", 512, "art/wave01/bosses", "Boss Frost", "World Eater", "art/arena_v060/frost_warden.svg", "(0.5, 0.88)", "Kreis r=0.42"),
    a(5, "boss_magma_titan", "magma titan, forge machine with lava cracks and molten hammer arms", "links", 512, "art/wave01/bosses", "Boss Magma", "World Eater", "art/arena_v062/magma_titan.svg", "(0.5, 0.88)", "Kreis r=0.44"),
    a(6, "boss_vault_keeper", "armored treasure vault robot with a golden safe door belly", "links", 512, "art/wave01/bosses", "Tresor-Miniboss (neu)", "World Eater / Boss Hunt", "– (bisher Kreis)", "(0.5, 0.88)", "Kreis r=0.38"),
  ]),
  dict(no=4, title="Zerstörbares · Schrottplatz", grid=(4, 2), pal="prop", persp="3/4-Draufsicht, keine Blickrichtung",
       ref="Gemütlich-chaotischer Schrott, gut erkennbare Formen", prio="A", assets=[
    a(1, "prop_crate", "wooden crate with metal corners", "–", 256, "art/wave01/props", "Kleinkram", "World Eater / Classic", "world_props.webp Zelle crate", "(0.5, 0.8)", "Rechteck 0.7x0.5"),
    a(2, "prop_barrel_explosive", "red explosive barrel with a hazard stripe (no symbols)", "–", 256, "art/wave01/props", "Kettenreaktion", "World Eater", "world_props.webp barrel", "(0.5, 0.85)", "Kreis r=0.28", "Rot als Gefahrensignal"),
    a(3, "prop_car_wreck", "rusty flattened car wreck", "–", 384, "art/wave01/props", "Fahrzeug", "World Eater", "world_props.webp car", "(0.5, 0.75)", "Rechteck 0.85x0.5"),
    a(4, "prop_scrap_pile", "pile of scrap metal, pipes and gears", "–", 256, "art/wave01/props", "Kleinkram", "World Eater", "junk_variants.webp", "(0.5, 0.8)", "Kreis r=0.35"),
    a(5, "prop_tire_stack", "stack of three old tires", "–", 256, "art/wave01/props", "Kleinkram", "World Eater", "world_props.webp tires", "(0.5, 0.85)", "Kreis r=0.28"),
    a(6, "prop_fridge", "dented old fridge lying slightly tilted", "–", 256, "art/wave01/props", "Kleinkram", "World Eater / Classic", "objects.webp", "(0.5, 0.85)", "Rechteck 0.5x0.4"),
    a(7, "prop_container_small", "small rusty shipping container", "–", 384, "art/wave01/props", "Mittelgroß", "World Eater", "world_props.webp container", "(0.5, 0.75)", "Rechteck 0.9x0.5"),
    a(8, "prop_crusher", "scrapyard car crusher machine", "–", 384, "art/wave01/props", "Mittelgroß", "World Eater", "– (neu)", "(0.5, 0.75)", "Rechteck 0.85x0.6"),
  ]),
  dict(no=5, title="Zerstörbares · Industrie & Hafen", grid=(4, 2), pal="prop", persp="3/4-Draufsicht",
       ref="Industrieanlagen, Signalfarben Gelb/Schwarz ohne Text", prio="A", assets=[
    a(1, "prop_truck", "yellow cargo truck", "rechts", 384, "art/wave01/props", "Fahrzeug", "World Eater Hafen", "art/world_eater/truck.webp", "(0.5, 0.75)", "Rechteck 0.9x0.45"),
    a(2, "prop_container_stack", "two stacked blue shipping containers", "–", 384, "art/wave01/props", "Gebäude-klein", "World Eater Hafen", "world_structures.webp", "(0.5, 0.75)", "Rechteck 0.9x0.55"),
    a(3, "prop_fuel_tank", "round white fuel tank with a pipe ladder", "–", 384, "art/wave01/props", "Kettenreaktion", "World Eater", "– (neu)", "(0.5, 0.8)", "Kreis r=0.38"),
    a(4, "prop_forklift", "orange forklift", "rechts", 256, "art/wave01/props", "Fahrzeug", "World Eater Hafen", "– (neu)", "(0.5, 0.8)", "Rechteck 0.6x0.45"),
    a(5, "prop_generator", "humming power generator box with cables", "–", 256, "art/wave01/props", "Energiequelle", "World Eater Reaktor", "art/world_eater/vent.webp", "(0.5, 0.8)", "Rechteck 0.6x0.45"),
    a(6, "prop_pipe_stack", "stack of large steel pipes", "–", 256, "art/wave01/props", "Kleinkram", "World Eater", "– (neu)", "(0.5, 0.8)", "Rechteck 0.8x0.4"),
    a(7, "prop_crate_pallet", "pallet with plastic-wrapped crates", "–", 256, "art/wave01/props", "Kleinkram", "World Eater", "– (neu)", "(0.5, 0.8)", "Rechteck 0.7x0.5"),
    a(8, "prop_dock_crane", "small dock crane base with an arm", "–", 384, "art/wave01/props", "Mittelgroß", "World Eater Hafen", "– (neu)", "(0.5, 0.85)", "Kreis r=0.40"),
  ]),
  dict(no=6, title="Große Gebäude", grid=(3, 2), pal="prop", persp="3/4-Draufsicht",
       ref="Gebäude als Endziel einer Runde, sichtbar größer und massiver", prio="B", assets=[
    a(1, "building_factory", "brick factory hall with a smokestack", "–", 512, "art/wave01/buildings", "Großziel Schrottplatz", "World Eater", "world_structures.webp", "(0.5, 0.82)", "Rechteck 0.9x0.6"),
    a(2, "building_reactor", "reactor dome building with cooling fins and a cyan glow", "–", 512, "art/wave01/buildings", "Großziel Reaktor", "World Eater", "world_structures.webp", "(0.5, 0.82)", "Kreis r=0.44"),
    a(3, "building_warehouse", "harbor warehouse with a big roll door", "–", 512, "art/wave01/buildings", "Großziel Hafen", "World Eater", "world_structures.webp", "(0.5, 0.82)", "Rechteck 0.9x0.6"),
    a(4, "building_frost_tower", "frozen foundry tower covered in ice crystals", "–", 512, "art/wave01/buildings", "Großziel Frost", "World Eater", "art/arena_v060/frost_tower.svg", "(0.5, 0.85)", "Kreis r=0.38"),
    a(5, "building_magma_tower", "forge tower with molten lava channels", "–", 512, "art/wave01/buildings", "Großziel Magma", "World Eater", "art/arena_v062/magma_tower.svg", "(0.5, 0.85)", "Kreis r=0.38"),
    a(6, "building_fortress", "fortified gate bunker with armored walls", "–", 512, "art/wave01/buildings", "Endless Festung", "World Eater Endless", "– (neu)", "(0.5, 0.82)", "Rechteck 0.95x0.65"),
  ]),
  dict(no=7, title="Beute & Pickups", grid=(4, 2), pal="loot", persp="leicht schräg, frontal",
       ref="Glänzend, verlockend, sofort erkennbar auf dunklem Boden", prio="A", assets=[
    a(1, "loot_energy", "glowing green energy cell", "–", 256, "art/wave01/loot", "Energie-Pickup", "World Eater", "art/world_eater/loot_energy.webp", "Mitte (0.5, 0.5)", "Kreis r=0.30"),
    a(2, "loot_coin", "big shiny gold coin with an embossed gear", "–", 256, "art/wave01/loot", "Münzen", "alle", "rewards.webp", "(0.5, 0.5)", "Kreis r=0.30"),
    a(3, "loot_crystal", "cluster of blue-violet crystals", "–", 256, "art/wave01/loot", "Kristalle", "alle", "rewards.webp", "(0.5, 0.6)", "Kreis r=0.30"),
    a(4, "loot_scrap", "bundle of shiny scrap bolts and plates", "–", 256, "art/wave01/loot", "Schrott", "alle", "rewards.webp", "(0.5, 0.6)", "Kreis r=0.30"),
    a(5, "loot_chest_common", "sturdy metal loot chest, closed", "–", 256, "art/wave01/loot", "Truhe normal", "alle", "rewards.webp", "(0.5, 0.75)", "–"),
    a(6, "loot_chest_epic", "ornate purple-gold loot chest, closed, glowing seams", "–", 256, "art/wave01/loot", "Truhe episch", "alle", "rewards.webp", "(0.5, 0.75)", "–"),
    a(7, "loot_repair", "green repair kit canister with a wrench", "–", 256, "art/wave01/loot", "Heilung", "World Eater", "art/world_eater/repair.webp", "(0.5, 0.6)", "Kreis r=0.28"),
    a(8, "loot_magnet", "horseshoe magnet power-up with blue sparks", "–", 256, "art/wave01/loot", "Magnet-Pickup (neu)", "World Eater", "– (neu)", "(0.5, 0.55)", "Kreis r=0.28"),
  ]),
  dict(no=8, title="Kampfeffekte", grid=(4, 2), pal="fx", persp="Draufsicht, radial",
       ref="Kräftige Cartoon-Explosionen, klare Formen, keine Fotorealistik", prio="B", assets=[
    a(1, "fx_explosion_small", "small cartoon explosion puff", "–", 256, "art/wave01/fx", "Treffer", "alle", "combat_fx.webp", "(0.5, 0.5)", "– (Effekt, 1 Frame, Code skaliert/blendet)", "weiche Ränder erlaubt"),
    a(2, "fx_explosion_big", "big cartoon fireball explosion with debris", "–", 384, "art/wave01/fx", "Gebäudezerstörung", "alle", "blast_00..11.webp", "(0.5, 0.5)", "– (Effekt)"),
    a(3, "fx_shockwave", "circular white-blue shockwave ring, top-down", "–", 384, "art/wave01/fx", "Schockwelle", "World Eater", "combat_fx.webp", "(0.5, 0.5)", "– (Effekt)", "Ring, Mitte leer"),
    a(4, "fx_sparks", "burst of yellow metal sparks", "–", 256, "art/wave01/fx", "Metalltreffer", "alle", "combat_fx.webp", "(0.5, 0.5)", "– (Effekt)"),
    a(5, "fx_debris", "scattered chunks of rubble and metal pieces", "–", 256, "art/wave01/fx", "Trümmer", "alle", "effects.webp", "(0.5, 0.5)", "– (Effekt)"),
    a(6, "fx_smoke", "soft grey cartoon smoke puff", "–", 256, "art/wave01/fx", "Rauch", "alle", "combat_fx.webp", "(0.5, 0.5)", "– (Effekt)", "halbtransparent"),
    a(7, "fx_frost_burst", "icy crystal burst with frost shards", "–", 256, "art/wave01/fx", "Frost-Element", "World Eater", "– (neu)", "(0.5, 0.5)", "– (Effekt)"),
    a(8, "fx_electric", "crackling electric arc burst, cyan", "–", 256, "art/wave01/fx", "Elektro-Element", "World Eater", "– (neu)", "(0.5, 0.5)", "– (Effekt)"),
  ]),
  dict(no=9, title="UI-Icons · Upgrades", grid=(4, 2), pal="ui", persp="frontal, Icon-Stil",
       ref="Mobile-Game-Icons, dick, glänzend, lesbar bei 48 px", prio="A", assets=[
    a(1, "icon_damage", "crossed metal fists with impact spark", "–", 256, "art/wave01/icons", "Upgrade Schaden", "World Eater / Werkstatt", "ui_icons.webp", "(0.5, 0.5)", "–"),
    a(2, "icon_speed", "winged boot made of metal", "–", 256, "art/wave01/icons", "Upgrade Tempo", "World Eater / Werkstatt", "ui_icons.webp", "(0.5, 0.5)", "–"),
    a(3, "icon_energy", "lightning bolt battery", "–", 256, "art/wave01/icons", "Upgrade Energie", "World Eater / Werkstatt", "ui_icons.webp", "(0.5, 0.5)", "–"),
    a(4, "icon_radius", "expanding concentric target rings", "–", 256, "art/wave01/icons", "Upgrade Radius", "World Eater", "ui_icons.webp", "(0.5, 0.5)", "–"),
    a(5, "icon_magnet", "red-silver horseshoe magnet", "–", 256, "art/wave01/icons", "Upgrade Magnet", "World Eater", "ui_icons.webp", "(0.5, 0.5)", "–"),
    a(6, "icon_drone", "small helper drone with propellers", "–", 256, "art/wave01/icons", "Upgrade Drohne", "World Eater", "ui_icons.webp", "(0.5, 0.5)", "–"),
    a(7, "icon_shield", "blue hexagon energy shield", "–", 256, "art/wave01/icons", "Upgrade Schild", "World Eater", "ui_icons.webp", "(0.5, 0.5)", "–"),
    a(8, "icon_fusion", "two glowing gears merging with a purple spark", "–", 256, "art/wave01/icons", "Fusion", "World Eater", "ui_icons.webp", "(0.5, 0.5)", "–"),
  ]),
  dict(no=10, title="UI-Icons · Währungen & Navigation", grid=(4, 2), pal="ui", persp="frontal, Icon-Stil",
       ref="Wie Blatt 9, einheitliche Strichstärke", prio="A", assets=[
    a(1, "icon_coin", "stack of gold coins", "–", 256, "art/wave01/icons", "Währung Münzen", "alle", "Unicode/Inline-SVG", "(0.5, 0.5)", "–"),
    a(2, "icon_crystal", "single faceted blue-violet crystal", "–", 256, "art/wave01/icons", "Währung Kristalle", "alle", "Inline-SVG", "(0.5, 0.5)", "–"),
    a(3, "icon_scrap", "gear and bolt pile", "–", 256, "art/wave01/icons", "Material Schrott", "alle", "Inline-SVG", "(0.5, 0.5)", "–"),
    a(4, "icon_hero_shard", "glowing green hexagonal hero shard fragment", "–", 256, "art/wave01/icons", "Heldensplitter (V1.40)", "Meta", "– (neu)", "(0.5, 0.5)", "–"),
    a(5, "icon_boss_core", "cracked red boss core orb", "–", 256, "art/wave01/icons", "Bossmaterial (V1.40)", "Meta", "– (neu)", "(0.5, 0.5)", "–"),
    a(6, "icon_trophy", "golden trophy cup with a mech head", "–", 256, "art/wave01/icons", "Rangliste/Erfolge", "Menü", "Unicode", "(0.5, 0.5)", "–"),
    a(7, "icon_workshop", "wrench and hammer crossed over a gear", "–", 256, "art/wave01/icons", "Werkstatt/Basis", "Menü", "Unicode", "(0.5, 0.5)", "–"),
    a(8, "icon_settings", "chunky metal cog", "–", 256, "art/wave01/icons", "Einstellungen", "Menü", "Unicode", "(0.5, 0.5)", "–"),
  ]),
]

def prompt(s):
    c, r = s["grid"]
    n = c * r
    lines = [STYLE + ".", GRID_RULE.format(n=n, c=c, r=r, w=SHEET_PX[0], h=SHEET_PX[1], bg=BG_ALPHA),
             f"Theme of this sheet: {s['title_en']}. Facing: {s['facing_en']}.",
             "Cells in reading order (left to right, top row first):"]
    for x in s["assets"]:
        lines.append(f"{x['slot']}. {x['motif']}")
    return "\n".join(lines)

EN = {1: ("evolution stages of the player's scrap-eating robot mech, each stage a different paint color but clearly the same robot family", "every mech faces right"),
      2: ("hostile construction robots", "every robot faces left"),
      3: ("giant boss machines", "bosses face slightly left toward the viewer"),
      4: ("destructible junkyard objects", "no facing, neutral 3/4 view"),
      5: ("destructible industrial and harbor objects", "vehicles face right, others neutral"),
      6: ("large destructible buildings", "neutral 3/4 view"),
      7: ("collectible loot and pickups", "front view, slightly tilted"),
      8: ("cartoon combat effects, isolated on the background", "radial, seen from above"),
      9: ("mobile game upgrade icons", "front view icons"),
      10: ("mobile game currency and menu icons", "front view icons")}

# In-game texture key (ui/world_eater_skin.gd art(name)) each new asset overrides.
# Assets not listed are registered under their own name for upcoming features.
GAME_KEYS = {
    "enemy_scout": "scout", "enemy_shooter": "shooter", "enemy_heavy": "heavy", "enemy_repair": "repair",
    "boss_colossus": "colossus", "boss_sentinel": "sentinel", "boss_leviathan": "leviathan",
    "prop_truck": "truck", "prop_generator": "vent", "prop_crate": "crate", "prop_barrel_explosive": "explosive",
    "prop_tire_stack": "tire", "prop_fuel_tank": "fuel_tank", "prop_crusher": "crusher",
    "building_warehouse": "warehouse", "loot_energy": "loot_energy", "loot_chest_common": "chest_common",
    "loot_scrap": "loot_scrap", "fx_sparks": "sparks", "fx_smoke": "smoke", "fx_debris": "debris",
    "fx_shockwave": "shockwave", "fx_explosion_small": "explosion_small", "fx_explosion_big": "explosion_large",
}

def main():
    out = []
    for s in SHEETS:
        for x in s["assets"]:
            x["game_key"] = GAME_KEYS.get(x["name"], x["name"])
        s["title_en"], s["facing_en"] = EN[s["no"]]
        c, r = s["grid"]
        cw, ch = SHEET_PX[0] // c, SHEET_PX[1] // r
        s["file"] = f"wave01_sheet{s['no']:02d}.png"
        s["cell_px"] = [cw, ch]
        s["prompt"] = prompt(s)
        s["prompt_fallback_bg"] = s["prompt"].replace(BG_ALPHA, BG_KEY)
        out.append(s)
    spec = {"wave": 1, "sheet_px": list(SHEET_PX), "palette": PAL, "sheets": out}
    (ROOT / "docs/assets/welle_01.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")

    md = ["# Grafikwelle 1 · 10 Blätter (generiert aus `tools/wave_specs.py`)", "",
          "Jedes Blatt: **ein Bild 1536 × 1024 px (Querformat 3:2)**, Hintergrund transparent "
          "(falls ChatGPT das nicht liefert: reines Magenta #FF00FF, die Pipeline stanzt es aus). "
          "Datei unverändert als `art/incoming/wave01_sheetNN.png` ablegen und `python3 tools/asset_pipeline.py wave 1` ausführen.", "",
          "Gemeinsame Felder: **Welle 1 · Transparenz: ja (Alpha) · Stilreferenz: `docs/assets/STYLEGUIDE.md` + `docs/assets/referenz_bestand.png` · "
          "Format im Spiel: WebP mit Alpha, quadratisch, Objekt per Anker platziert**.", ""]
    for s in out:
        c, r = s["grid"]
        md += [f"## Blatt {s['no']:02d} · {s['title']}  (Priorität {s['prio']})", "",
               f"- Raster: **{c}×{r}** ({c*r} Assets), Zelle {s['cell_px'][0]}×{s['cell_px'][1]} px",
               f"- Perspektive/Blickrichtung: {s['persp']}",
               f"- Palette: {PAL[s['pal']]}",
               f"- Stilreferenz: {s['ref']}",
               f"- Datei: `art/incoming/{s['file']}`", "",
               "| Pos | Name | Motiv | Blick | Zielauflösung | Seitenv. | Dateiname | Ordner | Zweck | Modus | Ersetzt | Anker | Kollision/Animation | Besonderes |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for x in s["assets"]:
            row, col = divmod(x["slot"] - 1, c)
            md.append(f"| {x['slot']} (Z{row+1}/S{col+1}) | {x['name']} | {x['motif']} | {x['facing']} | {x['res']}×{x['res']} | 1:1 | "
                      f"`{x['name']}.webp` | `{x['folder']}/` | {x['purpose']} | {x['mode']} | {x['replaces']} | {x['anchor']} | {x['collision']} | {x['special'] or '–'} |")
        md += ["", "**Prompt (in ChatGPT einfügen):**", "", "```", s["prompt"], "```", ""]
    (ROOT / "docs/assets/WELLE_01.md").write_text("\n".join(md))
    print("wrote welle_01.json + WELLE_01.md,", sum(len(s["assets"]) for s in out), "assets")

if __name__ == "__main__":
    main()


# ---------------------------------------------------------------------------
# Wave 1 as actually delivered by the art team (Destroy_All_Asset_Welle_01.zip).
# (file, grid, res, folder, [(name, game_key, purpose), ...]) in reading order.
DELIVERED = [
    ("01_hero_mechs.png", (4, 2), 384, "art/wave01/heroes", [
        ("hero_scout", "kit_scout", "Kit Scout"), ("hero_demolisher", "kit_demolisher", "Kit Demolisher"),
        ("hero_bulwark", "kit_bulwark", "Kit Bulwark"), ("hero_engineer", "kit_engineer", "Kit Engineer"),
        ("hero_phantom", "kit_phantom", "Kit Phantom"), ("hero_reactor", "kit_reactor", "Kit Reactor"),
        ("hero_ranger", "hero_ranger", "Held Ranger (V1.40)"), ("hero_titan", "hero_titan", "Held Titan (V1.40)")]),
    ("02_mech_evolutionen.png", (4, 2), 512, "art/wave01/player", [
        ("player_alt_mk1", "player_alt_mk1", "Skin-Linie Blau MK1"), ("player_alt_mk2", "player_alt_mk2", "Skin-Linie Blau MK2"),
        ("player_alt_mk3", "player_alt_mk3", "Skin-Linie Blau MK3"), ("player_alt_mk4", "player_alt_mk4", "Skin-Linie Blau MK4"),
        ("player_mk1", "player_mk1", "Spieler MK1"), ("player_mk2", "player_mk2", "Spieler MK2"),
        ("player_mk3", "player_mk3", "Spieler MK3"), ("player_mk4", "player_mk4", "Spieler MK4")]),
    ("03_gegner.png", (4, 2), 384, "art/wave01/enemies", [
        ("enemy_scout", "scout", "Scout"), ("enemy_carrier", "enemy_carrier", "Transportdrohne (neu)"),
        ("enemy_shooter", "shooter", "Fernkämpfer"), ("enemy_bomber", "enemy_bomber", "Bomber (neu)"),
        ("enemy_shield_guard", "shield_guard", "Schildwache"), ("enemy_swarm", "enemy_swarm", "Schwarmdrohne (neu)"),
        ("enemy_mortar", "mortar_unit", "Mörser"), ("enemy_runner", "enemy_runner", "Läufer (neu)")]),
    ("04_bosse.png", (3, 2), 512, "art/wave01/bosses", [
        ("boss_colossus", "colossus", "Boss Schrottplatz"), ("boss_sentinel", "sentinel", "Boss Reaktor"),
        ("boss_leviathan", "leviathan", "Boss Hafen"), ("boss_frost_warden", "frost_warden", "Boss Frost"),
        ("boss_magma_titan", "magma_titan", "Boss Magma"), ("boss_overlord", "boss_overlord", "Boss (neu, Boss Hunt)")]),
    ("05_industriegebaeude.png", (4, 2), 384, "art/wave01/buildings", [
        ("building_workshop", "workshop", "Gebäude Schrottplatz"), ("building_warehouse", "warehouse", "Gebäude Hafen"),
        ("building_crusher", "crusher", "Gebäude Schrottplatz"), ("building_shack", "shack", "Gebäude Schrottplatz"),
        ("building_container_blue", "container_blue", "Hafen"), ("building_container_red", "container_red", "Hafen"),
        ("building_reactor_wall", "reactor_wall", "Reaktor"), ("building_beam_emitter", "beam_emitter", "Reaktor")]),
    ("06_schrottplatz_objekte.png", (4, 2), 384, "art/wave01/props", [
        ("prop_crate", "crate", "Kiste"), ("prop_tires", "tire", "Reifen"), ("prop_vending", "soda", "Automat"),
        ("prop_explosive", "explosive", "Explosivfass"), ("prop_toolbox", "toolbox", "Werkzeugkiste"),
        ("prop_engine", "engine", "Motor"), ("prop_dumpster", "dumpster", "Container"), ("prop_battery", "battery", "Batterie")]),
    ("07_hafen_reaktor_objekte.png", (4, 2), 384, "art/wave01/props", [
        ("prop_shipping_crate", "shipping_crate", "Frachtkiste"), ("prop_bollard", "bollard", "Poller"),
        ("prop_buoy", "buoy", "Boje"), ("prop_fuel_tank", "fuel_tank", "Tank"), ("prop_console", "console", "Konsole"),
        ("prop_coolant", "coolant", "Kühlmittel"), ("prop_plasma_battery", "plasma_battery", "Plasmabatterie"),
        ("prop_hazard_barrel", "hazard_barrel", "Gefahrfass")]),
    ("08_ausruestung.png", (4, 2), 256, "art/wave01/gear", [
        ("gear_weapon", "gear_weapon", "Slot Waffe"), ("gear_armor", "gear_armor", "Slot Panzerung"),
        ("gear_shield", "gear_shield", "Schild"), ("gear_reactor", "gear_reactor", "Slot Reaktor"),
        ("gear_thrusters", "gear_thrusters", "Slot Antrieb"), ("gear_drone", "gear_drone", "Slot Drohne"),
        ("gear_module", "gear_module", "Modul/Sockel"), ("gear_artifact", "gear_artifact", "Slot Artefakt")]),
    ("09_ressourcen_icons.png", (4, 3), 256, "art/wave01/icons", [
        ("icon_gold", "icon_coin", "Münzen"), ("icon_scrap", "loot_scrap", "Schrott"), ("icon_crystal", "icon_crystal", "Kristalle"),
        ("icon_crystal_epic", "icon_crystal_epic", "Kristall episch"), ("icon_energy", "loot_energy", "Energie"),
        ("icon_boss_core", "icon_boss_core", "Bossmaterial"), ("icon_blueprint", "icon_blueprint", "Bauplan"),
        ("icon_chip", "icon_chip", "Modul-Chip"), ("chest_common", "chest_common", "Truhe normal"),
        ("chest_rare", "chest_rare", "Truhe selten"), ("chest_epic", "chest_epic", "Truhe episch"),
        ("icon_boss_emblem", "icon_boss_emblem", "Boss-Emblem")]),
    ("10_kampfeffekte.png", (4, 3), 384, "art/wave01/fx", [
        ("fx_plasma", "fx_plasma", "Plasmaschuss"), ("fx_lightning", "fx_lightning", "Blitz"),
        ("fx_rockets", "fx_rockets", "Raketen"), ("fx_beam", "beam_charge", "Strahl"),
        ("fx_shockwave", "shockwave", "Schockwelle"), ("fx_orbit", "fx_orbit", "Orbit-Drohnen"),
        ("fx_muzzle", "fx_muzzle", "Mündungsfeuer"), ("fx_meteor", "meteor_impact", "Meteor"),
        ("fx_warning", "meteor_warning", "Warnmarker"), ("fx_thruster", "fx_thruster", "Düse"),
        ("fx_critical", "critical", "Kritischer Treffer"), ("fx_explosion", "explosion_large", "Explosion")]),
]


def write_delivered():
    sheets = []
    for no, (file, grid, res, folder, items) in enumerate(DELIVERED, 1):
        sheets.append({"no": no, "file": file, "grid": list(grid), "title": file[3:-4], "assets": [
            {"slot": i + 1, "name": n, "game_key": k, "purpose": p, "res": res, "folder": folder,
             "anchor": "(0.5, 0.5)", "collision": "Code"} for i, (n, k, p) in enumerate(items)]})
    (ROOT / "docs/assets/welle_01_geliefert.json").write_text(
        json.dumps({"wave": 1, "delivered": True, "sheets": sheets}, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    write_delivered()
