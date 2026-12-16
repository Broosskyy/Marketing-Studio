#!/usr/bin/env python3
"""Asset wave 2 (launch wave): sheet specs + prompts.

Writes docs/assets/welle_02.json (read by tools/asset_pipeline.py wave 2) and
docs/assets/WELLE_02.md (specs and prompts to paste into the image generator).
Single images (seamless floor tiles, app icon, store graphic) cannot be cut from a
grid sheet, so they are listed separately and are not sliced by the pipeline.
Run: python3 tools/wave02_specs.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wave_specs import ROOT, SHEET_PX, STYLE, PAL, BG_ALPHA, BG_KEY, a, prompt  # noqa: E402

F = "art/wave02"

SHEETS = [
  dict(no=1, title="Fehlende Gegner & Elite", title_en="hostile construction robots and their elite versions", facing_en="every robot faces left",
       grid=(4, 2), pal="enemy", persp="3/4-Draufsicht, Gegner schauen nach links", ref="Wie Welle 1 Basisgegner; Elite = goldene Panzerplatten + Glühen", prio="A", assets=[
    a(1, "enemy_heavy", "bulky bulldozer robot with a riveted front blade and red warning lights", "links", 384, F+"/enemies", "Tank", "World Eater", "heavy", "(0.5, 0.8)", "Kreis r=0.36"),
    a(2, "enemy_repair_drone", "hovering support drone with a wrench arm and a green repair beam emitter", "links", 384, F+"/enemies", "Reparaturdrohne", "Reaktor", "repair", "(0.5, 0.7)", "Kreis r=0.26"),
    a(3, "elite_scout", "elite version of a small fast wheeled drone robot, gold armor plates, glowing orange core", "links", 384, F+"/enemies", "Elite Scout", "World Eater", "– (neu)", "(0.5, 0.8)", "Kreis r=0.32"),
    a(4, "elite_shooter", "elite tracked turret robot with gold armor and a triple blaster", "links", 384, F+"/enemies", "Elite Schütze", "World Eater", "– (neu)", "(0.5, 0.8)", "Kreis r=0.34"),
    a(5, "elite_brute", "elite heavy brawler robot with gold armor and huge hydraulic fists", "links", 384, F+"/enemies", "Elite Brute", "World Eater", "– (neu)", "(0.5, 0.8)", "Kreis r=0.38"),
    a(6, "nightmare_scout", "corrupted dark purple version of a small wheeled drone robot with glowing magenta cracks", "links", 384, F+"/enemies", "Albtraum-Variante", "Albtraum", "– (neu)", "(0.5, 0.8)", "Kreis r=0.30"),
    a(7, "nightmare_brute", "corrupted dark purple heavy robot with glowing magenta cracks and spikes", "links", 384, F+"/enemies", "Albtraum-Variante", "Albtraum", "– (neu)", "(0.5, 0.8)", "Kreis r=0.38"),
    a(8, "loot_drone", "small gold flying cargo drone carrying a glowing crate, propellers", "links", 384, F+"/enemies", "Beutedrohne", "World Eater", "enemy_carrier", "(0.5, 0.7)", "Kreis r=0.30"),
  ]),
  dict(no=2, title="Regions-Gebäude", title_en="large destructible region landmark buildings", facing_en="neutral 3/4 view",
       grid=(3, 2), pal="prop", persp="3/4-Draufsicht, neutral", ref="Groß, lesbar, je Region eigene Akzentfarbe", prio="A", assets=[
    a(1, "frost_tower", "frozen industrial cooling tower covered in ice and icicles, cyan lights", "–", 512, F+"/buildings", "Frost-Gebäude", "Frost", "FROST_TOWER_ART", "(0.5, 0.85)", "Kreis r=0.42"),
    a(2, "frost_relay", "heat relay pylon glowing orange inside a block of ice", "–", 512, F+"/buildings", "Frost-Relais", "Frost", "FROST_RELAY_ART", "(0.5, 0.85)", "Kreis r=0.38"),
    a(3, "magma_tower", "volcanic foundry tower with lava pouring from vents, dark basalt and orange glow", "–", 512, F+"/buildings", "Magma-Gebäude", "Magma", "– (neu)", "(0.5, 0.85)", "Kreis r=0.42"),
    a(4, "magma_smelter", "giant smelting crucible building tilted, molten metal glow", "–", 512, F+"/buildings", "Magma-Schmelze", "Magma", "– (neu)", "(0.5, 0.85)", "Kreis r=0.40"),
    a(5, "harbor_crane", "harbor container crane base with yellow steel legs", "–", 512, F+"/buildings", "Hafenkran", "Hafen", "– (neu)", "(0.5, 0.85)", "Kreis r=0.42"),
    a(6, "reactor_tower", "reactor cooling tower with glowing green core rings and pipes", "–", 512, F+"/buildings", "Reaktorturm", "Reaktor", "– (neu)", "(0.5, 0.85)", "Kreis r=0.42"),
  ]),
  dict(no=3, title="Props Reaktor & Hafen", title_en="destructible reactor and harbor objects", facing_en="neutral 3/4 view",
       grid=(4, 2), pal="prop", persp="3/4-Draufsicht", ref="Wie Welle 1 Props", prio="B", assets=[
    a(1, "prop_console", "reactor control console with green screens glow", "–", 384, F+"/props", "Reaktor-Prop", "Reaktor", "console", "(0.5, 0.85)", "Kreis r=0.32"),
    a(2, "prop_coolant", "coolant canister tank with blue liquid window", "–", 384, F+"/props", "Reaktor-Prop", "Reaktor", "coolant", "(0.5, 0.85)", "Kreis r=0.30"),
    a(3, "prop_reactor_core", "small reactor core cylinder with glowing green rings", "–", 384, F+"/props", "Reaktor-Prop", "Reaktor", "reactor_core", "(0.5, 0.85)", "Kreis r=0.34"),
    a(4, "prop_cables", "bundle of thick industrial cables on a spool", "–", 384, F+"/props", "Reaktor-Prop", "Reaktor", "cables", "(0.5, 0.85)", "Kreis r=0.30"),
    a(5, "prop_shipping_crate", "small blue shipping container crate", "–", 384, F+"/props", "Hafen-Prop", "Hafen", "shipping_crate", "(0.5, 0.85)", "Kreis r=0.34"),
    a(6, "prop_bollard", "iron mooring bollard with rope", "–", 384, F+"/props", "Hafen-Prop", "Hafen", "bollard", "(0.5, 0.85)", "Kreis r=0.26"),
    a(7, "prop_buoy", "red and white harbor buoy lying on its side", "–", 384, F+"/props", "Hafen-Prop", "Hafen", "buoy", "(0.5, 0.85)", "Kreis r=0.28"),
    a(8, "prop_truck", "yellow cargo truck with a container, facing right", "rechts", 384, F+"/props", "Transporter", "Hafen", "truck", "(0.5, 0.85)", "Kreis r=0.38"),
  ]),
  dict(no=4, title="Props Frost & Magma", title_en="destructible frozen and volcanic objects", facing_en="neutral 3/4 view",
       grid=(4, 2), pal="prop", persp="3/4-Draufsicht", ref="Frost: Eis/Cyan; Magma: Basalt/Orange", prio="B", assets=[
    a(1, "prop_ice_crate", "metal crate frozen in a block of ice", "–", 384, F+"/props", "Frost-Prop", "Frost", "– (neu)", "(0.5, 0.85)", "Kreis r=0.30"),
    a(2, "prop_frozen_barrel", "barrel covered with frost and icicles", "–", 384, F+"/props", "Frost-Prop", "Frost", "– (neu)", "(0.5, 0.85)", "Kreis r=0.28"),
    a(3, "prop_ice_crystal", "cluster of sharp blue ice crystals", "–", 384, F+"/props", "Frost-Prop", "Frost", "– (neu)", "(0.5, 0.85)", "Kreis r=0.30"),
    a(4, "prop_snow_generator", "snow-covered generator with a frozen fan", "–", 384, F+"/props", "Frost-Prop", "Frost", "– (neu)", "(0.5, 0.85)", "Kreis r=0.32"),
    a(5, "prop_lava_rock", "cracked basalt boulder with glowing lava veins", "–", 384, F+"/props", "Magma-Prop", "Magma", "– (neu)", "(0.5, 0.85)", "Kreis r=0.32"),
    a(6, "prop_slag_cart", "mine cart full of glowing molten slag", "–", 384, F+"/props", "Magma-Prop", "Magma", "– (neu)", "(0.5, 0.85)", "Kreis r=0.32"),
    a(7, "prop_heat_vent", "volcanic floor vent spewing orange heat haze", "–", 384, F+"/props", "Magma-Prop / Vent", "Magma", "vent", "(0.5, 0.85)", "Kreis r=0.30"),
    a(8, "prop_ingot_stack", "stack of glowing hot metal ingots", "–", 384, F+"/props", "Magma-Prop", "Magma", "– (neu)", "(0.5, 0.85)", "Kreis r=0.28"),
  ]),
  dict(no=5, title="Material-Objekte", title_en="destructible objects that clearly show their material: explosive, electric, heavy, fragile", facing_en="neutral 3/4 view",
       grid=(4, 2), pal="prop", persp="3/4-Draufsicht", ref="Material auf einen Blick erkennbar (Warnsymbole ohne Text)", prio="A", assets=[
    a(1, "mat_explosive_crate", "red crate with a yellow-black explosive warning flame symbol, no text", "–", 384, F+"/props", "Explosiv", "alle", "explosive", "(0.5, 0.85)", "Kreis r=0.30"),
    a(2, "mat_fuel_barrel", "red fuel barrel with a flame symbol, leaking", "–", 384, F+"/props", "Explosiv", "alle", "barrel", "(0.5, 0.85)", "Kreis r=0.28"),
    a(3, "mat_battery_bank", "large battery pack with blue electric sparks and a lightning symbol", "–", 384, F+"/props", "Elektrisch", "alle", "battery", "(0.5, 0.85)", "Kreis r=0.30"),
    a(4, "mat_tesla_coil", "small tesla coil with crackling blue arcs", "–", 384, F+"/props", "Elektrisch", "alle", "– (neu)", "(0.5, 0.85)", "Kreis r=0.30"),
    a(5, "mat_engine_block", "massive grey engine block, very heavy looking", "–", 384, F+"/props", "Schwer", "alle", "engine", "(0.5, 0.85)", "Kreis r=0.34"),
    a(6, "mat_steel_dumpster", "dented heavy steel dumpster", "–", 384, F+"/props", "Schwer", "alle", "dumpster", "(0.5, 0.85)", "Kreis r=0.36"),
    a(7, "mat_glass_tank", "fragile glass tank with green liquid and cracks", "–", 384, F+"/props", "Zerbrechlich", "alle", "soda", "(0.5, 0.85)", "Kreis r=0.28"),
    a(8, "mat_vending_machine", "cracked vending machine with glowing glass front", "–", 384, F+"/props", "Zerbrechlich", "alle", "– (neu)", "(0.5, 0.85)", "Kreis r=0.32"),
  ]),
  dict(no=6, title="Abenteuer-Kartenknoten", title_en="round map node badges for a branching adventure route", facing_en="front view icons",
       grid=(4, 2), pal="ui", persp="Frontal, runde Abzeichen", ref="Runde Plaketten, eindeutige Symbole, gleiche Größe", prio="A", assets=[
    a(1, "node_fight", "round metal badge with crossed swords symbol, blue rim", "–", 256, F+"/map", "Kampf", "Abenteuer", "– (neu)", "Mitte", "–"),
    a(2, "node_elite", "round metal badge with a red skull with horns, red rim", "–", 256, F+"/map", "Elite", "Abenteuer", "– (neu)", "Mitte", "–"),
    a(3, "node_rest", "round metal badge with a green wrench and heart, green rim", "–", 256, F+"/map", "Rast", "Abenteuer", "– (neu)", "Mitte", "–"),
    a(4, "node_forge", "round metal badge with a glowing anvil and hammer, gold rim", "–", 256, F+"/map", "Schmiede", "Abenteuer", "– (neu)", "Mitte", "–"),
    a(5, "node_treasure", "round metal badge with an open treasure chest and coins, purple rim", "–", 256, F+"/map", "Schatz", "Abenteuer", "– (neu)", "Mitte", "–"),
    a(6, "node_boss", "large round badge with a menacing robot boss face, red and black rim", "–", 256, F+"/map", "Boss", "Abenteuer", "– (neu)", "Mitte", "–"),
    a(7, "node_current", "glowing cyan location pin marker", "–", 256, F+"/map", "Aktuelle Position", "Abenteuer", "– (neu)", "Mitte unten", "–"),
    a(8, "node_locked", "dark grey round badge with a padlock", "–", 256, F+"/map", "Unerreichbar", "Abenteuer", "– (neu)", "Mitte", "–"),
  ]),
  dict(no=7, title="Modus-Kartenbilder", title_en="hero illustrations for game mode cards, each a small dramatic scene object", facing_en="three-quarter view",
       grid=(3, 2), pal="boss", persp="3/4, dramatisch", ref="Eine Szene pro Modus, kein Text", prio="A", assets=[
    a(1, "mode_adventure", "a winding route on a mini map with flags and a robot mech marching", "–", 512, F+"/modes", "Abenteuer", "Modusblatt", "– (neu)", "Mitte", "–"),
    a(2, "mode_boss_hunt", "five boss machine silhouettes lined up behind a crosshair", "–", 512, F+"/modes", "Bossjagd", "Modusblatt", "– (neu)", "Mitte", "–"),
    a(3, "mode_survival", "robot mech surrounded by a ring of enemy robots with an hourglass", "–", 512, F+"/modes", "Überleben", "Modusblatt", "– (neu)", "Mitte", "–"),
    a(4, "mode_endless", "a giant mech climbing an endless spiral of growing arenas", "–", 512, F+"/modes", "Endlos", "Modusblatt", "– (neu)", "Mitte", "–"),
    a(5, "mode_daily", "calendar-like metal plate with a glowing star and a robot fist", "–", 512, F+"/modes", "Täglich", "Modusblatt", "– (neu)", "Mitte", "–"),
    a(6, "mode_grand", "convoy of supply crates and a mech on a long road toward a volcano", "–", 512, F+"/modes", "Großexpedition", "Modusblatt", "– (neu)", "Mitte", "–"),
  ]),
  dict(no=8, title="HUD-Steuerung", title_en="mobile game touch controls and action buttons", facing_en="front view",
       grid=(4, 2), pal="ui", persp="Frontal", ref="Runde Knöpfe, dicke Kontur, gut lesbar auf dunklem Grund", prio="A", assets=[
    a(1, "hud_joystick_base", "round translucent metal joystick base ring with four direction notches", "–", 256, F+"/hud", "Joystick-Ring", "World Eater", "– (neu)", "Mitte", "–"),
    a(2, "hud_joystick_knob", "round chunky joystick knob, cyan glow center", "–", 256, F+"/hud", "Joystick-Knopf", "World Eater", "– (neu)", "Mitte", "–"),
    a(3, "hud_btn_dash", "round action button with a forward double-arrow dash symbol, blue", "–", 256, F+"/hud", "Dash", "World Eater", "– (neu)", "Mitte", "–"),
    a(4, "hud_btn_pulse", "round action button with a radiating shockwave ring symbol, purple", "–", 256, F+"/hud", "Impuls", "World Eater", "– (neu)", "Mitte", "–"),
    a(5, "hud_btn_overdrive", "round action button with a flaming lightning bolt symbol, orange", "–", 256, F+"/hud", "Overdrive", "World Eater", "– (neu)", "Mitte", "–"),
    a(6, "hud_btn_pause", "round button with a pause symbol (two bars), dark steel", "–", 256, F+"/hud", "Pause", "alle", "– (neu)", "Mitte", "–"),
    a(7, "chest_open", "open treasure chest with golden light beams shooting out", "–", 384, F+"/hud", "Truhe offen", "Truhen", "– (neu)", "Mitte unten", "–"),
    a(8, "chest_mythic", "ornate mythic chest in red and gold with floating runes", "–", 384, F+"/hud", "Mythische Truhe", "Truhen", "– (neu)", "Mitte unten", "–"),
  ]),
  dict(no=9, title="Herausforderungs- & Stufen-Icons", title_en="mobile game challenge and difficulty icons", facing_en="front view icons",
       grid=(4, 2), pal="ui", persp="Frontal", ref="Wie Welle 1 Icons", prio="A", assets=[
    a(1, "icon_expert", "silver shield with one star", "–", 256, F+"/icons", "Experte", "World Eater", "– (neu)", "Mitte", "–"),
    a(2, "icon_hardcore", "cracked red shield with a skull", "–", 256, F+"/icons", "Hardcore", "World Eater", "– (neu)", "Mitte", "–"),
    a(3, "icon_nightmare", "dark purple shield with glowing horned demon eyes", "–", 256, F+"/icons", "Albtraum", "World Eater", "– (neu)", "Mitte", "–"),
    a(4, "icon_blitz", "yellow lightning bolt inside a stopwatch", "–", 256, F+"/icons", "Blitz", "World Eater", "– (neu)", "Mitte", "–"),
    a(5, "icon_chain", "three linked explosions forming a chain", "–", 256, F+"/icons", "Kettenreaktion", "World Eater", "– (neu)", "Mitte", "–"),
    a(6, "icon_pity", "glowing purple star inside a gear-shaped progress ring", "–", 256, F+"/icons", "Truhen-Garantie", "Truhen", "– (neu)", "Mitte", "–"),
    a(7, "medal_bronze", "bronze medal with a gear emblem and ribbon", "–", 256, F+"/icons", "Medaille", "Karriere", "– (neu)", "Mitte", "–"),
    a(8, "medal_gold", "gold medal with a crown emblem and ribbon", "–", 256, F+"/icons", "Medaille", "Karriere", "– (neu)", "Mitte", "–"),
  ]),
  dict(no=10, title="Bossmaterialien", title_en="rare boss crafting materials, one glowing core per boss", facing_en="front view, slightly tilted",
       grid=(3, 2), pal="loot", persp="Frontal leicht gekippt", ref="Je Boss eigene Farbe, gleiche Form-Familie (Kern in Fassung)", prio="B", assets=[
    a(1, "core_colossus", "rusty iron power core in a clawed metal setting, orange glow", "–", 256, F+"/loot", "Bossmaterial Koloss", "Schmiede", "– (neu)", "Mitte", "–"),
    a(2, "core_sentinel", "green reactor power core in a clawed setting", "–", 256, F+"/loot", "Bossmaterial Wächter", "Schmiede", "– (neu)", "Mitte", "–"),
    a(3, "core_leviathan", "deep blue sea-glass power core in a clawed setting", "–", 256, F+"/loot", "Bossmaterial Leviathan", "Schmiede", "– (neu)", "Mitte", "–"),
    a(4, "core_frost", "icy cyan crystal power core in a clawed setting", "–", 256, F+"/loot", "Bossmaterial Frost", "Schmiede", "– (neu)", "Mitte", "–"),
    a(5, "core_magma", "molten orange lava power core in a clawed setting", "–", 256, F+"/loot", "Bossmaterial Magma", "Schmiede", "– (neu)", "Mitte", "–"),
    a(6, "core_overlord", "dark purple and gold void power core with lightning", "–", 256, F+"/loot", "Bossmaterial Overlord", "Schmiede", "– (neu)", "Mitte", "–"),
  ]),
]

SINGLES = [
    ("floor_scrapyard", 1024, "seamless tileable ground texture seen from top-down: cracked dirt with scattered rust flakes, oil stains, tiny bolts"),
    ("floor_reactor", 1024, "seamless tileable ground texture seen from top-down: dark metal floor plates with green glowing seams and rivets"),
    ("floor_harbor", 1024, "seamless tileable ground texture seen from top-down: worn concrete dock with faded yellow lines, no text"),
    ("floor_frost", 1024, "seamless tileable ground texture seen from top-down: frosted metal grating with patches of snow and ice"),
    ("floor_magma", 1024, "seamless tileable ground texture seen from top-down: dark basalt with thin glowing lava cracks"),
    ("app_icon", 1024, "app icon: the red robot mech (stage 2) crushing a crate, explosion behind, bold and readable at small size, square, full-bleed background in dark navy with orange glow, no text"),
    ("store_feature", "1024x500", "wide promo banner: the red robot mech eating a scrapyard, giant boss machine in the background, explosions and flying debris, dramatic lighting, leave the left third calm for a title added later, no text"),
]

SINGLE_STYLE = ("Detailed stylized cartoon game art in a gritty industrial sci-fi look, soft cel shading, light from the top-left, "
                "saturated colors, no text, no letters, no numbers, no logos, no watermark, no frame")


def main():
    out = []
    for s in SHEETS:
        for x in s["assets"]:
            x["game_key"] = x["name"]
        c, r = s["grid"]
        s["file"] = f"wave02_sheet{s['no']:02d}.png"
        s["cell_px"] = [SHEET_PX[0] // c, SHEET_PX[1] // r]
        s["prompt"] = prompt(s)
        s["prompt_fallback_bg"] = s["prompt"].replace(BG_ALPHA, BG_KEY)
        out.append(s)
    spec = {"wave": 2, "sheet_px": list(SHEET_PX), "palette": PAL, "sheets": out,
            "singles": [{"name": n, "size": str(sz), "prompt": f"{SINGLE_STYLE}. {p}."} for n, sz, p in SINGLES]}
    (ROOT / "docs/assets/welle_02.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")

    total = sum(len(s["assets"]) for s in out)
    md = [f"# Grafikwelle 2 · Start-Welle · {len(out)} Blätter + {len(SINGLES)} Einzelbilder (generiert aus `tools/wave02_specs.py`)", "",
          "Reihenfolge: zuerst Priorität A (Blätter 1, 2, 5, 6, 7, 8, 9), dann B. Einzelbilder (Böden, App-Icon, Store-Grafik) jederzeit.", "",
          "Blätter: **1536 × 1024 px**, transparent (sonst reines Magenta #FF00FF). Ablegen als `art/incoming/wave02_sheetNN.png`, "
          "dann `python3 tools/asset_pipeline.py wave 2`. Einzelbilder als `art/incoming/<name>.png` – die binde ich von Hand ein.", ""]
    for s in out:
        c, r = s["grid"]
        md += [f"## Blatt {s['no']:02d} · {s['title']}  (Priorität {s['prio']})", "",
               f"- Raster **{c}×{r}** · Perspektive: {s['persp']} · Palette: {PAL[s['pal']]}",
               f"- Datei: `art/incoming/{s['file']}`", "",
               "| Pos | Name | Motiv | Zweck | ersetzt |", "|---|---|---|---|---|"]
        for x in s["assets"]:
            md.append(f"| {x['slot']} | {x['name']} | {x['motif']} | {x['purpose']} | {x['replaces']} |")
        md += ["", "**Prompt:**", "", "```", s["prompt"], "```", ""]
    md += ["## Einzelbilder", ""]
    for n, sz, p in SINGLES:
        md += [f"### {n} · {sz} px", "", "```", f"{SINGLE_STYLE}. {p}.", "```", ""]
    (ROOT / "docs/assets/WELLE_02.md").write_text("\n".join(md))
    print(f"wrote welle_02.json + WELLE_02.md, {total} sheet assets + {len(SINGLES)} singles")


if __name__ == "__main__":
    main()
