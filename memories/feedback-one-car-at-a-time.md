---
name: feedback-one-car-at-a-time
description: "Work strictly one car at a time - finish, verify, build+install that car alone, user checks, then next"
metadata:
  type: feedback
---
2026-11-27: "i thought i said one car at a time?" - I had drifted into fixing 9 cars in the specs at once again.
Rule: pick ONE car, fix everything reported on it, verify it myself (renders of the reported spots + cluster + outside,
gates), build + install that car alone (game closed), tell the user it is ready, wait for their check, then the next.

A car is NOT done when its spec is fixed: done = built + installed + reported. 2026-11-27 I fixed the 993 in its
spec (the first car the user asked for), never built it and moved on - the user found it still broken in game.

**Why:** a night of blanket multi-car work broke every car and the user lost trust; they want each car verified and
done before moving on, without having to remind me.
**How to apply:** never start a second car while one is unfinished; keep a short per-car status list in MODLOG so
nothing gets forgotten. Related: [[feedback-no-blanket-passes]], [[feedback-fix-every-video-issue]].
