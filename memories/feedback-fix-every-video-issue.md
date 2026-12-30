---
name: feedback-fix-every-video-issue
description: "When the user sends a video/screenshots to fix, go frame by frame and fix EVERY visible issue on every car shown, not a chosen subset"
metadata:
  type: feedback
---
When the user says "fix the issues in the video, check it frame by frame", fix ALL issues visible on every car in it, including ones they highlighted in earlier videos (e.g. the 350Z rear quarter window that kept being skipped). Only ask first when a fix is big; otherwise just fix it. Don't claim something is fixed without checking in-game-like renders from the user's camera angle, against the last approved build and the real car / reference screenshots.

**Why:** 2026-11-26 the user had to repeat the same 350Z, C6 and Viper window issues several times; fixes only "slightly covered up" problems.
**How to apply:** extract frames (OpenCV), list every defect per car per frame in a checklist, fix each, verify each with a matching render, and report per item. Related: [[feedback-whole-interior]], [[feedback-match-real-cars]].
