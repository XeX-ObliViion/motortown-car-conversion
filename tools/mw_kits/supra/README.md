# MW Supra: whole-shell kits

Code only. Status 2027-01-01: built offline, being checked, not installed, not signed off.

1. `prep.py`: source shells KIT00-05 from GEOMETRY.BIN (`../mwgeo.py`) to K/src_KIT0n.npz. Their winding is the reverse of ours: flip T, U and N together.
2. `cls.py`: which body faces are the stock shell (leave the body) and which are shared by all kits (roof, pillars, rear lid frame: stay).
3. `seen.py -- 0..3`: painted inner door skins seen from the seats or from outside on the stock car. `-- 4` names the faces at a picked spot.
4. `build_all.py`: writes Body, bumpers (complete shell cut once at x = -10) and side skirts (sill faces). Uses `build.py` for read, cut and write.
5. `own.py -- KIT`: what of the body lies in front of the kit's own paint.

Lessons
- A cabin taken from another mod can bring its own painted door skins. They sit just under the stock doors and come through a kit with slimmer doors (black patches under the mirror). Drop only the ones never seen from the seats or outside.
- The installed kit parts left out the emblems. Source material BADGING holds both emblems and side markers: take the lamp slot from the installed part, give the rest the badge texture.
- Grille, intercooler and carbon have their own materials; the first conversion drew them plain black.
