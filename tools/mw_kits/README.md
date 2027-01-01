# Seamless Most Wanted body kits
Rebuilds a MW car's torn kit parts as the kit's complete original shell, laid on the always-visible stock body. Made for the Clio (Kits 4, 5).
Not a one-click tool: car names, slot map and the per-kit blocks in build.py are Clio values. No game assets here.

1. New work folder in ~/mt-work; copy these scripts. Unpack the installed pak to files/, copy the car's .uasset/.uexp to src/, dump the current meshes to raw/<name>.json (inspect_diablo.py in the editor), make the ue/ mini project (copy clio_1229/ue without Saved).
2. Replace CLIO / MW_CLIO, set P0 (GEOMETRY.BIN path) in mwgeo.py, the material -> slot map in ideal.py, the entry count in pack.py.
3. `python prep.py; python ideal.py` -> K/shell_KITnn.json = the original look. Render it first: shot.sh TAG views K/BodyNoShell K/shell_KITnn.
4. `python open.py` prints where the kit lies behind the stock body (nothing can hide stock there). Decide per recess: fill flush (FILL in build.py), stock panel as floor, or mesh panel in front.
5. `python build.py KITnn` -> N/. Render next to the original: circled views first, then ZEBRA=1 (reflection stripes). shot.sh calls can run in parallel.
6. After any change to a shared rule, rebuild the finished kits and cmp with the old output: they must be identical.
7. N/*.json -> in/<name>.new.json + .new_norm.json (keep the finished kits in in/), `bash make.sh` = stage, cook, pack. Must report only the expected changed files.
8. Snapshot folder + Dotty audit, install when the game is closed, log it.

## Stock body in front of the kit over a large area (Clio Kit 1)
`variants.py` turns build.py into the Kit 1 build (bD.py), then `post.py IN OUT` moves the kit's own faces just over the stock paint. `run_kit1.sh TAG` = build + move + renders. `sec.py out.png x,x,.. folder` draws slices (red stock, green original kit, blue result): look at these before choosing a method. Numbers in post.py are Clio boxes.

## Before installing: check for overrides
List every pak in the game folder that holds files of the same car. An older override with a higher priority number wins silently, and the game then shows old kit parts on the new body (M3 GTR: missing doors).
