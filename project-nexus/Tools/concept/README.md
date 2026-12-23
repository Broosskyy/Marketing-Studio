# Concept studio

Makes every picture of the 56 character concepts from code: figures, family sheets, outlines, size comparison, pilots, transformation strips, table and the page to choose from. Nothing here goes into the game.

## Run

Python: `.pipeline/v313/Scripts/python.exe` (numpy, scipy, Pillow, scikit-image), always with `-B`. Edge is needed for the pictures. No network, no other programs.

| Command | Result |
|---|---|
| `make.py quick A1 B3` | grey preview on the processor in seconds, no graphics card (`.pipeline/figs/quick.jpg`) |
| `make.py proof A1 face=1 "az=[20,110]"` | small picture, 560 x 700 |
| `make.py final A` | 1000 x 1250, one id, a family letter or `all` |
| `make.py pilot A1` | three sides in one scale |
| `strip.py proof\|final A1` | transformation strip of a pilot |
| `sheets.py [bilder familien umrisse aehnlich groessen piloten streifen tabelle seite]` | everything in `Docs/OverhaulV2/figuren` |

Pictures go through the shared queue by themselves (`run.py figures exec`), one place takes at most about five minutes. `n=3` sets the number of building processes; keep all of them together at six or fewer. Results and caches are in `.pipeline/figs` (not in git).

## How it works

| File | Job |
|---|---|
| `fig_a.py` to `fig_g.py` | the figures, one function each, `@figure('A1', 'Eidritterin')` |
| `folk.py` | people: body, head, hands, face, proportions, pose |
| `kit.py`, `coiff.py`, `drape.py` | clothes, armour, weapons; hair; simulated cloth |
| `mats.py` | materials |
| `sd.py` | shapes as distance functions, for the processor and as shader code |
| `studio.py`, `trace.wgsl`, `render.html`, `card.py` | light, path tracer, page in Edge, job control |
| `layout.py` | picture section and place of the grey 1.80 m person, from the measured outline |
| `katalog.py` | all German texts, answers to the test questions, pilots |
| `strip.py`, `sheets.py`, `seite.py` | strips, sheets and table, page |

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
