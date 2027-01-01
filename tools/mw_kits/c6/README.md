# Most Wanted Corvette C6: whole shell per kit

Same method as `../p997/`. Status 2026-12-31: installed on the PC, not yet confirmed in the game.

1. `src.py`: which source file the shipped panels came from (share of matching vertices must be 1.00).
2. `build_c6.py`: Body without the stock panels, plus 10 bumper halves and 4 skirts, from shells saved as JSON. Lining copies may be moved by a fixed 0.8 cm: look for reversed copies at an offset too, or dark pieces stay over the door.
3. `trim.py`: removes panel seam strips (material DOORLINE) on the nose and in the Kit 2 rear vent. The source game draws seams as thin strips over the skin. Painted in body colour they stick out past the arch edge or cross a vent. Remove a strip only when real paint lies within 1 cm behind it.
4. `stage.py`: matches slots by name AND material. The C6 Body has two materials under each of LeftTailLight and RightTailLight.

A bumper cut off at a flat plane can leave a real hole in the hood (C6 Kit 1, x 158-162). The whole shell closes it.
Dark patches round the roof in Blender renders come from lining that lies exactly on the paint. Check in the game before changing them.

## Wheels (2027-01-01, car complete)
Real base C6 widths: front 24.5 cm, rear 28.5 cm (the source wheel is 22.5 all round). `wheels/widen.py` stretches the mesh inward from its outer face, and the half track moves the face to about 1 cm inside the fender (80.2 front, 80.5 rear).
Rear = new row `MW_CORVETTE_2` with its own meshes (`tables.py`); the showroom car only needs the name number changed on Wheel2/3 (`deal.py`; `mapscan.py` finds the map name index, which differs per car).
`fit.py` checks the tyre against every kit at ride height and 5 cm up. Ride height must give 0 crossings; compare full bump with the old wheel.
