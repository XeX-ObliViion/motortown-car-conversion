---
name: feedback-kit-zfight-check
description: "Before installing any body kit / garage part, render it and check for texture glitching (z-fighting, dark shards); user asked 2026-10-19"
metadata:
  type: feedback
---
Always check new or changed body kits and garage parts for texture glitching before installing: flicker where two parts overlap, and stray dark shards or gaps at the seams. Use `ps2motortown/tools/render_kits.py <build_dir> <out.png> kit:<CODE>`: magenta marks flicker, and it prints a zfight %. Look at the 3/4 renders and compare against stock.

**Why:** the user found MW side skirts and bumpers on the Supra flickering and broken in game (2026-10-19). They said: "make sure to check for that texture glitching in the future".

**How to apply:** run it for every kit or part set on every affected car after ps_to_mt and before ue_build/pack, then fix the worst cases first. Related: [[ps2motortown]], [[motortown-car-standard]].
