---
name: feedback-original-sounds
description: "Car ports use the source game's original engine sound files (MW confirmed; try for other NFS games too)"
metadata:
  type: feedback
---
When importing a car, always try to use its original engine sound from the source game (at least Most Wanted; ProStreet/Carbon/Heat untested).

**Why:** user 2026-11-02 after the Clio got MW's own recording: the stand-in Motor Town sound was "nothing like the actual car".

**Scope (user 2026-11-02):** only when the engine was recreated from the source game's data. An engine taken from another mod (e.g. the Supra's More Tuning 2JZ) or the user's own pick (M3 GTR's S58) keeps its sound. MW twins of PS cars get their own MW_* engine row copied from the PS engine, so the PS car keeps its own sound.

**How to apply:** MW: SOUND/ENGINE/GIN_*.gin -> vgmstream-cli -> tools/gin_loops.py (idle/mid/high loops) -> Scripts/import_sounds.py (run with MSYS_NO_PATHCONV=1 from Git Bash) -> spec engine with base_asset Cars/Parts/Engine/S58 (only S58 imports SC_V8Engine; others silently kept the stand-in sound, Clio bug) + `sound_cue {cue_base, dir, pitch_rpm}`. For other games, find the equivalent engine banks first. See [[motortown-car-standard]].
