---
name: feedback-delete-stray-parts
description: "on every port, check for source parts that must be deleted (underside/backfacing geometry, duplicate layers poking through)"
metadata:
  type: feedback
---
On every port, check for and remove parts that show through or don't belong. Typical culprits are AC "backfacingGeo" hood and trunk liners, low-poly engine-bay shells, and duplicate glass or tint layers. Also check every texture really carries colour: AC multimap materials are grey AO, and the colour comes from the detail texture and the skin's metal_detail_* files.

**Why:** the user (2026-11-13), on the first Unicorn C5 build, saw white rims, a grey untextured interior and black hood-liner geometry showing through the hood: "check the wheel textures and make sure to always check for parts that need deleted".

**How to apply:** before the first build, render the hood, trunk and cockpit areas (kn5_view.py) and list any part whose name or material says liner, backfacing or LOD. Bake the AO × detail colour for rims and the interior. This is the opposite side of [[feedback-keep-source-parts]]: keep the real extras, delete the junk. Related: [[feedback-match-real-cars]].
