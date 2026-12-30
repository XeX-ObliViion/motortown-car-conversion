---
name: feedback-ride-height
description: "Every Motor Town car port gets a ride-height check against the real car's ground clearance (web lookup); build auto-compensates spring sag"
metadata:
  type: feedback
---
Check every car's ride height against the real car (ground clearance / photos, look it up in the browser; Doug DeMuro reviews help) on every build.

**Why:** after springs were stiffened x2.5 (2026-10-31), cars sat high (MW Viper ~6-11 cm up); user 2026-11-01: "please do that same ride height check on all cars from now on."

**How to apply:** make_mt_assets lowers wheel mounts by the sag the stiffer springs remove (prints "ride height: WheelN mount +x cm"). Specs whose stance was tuned on stiff springs set "stance_after_stiff": true (Heat R34 only; the Diablo gets it, user 2026-11-02). Higher mount z = lower body. Still compare the result to the real car's clearance. See [[motortown-car-standard]], [[feedback-match-real-cars]].
