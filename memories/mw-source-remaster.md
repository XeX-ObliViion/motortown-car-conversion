---
name: mw-source-remaster
description: "ALL Most Wanted assets (geometry, textures, interiors, sounds, kits) come from the MW Remaster Edition install, never Rework IV unless the user says so"
metadata:
  type: feedback
---
Use "C:\Program Files (x86)\needforspeed\Need For Speed Most Wanted Remaster Edition" (CARS\<CAR>\GEOMETRY.BIN / TEXTURES.BIN, SOUND\ENGINE GINs, GLOBAL) as the source for everything Most Wanted related. Do not use Rework IV ("D:\SSD GANG\Need for Speed - Most Wanted Rework IV") unless the user specifically instructs it.

**Why:** user 2026-11-06 (said twice): their in-game references come from the Remaster; Rework IV swapped models (its stock Corvette has the C6.R caged interior with broken vertex counts) and it caused mismatches.

**How to apply:** export with ~/tools/assetdumper-vfix-x86 (`export <file> -g MostWanted -o <dir>`; the 64-bit build silently drops compressed textures). Existing MW ports and the MW engine-sound loops were built from Rework IV: re-source them from the Remaster when revisiting (check differences first). Related: [[ps2motortown]], [[feedback-original-sounds]], [[feedback-match-real-cars]].
