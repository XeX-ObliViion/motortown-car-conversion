---
name: feedback-gtr-awd
description: "Every GT-R and 997 Turbo port must be AWD (spec drivetrain "awd"); check every port's real drivetrain"
metadata:
  type: feedback
---
All GT-R generations are AWD; any GT-R port (R32/R33/R34/R35, PS/MW/Heat or later) gets spec `"drivetrain": "awd"`.

**Why:** the user, 2026-11-01; the MW and Heat R34 specs had silently lost the PS R34's awd key when copied (mw_twin / template copy), so they drove RWD.
**How to apply:** when copying a spec from another car, carry `drivetrain` over and check the real car's drivetrain. Related: [[feedback-base-resemblance]], [[motortown-car-standard]].

2026-11-28: the MW 997 Turbo was also RWD (Fortem base, no drivetrain key) until the user noticed; the real 997 Turbo is AWD. Check the real drivetrain of EVERY port, not only GT-Rs.
