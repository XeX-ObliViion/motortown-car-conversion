---
name: motortown-car-standard
description: "Every car added to Motor Town must get the full 350Z treatment (parts, mirrors, interior, real performance) and the motortown-custom-cars skill must be kept updated"
metadata:
  type: feedback
---
For every car converted into Motor Town, replicate everything done for the 350Z: the car's own parts (engine, gearbox, rims, tyres, brakes), working side and room mirrors, a working interior (turning steering wheel, live and glowing gauges, correct seat/camera), garage paint, a dealer bay with explicit parts, and driving performance tuned to the real car's specs. Follow the per-car checklist in the skill `motortown-custom-cars` (template spec `ps2motortown/cars/350z.json`).

Wheel fitment is an explicit must-do per car: measure the arch openings (wheels.auto_arches) and check front vs rear in a side screenshot. The user noticed off-centre rear wheels on the stock and aftermarket rims.

Body kits must be checked per car (the user asked, 2026-10-18): rear wings mount on the RearWing socket, which must sit on the trunk lid with our ProStreet wings offset into it (check the game's Type-A..D wings too); the widebody needs its WIDEBODY shell flares (render the check before building); fit every wing and the widebody in game. Back up the car spec before big edits and verify it still loads afterwards (a bad write once truncated both specs).

Match the real drivetrain: an AWD car must be built AWD, never RWD (the user, 2026-10-18, 911 Turbo; skill: `drivetrain: "awd"`). Use the car's own ProStreet engine sound (pulled from SOUND/ENGINE TMX) rather than borrowing another engine's sound (the user, same day). Every car also gets working blinkers, dash indicators (MFD strip), brake lights on all rear lamps, AI-upscaled interior textures and masked badges.

Keep that skill updated with every new step, fix or lesson, in the same turn, indefinitely.

**Why:** the user said (2026-10-17) "mimic everything we have done so far for every car for their respective parts, mirrors, and performance… continue to update said skill."
**How to apply:** when starting any new Motor Town car, load the skill first and work through its checklist. Never ship a car that only "shows up". After each fix, edit the skill plus the MODLOG.

Related: [[ps2motortown]]

**Nexus first (user, 2026-10-21):** when unsure how to implement or fix something in Motor Town, check https://www.nexusmods.com/games/motortownbehindthewheel/mods first; an existing mod may already do it or show how. The reference for paintable rims is Maja's Wheel Works (mods/68): the 7.15+ wheel customization system works in multiplayer without server files.
