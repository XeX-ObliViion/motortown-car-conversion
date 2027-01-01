# Dotty: start here

Read this before any Motor Town job, then use the parts the job names. The job text always wins over this page.

| Need | Read |
|---|---|
| How anything was done, every known fix | `skill/motortown-custom-cars/SKILL.md` (search it, it is long) |
| How the user wants cars to look and work | `memories/README.md`, then the files it lists |
| Body kits over the stock body | `tools/mw_kits/README.md`; whole examples in `tools/mw_kits/viper/` and `tools/mw_kits/skyline/` |
| Next MW car with kits (whole shell per kit) | `tools/mw_kits/p997/README.md` (steps, traps) and `build_all.py`, newest version; `lost.py` / `vis.py` check a build; `seeblack.py` / `pick.py` find what shows through |
| The newest car done that way (Corvette C6) | `tools/mw_kits/c6/README.md` |
| The newest cars done that way, best examples to copy | `tools/mw_kits/p993/README.md`, `tools/mw_kits/cayman/README.md` |
| Broken door lines, wheels, lamps, brake discs | `tools/mw_kits/skyline/door.py`, `kitnorm.py`, `wheel.py`, `lamps.py`, `disc.py` |
| Engine idle | `tools/mw_kits/viper/idle/` |
| A new game build came out | `docs/game_update/README.md`, `tools/game_update/` |
| Queue rules | `skill/dotty-queue/SKILL.md` |

## Facts that save time
- Mesh JSON: `{materials: [[slot, path]], triangles: {id: [slot index, [3 points], [3 uvs]]}, normals: {id: [3 normals]}}`.
  Units cm, x forward, y right (left side = negative y), z up. Outward face normal = `-cross(p1-p0, p2-p0)`. The game hides back faces.
- Texture row = the raw `v` of the dumped meshes. Older notes that say `1 - v` are about the OBJ pipeline.
- Paint is the slot `Body_01` (or `Body`, `Body_0`, per car). Lamps need exactly one live slot per lamp name.
- The stock `Body` mesh is always drawn. Kits are separate parts on top of it.

## Rules
- Write only inside the job's `write_paths`. Never open or stop the game, install, upload, publish or delete.
- Never print the game's archive key, and never put game files, models, paks or server details in this public repository.
- Report facts with ids and numbers. Say "not checked: reason" when a step did not run. If a step is unclear, stop and say so.

## Before judging a kit render (Cayman S, 2027-01-01)
- A whole panel missing in a render is not proof that it is missing in the car. Count the paint faces there first. Linings lying exactly on the paint make the Blender render see through it: leave opposite-facing non-paint faces within 0.3 cm out of a render-only copy.
- Paint and glass slot names differ per car (`Body_01`/`Window` or `Body`/`Windows`): set them in the render script, or paint renders black.
- Find the source of EVERY kit, not just stock. The Cayman's stock body and Kit 2 match the Rework IV KIT00 and KIT02, Kit 3 mostly matches Rework KIT04. Against the Remaster Edition file, ALL its kits match (KIT00-05, 91-96% of points at offset 0; the rest are cut edges). Try both games' files before saying a kit has no source.
