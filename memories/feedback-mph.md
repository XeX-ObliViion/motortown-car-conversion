---
name: feedback-mph
description: "The user wants car gauges (speedometers) to read in mph, not km/h"
metadata:
  type: feedback
---
The user wants speedometers on the Motor Town car ports to read in **mph** (asked 2026-10-19). Use the real US speedo range for each car and set the blueprint Speed ValueScale to 1.609344.

**Why:** the user's own preference.

**How to apply:** for every new port, set `gauge_ranges.Speed {max: <US mph range>, value_scale: 1.609344}` and paint the speed face in mph. Part of [[motortown-car-standard]].
