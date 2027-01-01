# Most Wanted 997 Turbo: one shell per kit

## What this is
Each matching bumper pair carries a complete exterior, including stock. Front and rear meet at x = -10 cm. The skirt repeats the same sill faces. The shared Body keeps the cabin and other parts that stay put. Test mixed pairs separately.

## How to run it
1. Work in a fresh local folder with Python and NumPy. Set `P0` in `mwgeo.py`. Create `K/` before importing anything: the reader caches the expanded geometry there before prep creates the folder. Never reuse a different car's cache.
2. Put current mesh dumps in `raw/`: Body, front and rear bumpers for KIT00–04, skirts for KIT01–04, and the bonnet and wing for previews. Use JSON with materials, triangles, UVs and corner normals.
3. `cmpkit.py` and `shot.sh` are in this folder. Its `raw()` reads the dumps; shot.sh holds the work folder and Blender path.
4. Optional: `python prep.py` reads the geometry and stock/Kit 4 dumps and prints material matches. `python common.py` compares all shells with the dumped parts. Neither writes the replacement meshes.
5. `python build_all.py N` imports those readers, matches materials, clips the panels and writes 15 JSON files in `N/`: Body, ten bumper halves and four skirts.
6. Copy `Aero_Bonnet_KIT00.json` and `Aero_RearWing_STOCK.json` from raw into N for inspection only. In the preview copy, match paint to `Body` and apply the wing socket offset before judging the rear.
7. `bash kits.sh N fit S1,S2,U1 0 1 2 3 4` calls shot.sh and rc.py to render PNGs in `out/`. `python sheet.py checks.png fit S1,S2,U1 0,1,2,3,4` combines them (Pillow).
8. For a suspect spot, run `python seeblack.py N KIT04 eye target half` for a grid or `python pick.py N KIT04 eye target` for ordered hits. Use comma-separated xyz triples and a numeric half-width. Both print results.
9. Stage only the generated meshes and cook separately. `python pack.py` needs the cook, stage_receipt.json and original unpacked files/. It rebuilds newfiles/ and reopen/, checks slots and changed entries, and writes MW_997TT_P.pak. Use disposable work folders.

## What differs from the Viper
Line numbers refer to the 997 files. The Viper folder lacks prep.py, so the prep comparison uses the shared parent file.
- `common.py:4` looks up TT shells instead of VIPER shells.
- `prep.py:7,21` switches the shared CLIO body selector to TT; the unused hood selector still says VIPER.
- `mwgeo.py:3–28` expands the compressed blocks once and caches them instead of reading the file directly.
- `mwgeo.py:37–40` keeps the parsed part name rather than slicing at VIPER and records texture references.
- `mwgeo.py:48–51` supplies numbered material labels when the counts disagree instead of asserting.
- `mwgeo.py:54–57` points to 997TT geometry; its standalone diagnostic still names CTS parts.
- `build_all.py:5,110` uses Body rather than Body_01 and the 997-specific trim and badge slots.
- `build_all.py:33–40` gets material paths from the dumps without a fixed Viper grille path.
- `build_all.py:44–46` includes Body paint matches for every kit, not only stock.
- `build_all.py:47–53` votes by material and handles the unmatched KIT04 m5 decal as badging rather than forcing a grille or broad fallback.
- `build_all.py:50–54` assigns unmatched lamp faces from nearby matches and selects the signal strips by position and side.
- `build_all.py:58–63` moves all matched shell faces out of Body rather than retaining a shared subset.
- `build_all.py:88–92` removes the shared door lining and builds an inward-facing copy from each kit.
- `build_all.py:96–98` does not exclude WINDOW_TOP or transplant the Viper nose badge.
- `build_all.py:99–101` adds missing stock front arch walls on Kits 2–4.
- `build_all.py:102–106` rejects liner faces too near or through the paint before clipping.
- `build_all.py:107–109` uses the shell without its new lining for the repeated sill.
- `build_all.py:111` drops leftover black scoop backs.
- `build_all.py:112–113` moves the black mirror backing inward.

## Steps to start the next car
1. Set `mwgeo.py:P0` to the local `CARS/997TT/GEOMETRY.BIN` equivalent. Check compression, part names and the diagnostic selectors.
2. Change `TT_KIT0[0-5]_BODY_A`, `TT_{k}_BODY_A`, `TT_{kit}_BODY_A` and `KS` in the readers. Update the probe kit, stale hood selector and cmpkit lookups.
3. Verify `Body`, `Aero_FrontBumper_`, `Aero_RearBumper_` and `Aero_SideSkirt_` mesh names. Replace the paint slot `Body`, `Bottom`, `Tex_997TT_MISC`, `Tex_997TT_BADGING`, `Tex_AC997_BLACK`, `LeftSignalLight` and `RightSignalLight` from that car's dumps.
4. Set `CUT` from matching panel sections. Remeasure the lamp, lining, mirror, arch and sill limits. Check the seam and normals in Blender for every kit.
5. In pack.py change model prefix `MW_997TT`, wheel prefix `MW_997TT_`, output name and the expected 248 entries to the new car's verified values.

## Problems and fixes
- Stock panels showed through overlays as dark slits and torn edges. Give each kit its own complete shell.
- The stock door liner broke through narrower doors. Build each liner from its kit's door, 0.8 cm inward.
- A box ending at z 32 split strips reaching z 35 between headlights and signals. Select the entire strip by material and position.
- The source game gave two kits no cowl strip under the windscreen, so moving the stock strip out of Body lost it. After every build run `python lost.py DIR KIT` (what the old Body drew that the new kit has nothing near) and copy real losses from stock.
- A kit's front arch wall sat behind the cabin's footwell corner (black rectangle). Add the stock arch wall; pulling the cabin back opened holes in the footwell.
- Cabin pieces through the rear arch wall: tuck the corners 0.6 cm behind it, then compare the cabin view before and after.
- `python vis.py DIR KIT` counts cabin and lining visible from outside; every kit should match stock.

Line numbers above are from the first 997 version (2026-12-31); later additions shift them by up to 8 lines.

## Wider rear wheels (`wheel/`)
1. `../wfit.py`: room under the fender per kit. `pose.py`: hub height from a screenshot.
2. `dumpw.py` dumps the shipped wheel; widen it from its outer face (y' = face + (y - face) * k, divide normal y by k); `stage.py` duplicates the asset and stores the new mesh; cook.
3. `tables.py`: part row, vehicle row, blueprint rear track, with read-back. `mapscan.py` then `deal.py`: showroom car. The name index in `deal.py` is for build 27713750; rerun `mapscan.py` after a game update.
4. `pack.py`: three paks, asserts nothing else changed, keeps the old ones in `before/`.

Confirmed in the game by the user on 2026-12-31 (kits and rear wheels).

## Before the next car: find the right source file
- The disc holds several versions of a car. Test which one the shipped panels came from: the share of shipped vertices that are also vertices of each candidate shell must be 1.00 (C6: the Rework file, not the Remaster).
- Some `GEOMETRY.BIN` files are not packed (no `JDLZ` mark): read them as they are. Part names may have a stray letter in front.
- Saw teeth round the arches, doubled lips and stepped skirts in the game all mean the stock panel is still in `Body` under the kit.
