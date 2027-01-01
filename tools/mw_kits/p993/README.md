# Most Wanted 993 RWB: shared BASE plus a body per kit

Status 2027-01-01: built, see the journal for the install state. Whole-shell method of `../cayman/`, with a source that has a `BASE` part (always shown) and `KIT0k_BODY` parts.

1. `lst.py <car folder>`: unpacks a JDLZ-packed GEOMETRY.BIN to `K/<car>.bin` and lists the parts. Part names here start with a digit (`993RWB_...`), so the name pattern in `mwgeo.py` must allow that.
2. `diffk.py`: what each kit really changes against stock. Run this first: Kit 2 is identical to stock, Kits 1, 3 and 4 change only the front bumper, Kit 5 is a wide body with cage and banner.
3. `mapq.py`, `snap.py`: final slots by the COLOUR of the texture under each face, not only by texture hash.
4. `common.py`, `build.py` (by Dotty), `audit.py` (our own check).
5. `stage.py`: also makes a mesh for a garage row that had none.

Lessons
- **Cut kits at mid-door, not at the bumper.** The old cut at x 158 went through the front bumper corner and left torn ends and loose triangles at the arch.
- **A badge sheet can also hold the black trim.** Here the sheet is opaque and its black texels are the window seals, panel gaps, grilles and wheel wells. Treating the whole sheet as a see-through decal over paint made all of them body colour. Dark texels = `Bottom`, artwork = the badge texture, crest = decal over paint.
- **Classify lamps by texel colour.** Amber texels = turn signal. A box that fits the stock bumper misses the lamps of other kits.
- **Compare the garage rows with the meshes in the pak.** A kit without its own sill got a side skirt row but no mesh.
- Faces "missing" round the door mirrors are the source's mirror glass, replaced by the working mirrors.
- **A signal behind a clear lens is invisible.** The game draws lamp covers solid. Shoot rays from the front, 45 degrees and the side at every signal face; if a lamp face blocks them, give the cover faces over the amber the signal slot and the amber art (`amber.py`).
- **Measure the arch opening, not only the lip top.** Take the paint edges before and behind the axle at several heights (`lip.py`); their middle is the axle x. Here the rear axle stood 3.2 cm too far forward (`axle.py` moves it in the blueprint).
