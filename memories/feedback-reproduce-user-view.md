---
name: feedback-reproduce-user-view
description: "car-port screenshot fixes: recreate the user's exact view, pick the faces there, verify from that view"
metadata:
  type: feedback
---
For each circled issue in a user screenshot: render the same view (eye/angle, inside or outside), pick the exact faces at the circled spot, then confirm the fix from that same view, never only from my own angles.

**Why:** round 4 (2026-12-12) missed most issues. I fixed causes I had guessed and checked them from other angles. The R34 wheels even moved 12 cm unseen, because the renders don't draw wheels.

**How to apply:** if a change touches wheels, brakes or arches, check the printed "wheel arches: measured" values. Glass and lining fixes on a car also need the outside view. Related: [[feedback-fix-every-video-issue]], [[feedback-no-blanket-passes]].
