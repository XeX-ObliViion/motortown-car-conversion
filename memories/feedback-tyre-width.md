---
name: feedback-tyre-width
description: "every port: check tyre WIDTH front and rear in game, not just the outer edge position; rear-only wheel meshes are ignored by the game"
metadata:
  type: feedback
---
Always double-check each port's tyre width (front and rear) against the source car, not only where the outer edge sits.

**Why:** the AC RX-7 drag rears (42 cm) showed as the 20 cm fronts: the game ignores a wheel part's RearLeft/RightWheelMesh (at least on the Magis), so the outer edge looked right but the tyre was far too skinny (user 2026-11-12).

**How to apply:** for cars with different rear wheels, set spec `rear_wheel_part: true` (make_mt_assets adds a `<CAR>_REAR` wheel row with the rear meshes) and `Wheel2/Wheel3 = <CAR>_REAR` in part_overrides and the dealer spot parts. Ask for a rear-view screenshot to confirm. Related: [[motortown-car-standard]], [[feedback-ride-height]].
