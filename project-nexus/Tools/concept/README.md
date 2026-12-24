# Concept studio

Makes every picture of the 88 concepts (56 first figures, 32 new forms of existence) from code: beings, family sheets, outlines, size charts, pilots, transformation strips, tables, the catalogue and the page to choose from. Nothing here goes into the game.

## Run

Python: `.pipeline/v313/Scripts/python.exe` (numpy, scipy, Pillow, scikit-image), always with `-B`. Edge is needed for the pictures. No network, no other programs.

| Command | Result |
|---|---|
| `make.py quick A1 B3` | grey preview on the processor in seconds, no graphics card (`.pipeline/figs/quick.jpg`) |
| `make.py proof A1 face=1 "az=[20,110]"` | small picture, 560 x 700 |
| `make.py final A` | 1000 x 1250, one id, a family letter or `all` |
| `make.py pilot A1` | three sides in one scale |
| `strip.py proof\|final A1` | transformation strip of a pilot, `A1:1` only its second stage |
| `sheets.py [bilder familien umrisse neue aehnlich groessen tafel kontakt pilotmass piloten streifen tabelle seite]` | everything in `Docs/OverhaulV2/figuren`; `kontakt` = four contact sheets of all 88, `pilotmass` = the pilots next to a person |
| `dokument.py` | `Docs/OverhaulV2/CHARACTER_DIVERSITY_CATALOG.md` from the catalogue data |
| `pruefe.py` | check before handing over: links, sizes (45 MB in all), private paths |
| `cast.py H3 K2 "budget=900000"` | meshes for joint scenes, `.pipeline/cast/<ID>.npz` in the format of `multiverse.md` |

Pictures go through the shared queue by themselves (`run.py figures exec`), one place takes at most about five minutes. `n=2` sets the number of building processes; keep all of them together at four or fewer, and at one or two while others work (a figure needs up to 1.5 GB while it is built). Results and caches are in `.pipeline/figs` (not in git).

## How it works

| File | Job |
|---|---|
| `fig_a.py` to `fig_g.py` | the first 56, one function each, `@figure('A1', 'Eidritterin')` |
| `fig_h.py` to `fig_p.py` | the 32 new ones; `unit=20` means one metre of the model stands for 20 m (giants), `.2` for tiny ones |
| `forms.py` | tools for bodies without a skeleton: free volumes, many small parts, letters, paths |
| `folk.py` | people: body, head, hands, face, proportions, pose |
| `kit.py`, `coiff.py`, `drape.py` | clothes, armour, weapons; hair; simulated cloth |
| `mats.py` | materials |
| `sd.py` | shapes as distance functions, for the processor and as shader code |
| `studio.py`, `trace.wgsl`, `render.html`, `card.py` | light, path tracer, page in Edge, job control |
| `layout.py` | picture section and place of the grey 1.80 m person, from the measured outline |
| `katalog.py`, `neu.py` | all German texts: the 56 with the test questions; the 32 new ones, the judgement of the 56, the pilots |
| `strip.py`, `sheets.py`, `seite.py`, `dokument.py` | strips, sheets and table, page, catalogue |
| `cast.py` | mesh of every part, exact surface, normals and base colour baked on the card; fog, light beams and fine surface patterns are left out |

Metres, z up, a figure looks along +y, its right side is +x. `az` 0 is the front, positive turns the camera to the figure's right.

## Choice of the renderer

Two ways were open: distance fields on the graphics card, or the sculpting library in `Art/` with embreex on the processor. The first was built and kept, because cloth, fur, water, glass and paper need soft light and see-through materials. **The second way was not built to the end for comparison**; only the grey preview (`quick.py`) runs on the processor. Bodies, heads and hands are baked into volumes, hard parts are exact formulas.

The card is used gently: tiles of 128 x 128, one sample each, waiting after every tile, tiles shrink when one takes too long.

## Where the shapes come from

Bodies, heads and hands start from the MakeHuman base mesh that is already in the project (CC0, see `Art/human.py`). Everything else is written here. No picture service, no foreign models, no real people as models.

## Limits

- Faces are stylised, close to a painted maquette. Age, look and mouth work, fine skin does not.
- Hair is a few thousand thick strands. It reads as hair at the size of a whole figure, not in a portrait.
- The pictures show a pose. Gait, weight and rhythm cannot be judged from them.
- WebGPU has to be able to start in Edge without a window.
