---
name: feedback-gauges-mirrors-gate
description: "never hand over a car port without verified gauges and mirrors; run check_gauges.py + check_mirrors.py before every build"
metadata:
  type: feedback
---
Never hand the user a car build whose gauges or mirrors haven't been verified. After ps_to_mt and before building, run `tools/check_gauges.py cars/<car>.json` and `tools/check_mirrors.py cars/<car>.json`; the build scripts stop on failure. Aim mirrors with `tools/aim_mirrors.py` from the car's own eye; never copy another car's angles.

**Why:** the user (2026-11-13), after the Heat RX-7 shipped with its cluster swallowed by the steering-wheel extract, half the cabin on the glow material and mirrors aimed at the sky: "there should never be a car rendered with no gauges or mirrors we established this in the skill before."

**How to apply:** the skill motortown-custom-cars has the gate section (uv_split needs a box3d; the wheel extract is limited to the wheel's own slot). Related: [[motortown-car-standard]], [[feedback-strip-base-parts]], [[feedback-delete-stray-parts]].
