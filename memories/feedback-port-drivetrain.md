---
name: feedback-port-drivetrain
description: "Every new car port uses the source car's/mod's own drivetrain data (engine curve, boost, gear ratios, final drive)"
metadata:
  type: feedback
---
For every new car: import the source car's own drivetrain (engine torque curve incl. forced induction, gearbox ratios, final drive, diff) as our custom parts, the way all ports have been done. Only when that is impossible (e.g. the game has no gearbox with that many gears) use a More Tuning part as the base (e.g. bmwS65DCT7 for a 7-speed DCT: copy its asset into ~/mt-work/unpacked first) and put the source ratios on it.

**Why:** user 2026-11-16 ("port the drivetrain in the mod" / "anytime we add new cars ... add that car's drivetrain"), after I proposed estimated numbers and a guessed gearbox for the S550 drag build.

**How to apply:** read the source data (BeamNG jbeam mainEngine torque table, torqueModMult, supercharger/turbo, gearbox gearRatios, finaldrive gearRatio; AC power.lut/drivetrain.ini; NFS tables) and convert; never invent figures when the source has them. Related: [[motortown-car-standard]], [[feedback-original-sounds]].
