---
name: feedback-strip-base-parts
description: "every Motor Town port must lose ALL of the base car's own body parts (hood, bumpers, wing, skirts, fenders, lamps, roof, trunk, bullbar)"
metadata:
  type: feedback
---
Delete every part that belongs to the base vehicle on every port. make_mt_assets does it automatically (BASE_BODY_SLOTS), unless the port supplies its own part for that slot.

**Why:** the user (2026-11-13), after the Unicorn C5 came out with the Tuscan's hood panel and white bumpers: "from this point forward delete all parts from the old vehicle make sure to update and check the skill we created for the conversion process so you dont forget this step again." The skill had already noted this (the Cora's leftover parts on the M3), and I still missed it.

**How to apply:** on every build, read the `base parts removed` lines. On the first look, check the nose, tail, hood, roof and sides for anything that isn't the source car, and bump the dealer spot version. The skill motortown-custom-cars, checklist step 4, has the rule. Related: [[feedback-delete-stray-parts]], [[motortown-car-standard]].
