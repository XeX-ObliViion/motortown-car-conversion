---
name: feedback-no-blanket-passes
description: "Never run automatic whole-car fix passes (fix_exterior, lining) across cars; targeted per-car fixes shown before building"
metadata:
  type: feedback
---
2026-11-27: the round-8 build broke every MW car (black shards, flat untextured dashes, blank dials, blocky window
outlines). Cause: tools/fix_exterior.py + cockpit_patch --lining run on all cars and signed off on checker numbers and
Blender renders; 14 cars shipped in one build. All specs rolled back to *.before_extfix.json.

**Why:** the user lost a day; "everything you did yesterday was a waste of resources".
**How to apply:** fix only the exact spots the user reports, one car at a time, using what the project already knows (MODLOG, skill,
per-car specs and past fixes). Verify it myself (render the affected view + cluster/dash, compare with the last good
state) - the user should NOT have to review renders; long reports were not the problem. Never batch-install many cars
on checker results. Related: [[feedback-fix-every-video-issue]], [[feedback-interior-fitment-check]].
