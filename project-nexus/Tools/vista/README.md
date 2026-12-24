# vista: concept pictures from own code

Draws the pictures in `Docs/OverhaulV2/welten/` and `Docs/OverhaulV2/einstiege/`. Everything is built from formulas in this folder and from models that already exist in the game. No image service, no external assets, no Blender. Nothing here is part of the game.

## Use

Python with numpy and Pillow (`.pipeline/v313`), a graphics card with ray tracing, and the shader compiler that ships with Unity.

    python -B make.py                              small drafts of all pictures into out/
    python -B make.py harrenmark e2                only names that begin like this
    python -B make.py harrenmark_nah w=1920 spp=200
    python -B make.py final w=1920 spp=400         finished pictures into Docs/OverhaulV2
    python -B make.py harrenmark build             only build the scene and show its size
    python -B make.py ready s_                     draws scenes that `build` has made before
    python -B cast.py                              test of the importer for shared figures
    python -B spielbilder.py                       crops the real game pictures for the storyboards
    python -B seite.py                             texts from inhalt.py into the two documents and the overview page
    python -B marke.py                             writes 'Entwurf' into new concept pictures (after every final)
    python -B bogen.py                             contact sheets of worlds, openings and visual languages, at most 800 KB each
    python -B pruefen.py                           checks links, sizes and private paths before handing over

One picture has three steps. `build` makes the scene on the processor. `shoot` is the only step on the graphics card. `develop` turns light into a picture.

**The graphics card is shared with running games.** `shoot` always goes through the queue (`.pipeline/run.py <tree> exec`), stops starting pictures after 200 s, draws tiles of 128 pixels with one sample per pass and waits after each bundle of tiles. A bundle takes about 8 ms of card time, measured 2 to 5 ms in the middle and 20 ms at most. The number of tiles in a bundle follows the card time, not the clock, because a running game can keep a finished bundle waiting. Whatever fits into free memory is drawn first, larger scenes stay on the list and are tried again. After each job `make.py` looks for driver events in the Windows log and stops if there are any. Do not make the bundles larger.

**Disk.** Scenes wait in `out/ready` only until they are drawn, never more than about 1 GB. Raw buffers keep 250 MB and cached trees 450 MB, the oldest go first. All of `out/` can be deleted at any time.

## Files

| File | Content |
|---|---|
| `trace.hlsl`, `gpu.py` | path tracer (Vulkan ray query) and its small Python driver |
| `vista.py` | materials, scene, sky, camera, denoiser, picture output |
| `kit.py`, `land.py` | basic shapes, noise, ground with plants on it |
| `plants.py`, `nature.py`, `build.py`, `elven.py`, `post.py` | trees, rocks, houses, tree houses, everything about the post |
| `folk.py`, `game.py` | people and creatures, models and city of the game |
| `cast.py` | reads figures of other areas from `.pipeline/cast/<ID>.npz` and gives them our matters. Files are right-handed, so x is mirrored |
| `kin.py` | matters and beings of the further universes |
| `scenes/` | one file per region, `einstieg.py` storyboards, `u_*.py` twelve universes, `gemeinsam.py` joint scenes and the three visual languages |
| `inhalt.py`, `universen.py` | **all texts**: openings and regions, universes and joint scenes |
| `pruefen.py` | check of links, sizes and paths |
| `marke.py`, `bogen.py` | the mark 'Entwurf' in the pictures, contact sheets |
| `seite.py`, `seite.css`, `seite.js` | writes documents and overview page from these texts |

To change a text, edit `inhalt.py` or `universen.py` and run `seite.py`. In the two documents it only replaces the part between its own marks.

Coordinates: metres, x right, y up, z forward. People look towards +z.
