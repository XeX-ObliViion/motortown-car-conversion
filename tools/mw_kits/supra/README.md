# MW Supra: whole-shell kits

Code only. Status 2027-01-01: installed on the PC, user look pending, not signed off.

1. `prep.py`: source shells KIT00-05 from GEOMETRY.BIN (`../mwgeo.py`) to K/src_KIT0n.npz. Multiply y by -1 (positions and normals); the winding is then right by itself.
2. `cls.py`: which body faces are the stock shell (leave the body) and which are shared by all kits (roof, pillars, rear lid frame: stay).
3. `seen.py -- 0..3`: painted inner door skins seen from the seats or from outside on the stock car. `-- 4` names the faces at a picked spot.
4. `build_all.py`: writes Body, bumpers (complete shell cut once at x = -10) and side skirts (sill faces). Uses `build.py` for read, cut and write.
5. `stock_vs_installed.py -- 0..2`: new stock car against the installed one; only the cut line may differ.
6. `own.py -- KIT`: what of the body lies in front of the kit's own paint.

Lessons
- A cabin taken from another mod can bring its own painted door skins. They sit just under the stock doors and come through a kit with slimmer doors (black patches under the mirror). Drop only the ones never seen from the seats or outside.
- REVERSED WINDING MEANS A MIRRORED CAR. The first build forgot y * -1 and "fixed" the winding instead: the car looked fine because it is nearly symmetric, but the exhaust changed sides and badge faces did not match. Before building, compare every installed bumper face with the source: about 96 percent must match, and all badges and lamps (0 unmatched).
- Source material BADGING holds both emblems and side markers: take the slot from the matching installed face.
- Grille, intercooler and carbon have their own materials; the first conversion drew them plain black.
- `hide_dead_rows.py`: garage rows without a mesh get `bIsHidden` in the parts table. Never delete part or vehicle rows that a saved car may use: old saves then report errors at load.
