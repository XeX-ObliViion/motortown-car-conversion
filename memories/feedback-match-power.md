---
name: feedback-match-power
description: "Car ports must MATCH the source car's hp and torque, never scale them; verify boosted cars actually reach the rated hp"
metadata:
  type: feedback
---
Every port's engine must match the source car's rated horsepower and torque as closely as possible. Never "scale" or adjust them. If the car has boost, test (compute with the game's boost gain) that it really makes near the rated hp.

**Why:** the user said this already for the Mustangs. The Silverado (2026-11-19) still came out under 600 hp because the figures were adjusted instead of matched.

**How to apply:** take the source mod's ui hp/torque (or power.lut × boost) as the target. Build the torque curve and boost row so that the in-game peak hp and torque equal the target. Print the expected in-game peak hp per build and compare. Related: [[feedback-port-drivetrain]]
