---
name: feedback-driver-eye
description: "Motor Town ports - camera from the source car's DRIVEREYES, seat so the player head is at the camera; never hand-tune eye height"
metadata:
  type: feedback
---
Driver camera = source mod's real driver eye (AC car.ini DRIVEREYES via tools/ac_acd.py); driver seat = eye - 64 z so the player model's head is at the camera; steering wheel on its own socket (no offset).

**Why:** 2026-12-13 the Lotus was "undriveable": I kept trading camera height (dials vs looking down) and lowering the wheel; user: seating must match where the player head is, never feel like touching the roof.

**How to apply:** every port's cockpit. Details in skill motortown-custom-cars ("Driver position" rule). Related: [[feedback-whole-interior]], [[motortown-car-standard]].
