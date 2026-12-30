---
name: feedback-interior-quality
description: "Converted car interiors must be high detail; never ship a rough low-poly game cabin (e.g. MW 2005 cabins) - source a detailed cabin of the same real car"
metadata:
  type: feedback
---
A converted car's interior must never be low quality. The 2005 Most Wanted cabins (Cayman, M3) are too rough: low poly, a 512 px texture, jagged dials, and a crude built steering wheel.

**Why:** On 2026-11-24 the user saw the MW Cayman and M3 cabins in first person and said: "the interior is far too rough when converting cars it should never be this low quality."

**How to apply:**
- For every port whose source cabin is low detail, put in a high-detail cabin of the same real car. The proven route is the MW Supra, which got the AC Supra cabin through tools/spec_gen/mw_supra_accabin.py (geo/prefix/xform parts + shifted gauges, wheel and eye).
- Search unencrypted AC or BeamNG models of that exact car. Never use CSP-encrypted ones.
- Then audit the whole cabin against real photos ([[feedback-whole-interior]]).
- Gauges drawn on a small texture must be upscaled so the dials are crisp.

Related: [[motortown-real-interiors]], [[feedback-match-real-cars]].
