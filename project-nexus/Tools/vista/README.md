# vista: concept pictures from own code

Draws the pictures in `Docs/OverhaulV2/welten/` and `Docs/OverhaulV2/einstiege/`. Everything is built from formulas in this folder and from models that already exist in the game. No image service, no external assets, no Blender. Nothing here is part of the game.

## Use

Python with numpy and Pillow (`.pipeline/v313`), a graphics card with ray tracing, and the shader compiler that ships with Unity.

    python -B make.py                              small drafts of all pictures into out/
    python -B make.py harrenmark e2                only names that begin like this
    python -B make.py harrenmark_nah w=1920 spp=200
    python -B make.py final w=1920 spp=400         finished pictures into Docs/OverhaulV2
    python -B make.py harrenmark build             only build the scene and show its size
    python -B spielbilder.py                       crops the real game pictures for the storyboards
    python -B seite.py                             texts from inhalt.py into the two documents and the overview page

One picture has three steps. `build` makes the scene on the processor. `shoot` is the only step on the graphics card. `develop` turns light into a picture.

**The graphics card is shared with running games.** `shoot` always goes through the queue (`.pipeline/run.py <tree> exec`), stops starting pictures after 150 s, draws tiles of 128 pixels with one sample per pass and waits after each tile. Measured: 3 to 14 ms per tile. After each job `make.py` looks for driver events in the Windows log and stops if there are any. Do not make the tiles larger.

## Files

| File | Content |
|---|---|
| `trace.hlsl`, `gpu.py` | path tracer (Vulkan ray query) and its small Python driver |
| `vista.py` | materials, scene, sky, camera, denoiser, picture output |
| `kit.py`, `land.py` | basic shapes, noise, ground with plants on it |
| `plants.py`, `nature.py`, `build.py`, `elven.py`, `post.py` | trees, rocks, houses, tree houses, everything about the post |
| `folk.py`, `game.py` | people and creatures, models and city of the game |
| `scenes/` | one file per region, `einstieg.py` for the storyboards |
| `inhalt.py` | **all texts** of openings and regions, in one place |
| `seite.py`, `seite.css`, `seite.js` | writes documents and overview page from `inhalt.py` |

To change a text, edit `inhalt.py` and run `seite.py`. In the two documents it only replaces the part between its own marks.

Coordinates: metres, x right, y up, z forward. People look towards +z.
