# Most Wanted Cayman S: whole shell per kit, kit art restored

Same method as `../z350/`. Status 2027-01-01: installed on the PC, not yet confirmed in game.

1. `snap.py`, then `snap2.py`: each kit's complete shell with its final game slot. Slots come from the spec's texture table by texture hash, no voting. `snap2.py` adds the three kit textures the port had as flat black.
2. `common.py` + `build.py` (by Dotty): stock shell out of Body, kit shells into the bumpers, cut at x -10, skirts repeat the sill faces.
3. `tex.py`: decodes the add-on car's TEXTURES.BIN (one JDLZ block per texture) to PNG. `stage_tex.py`: imports new textures and makes their materials from an existing one.
4. `poke2.py`: cabin faces outside a kit but NOT outside stock. Plain `poke.py` lists 589 faces on stock too (glass area), so only the difference to stock means anything.
5. `pack.py`: swaps the cooked files into a copy of the installed pak. Set the expected file count per car (here 526): a count copied from another car stops it.

Lessons
- **Decode every texture the kits use.** A hash missing from the spec's table falls back to black `Bottom`: here the front side marker and the grille and mesh inserts.
- **A badge sheet is a cut-out.** Drawn opaque it puts black boxes round door handles and strips on the roof. Parent its material to M_TexMasked. Check the alpha first (`tex.py` PNG over a bright colour).
- **Black patches in a preview are not always holes.** Inward `Bottom` linings that lie on the paint show as black or see-through in Blender. Render once without them (`pv.py`) before fixing anything.
- **Dark smudges on arch lips in a preview:** the renderer joins equal points and averages their normals. `RAW=1` uses the exact file normals. Only fix what is still there then.
