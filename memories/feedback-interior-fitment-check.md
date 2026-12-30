---
name: feedback-interior-fitment-check
description: "Every interior/cabin change must be followed by a full clipping + fitment check (cabin poking out, shards, offsets visible from outside)"
metadata:
  type: feedback
---
Whenever an interior is fixed, swapped or shifted, check ANY AND ALL clipping and fitment before building: cabin faces poking through the body or around the glass (black triangles/teeth), cabin trim visible from outside where there is no glass, interior offset visible through the windows (Supra 2026-11-26: "you shifted the interior, now visibly off from outside"), seats/dash/door cards intersecting the shell, see-through gaps from both seats.

**Why:** 2026-11-26 the user found black triangle shards around the windows on all MW cars and a visibly misaligned Supra cabin after cabin swaps.
**How to apply:** run the exterior shard check (tools/check_exterior.py) + check_seethru/holescan + shaded outside renders from several angles, and compare to the last approved build. Related: [[feedback-fix-every-video-issue]], [[feedback-whole-interior]], [[feedback-interior-quality]].
