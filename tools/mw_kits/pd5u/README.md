# PD5U police Corvette (MW_COPSPORT): kits taken from the finished C6

Code only. Status 2027-01-01: installed on the PC, user look pending, not signed off.

1. `cmp.py`: are the kit parts the same faces as a car that is already done? Here all of Kits 1-4 equal the old C6 parts, so the approved C6 shells are reused with this car's own materials. Run this before building any sister car.
2. `build.py`: the body loses exactly the faces the C6 body lost; the stock halves get them back, cut at x = -10.
3. `rays.py -- KIT`: what shows first from outside, compared with a reference. It builds one tree per direction from the faces that look at the viewer. Stepping over back faces on a single ray skips panels that share the same plane with a lining.

Lessons
- Panels are not all: the inner lining of the stock fenders and the strobes fixed to the stock bumper must leave the body too, or they show in the arches and float on the kits.
- The game finds lights by slot name from one list (signals, tail lamps, EmergencyRed / EmergencyBlue). Signals work in bumper parts; strobes in bumper parts still need a look in the game.
- `flag.py` names the body faces seen first on a kit but not on the approved car. `v2.py` moves what it found: the lining of the stock BUMPER panels and the stock rear wheel-well tops. Look for reversed copies of the old bumper parts too, not only of the panels that moved.
- `eye.py` compares what can be seen outside from both seats, before and after.
- For clean side previews leave out inward black lining that lies on the paint.
- `lab.py` + `seal.py`: black cubes around the windows. `slit.py` / `slit2.py` `-- <Body.json> <1-4>`: new gaps after the change, and whether they look through the glass (normal) or beside it.
- `seal2.py`: seal under the paint beside the hatch glass + fresh normals (buddy check). `ids.py`: flat picture with back faces removed before casting.
