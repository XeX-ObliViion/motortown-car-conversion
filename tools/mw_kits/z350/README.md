# Most Wanted 350Z: whole shell per kit, separate doors

Same method as `../c6/`, but simpler. Status 2027-01-01: installed on the PC, buddy check and in-game look pending.

1. `match.py GEOMETRY.BIN 'KIT0._BODY_A$'`: share of installed kit vertices found in each source shell. Bumpers must be 1.00; skirts are a little lower because we lifted their edges. A packed file (JDLZ blocks) must go through `mwgeo.unpacked` first. Delete `K/geo_unpacked.bin` when changing source files: it is a cache.
2. `snap.py`: writes each shell with its FINAL game slot, voted from the installed meshes. Source materials are only numbered here (m0, m1, ...) and the numbers differ per kit. Groups with no match take the slot of the same group on stock.
3. `build.py` (by Dotty): stock shell out of Body AND out of Door_L/Door_R, whole kit shells into the bumpers, cut at x -10.
4. `audit.py`, `poke.py`: our own checks. The mirror cups always show up in `poke.py` (32 faces).

Lessons
- A car with separate door meshes: a kit's door skin differs from the stock door, so the stock door sticks through the kit. The door paint goes with the bumper shells, the rest (glass, mirror housing) goes into Body, and the door mesh keeps one hidden triangle. The doors no longer swing. **The door component must keep collision or nobody can get in** (350Z, user 2027-01-01): a box over the door (138x35x88 cm, outer side past the widest kit), `CollisionEnabled=QueryOnly`, trace flag UseSimpleAsComplex, hidden triangle at the box centre. Before installing any car whose door meshes changed, check the cooked Door has BoxElems (`tools/mw_kits/z350/stage.py`).
- Left/RightSignalLight have different materials in front and rear (`_F`, `_R`). Choose the path per bumper half. A "stop on conflict" rule without this stops the job.
- **Compare the pak size with the installed one before installing.** The mesh dump reads the SOURCE model. A car built with `reduce` in its spec (350Z cabin: 0.5) ships a smaller RENDER mesh, and our staging turns that reduction off, so the cabin doubled (pak 58 -> 71 MB). Fix: `dumpr.py` dumps the old Body's RENDER_DATA; use its cabin faces together with the new outer faces (59 MB).
