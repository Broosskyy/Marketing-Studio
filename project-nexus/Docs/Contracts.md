# Project Nexus: production contracts

World: **Meridian**, a sunlit harbour metropolis of pale limestone, white ceramic, oxidised copper and brass, with hanging gardens and canals. Late golden-hour light. Technology looks crafted: art-deco ribs, rounded ceramic shells, visible brass joints. Not a neon city. Nineteen years ago the **Faltung** (the Fold) stitched realities together. The invading game reality is the opposite of Meridian: hard cubes, black outlines of depth, saturated magenta, cyan, lime and yellow.

Hero: **Juno Varr**, sky courier, with the exosuit **HALCYON** (cream, coral-red, brass, teal glow, amber core). Companion drone: **Motte**, a brass moth. Boss: **Mawgrid**, the labyrinth eater. Everything is original. Never imitate a known character, brand, logo, car, weapon or map.

## Art pipeline
- `Art/nx.py` is the shared library (read it first). Run scripts with `/opt/bl/v/bin/python`. Each script lives in `Art/`, starts with `import nx; nx.reset()`, builds, exports `.nxm` files to `Resources/Models/`, and renders previews to `Docs/previews/`.
- Blender space, metres, +Z up, model faces **+Y**. Origin on the ground at the footprint centre unless stated. Export converts to Unity.
- Moving parts are separate nodes whose pivot is the joint. Names are lowercase with underscores. Attachment points are sockets (nodes without a mesh).
- Materials are referenced by name from `Resources/Data/materials.json`. Use existing names. If you truly need a new one, append it through a small locked edit and keep the fields identical. Never remove or rename.
- Vertex colour is written by the exporter (AO, edge wear, random, mask). `nx.mask(ob, 1)` marks parts for animated shiny lines.
- Colliders: `collider='mesh' | 'convex' | 'box'` on a node, or invisible low-poly nodes named `col_*`.
- LODs: same model, nodes `x` (lod=0), `x_lod1` (lod=1), `x_lod2` (lod=2). Nodes with lod=-1 always show.
- Quality bar: bevelled edges, layered construction, panel seams, bolts, vents, hoses, believable thickness, strong silhouette. No bare primitives. Render, look at the picture critically, and improve at least twice before calling it done. Previews at 900 px or smaller; do not view more pictures than needed.
- The machine has 4 cores shared by several workers: keep Cycles samples at 24 or lower and never run more than one render at a time.

## Git
Do not commit or push. The lead commits. Touch only the files named in your task.
