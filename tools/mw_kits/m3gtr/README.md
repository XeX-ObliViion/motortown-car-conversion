# BMW M3 GTR (MW_M3GTR), stock + Kits 1-6, whole shell per kit

Status 2027-01-01: kits look good in game, final sign-off by the user pending.

Code only. Run from a work folder of your own; the paths inside are examples.

1. `m3src.py` reads the unpacked GEOMETRY.BIN. **Source: the Rework IV BMWM3GTR**; the Remaster file only holds KIT00 and KIT01. The installed panels match it within .05 cm.
2. `mkmat.py` makes the materials the old build drew as plain black (grille, fog lamps, mesh, side vents, exhaust tips).
   `set_material_instance_texture_parameter_value` returns False in a commandlet even when it worked: read the value back instead.
3. `prep.py` writes the seven shells, without the faces that repeat the roof, rear lid and door handles kept on `Body`.
4. `common.py`, `filter.py`, `build.py`, `kidney.py` take the stock shell out of `Body`, cut each shell once at x = -10 and write the meshes.
5. No separate fender option, like every other MW car: the bumpers carry the fenders. The old fender meshes are one hidden triangle; their garage rows stay and do nothing.
6. `check.py` and `lost.py`: independent check against the source. `sides.py`: left/right compare per kit by culled rays. It finds modelling slips of the source.
7. `arch1.py`: Kit 1's left rear arch has two misplaced points in the source (a notch). The right side is clean and everything else equals the stock arch, so six stock faces replace them.
8. `shade.py` (normals only): door-gap strips that lean more than 10 degrees from the paint under them take its smooth normal (they showed as bright slits at the door corners); the arch patch takes its neighbours' normals except on the crease.

Left alone because they are real parts of the kits: Kit 4's scoop on the right rear quarter only, Kit 6's side exhausts.
