---
name: feedback-lamp-texture-colours
description: "How to pick blinker/reverse sections on a ported car's tail lamp (user rule 2026-11-28) + Viper/997 specifics"
metadata:
  type: feedback
---
Read the lamp texture: yellow/amber section = blinker, white/clear = reverse. Some cars use the brake light as reverse, rarely also as the turn signal.
MW Viper (that year): blinker = OUTER half of the clear strip below the tail lamp, reverse = INNER half; upper lamp = tail/brake only.
MW 997: blinker = the amber section of the (lit) tail texture. MW Clio: bottom slit = blinker (confirmed correct).

**Why:** user had to re-explain lamp layouts after blinkers lit the wrong spots on the Viper/997.
**How to apply:** every port, before building, render with BV_HILITE=Signal_ and compare with the texture colours; see [[feedback-research-lamp-layout]].
