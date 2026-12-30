---
name: feedback-delete-ref-check
description: "Before deleting working data, search references with slashes normalised (specs mix C:\\\\Users\\\\... and / paths)"
metadata:
  type: feedback
---
Before deleting any working folder, search every live spec and script for it with backslashes normalised to `/` (e.g. `sed 's/\\\\/\//g'`), across all project folders.

**Why:** on 2026-12-13 the MW-dump cleanup grepped only forward-slash paths and deleted db/mw/CHEVELLE and MUSTANGSHLBYO, which the PS Chevelle and Shelby67 specs reference with backslash paths. Both had to be re-exported from Rework IV (identical result, but it was avoidable). The user asked me to be careful and double check each file.

**How to apply:** build the candidate list, run the normalised reference search, and exclude anything referenced; keep a deletion log with sizes. Related: [[ps2motortown]].
