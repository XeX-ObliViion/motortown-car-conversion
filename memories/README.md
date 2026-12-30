# Working rules and lessons (Claude Code memory files)

Each file is one rule learned while porting cars. Copy them into your own Claude memory folder, or just read them. Private notes (server, accounts, other games) are not included.

- [motortown-car-standard](motortown-car-standard.md): Every car added to Motor Town must get the full 350Z treatment (parts, mirrors, interior, real performance) and the motortown-custom-cars skill must be kept updated
- [motortown-real-interiors](motortown-real-interiors.md): Each ported car's interior must follow real-world reference of that exact car, not a shared base layout
- [feedback-mph](feedback-mph.md): The user wants car gauges (speedometers) to read in mph, not km/h
- [feedback-kit-zfight-check](feedback-kit-zfight-check.md): Before installing any body kit / garage part, render it and check for texture glitching (z-fighting, dark shards); user asked 2026-10-19
- [feedback-panels-as-skin](feedback-panels-as-skin.md): Body-kit panels (widebody fenders, skirts, bumpers) must look and work like the original body panel: no clipping, misalignment or stock panels showing underneath
- [feedback-research-lamp-layout](feedback-research-lamp-layout.md): Before finishing each car build, look up the real car's front + rear turn-signal (and reverse/brake) layout and verify they light
- [feedback-match-real-cars](feedback-match-real-cars.md): Every Motor Town port must visually match its real-world car (interior and exterior); research photos/videos in the built-in browser
- [feedback-base-resemblance](feedback-base-resemblance.md): Motor Town ports: pick the base car that most resembles the real car; mid-engine long-wheelbase cars (Diablo-like) go on the Raton
- [feedback-gtr-awd](feedback-gtr-awd.md): Every GT-R and 997 Turbo port must be AWD (spec drivetrain "awd"); check every port's real drivetrain
- [feedback-ride-height](feedback-ride-height.md): Every Motor Town car port gets a ride-height check against the real car's ground clearance (web lookup); build auto-compensates spring sag
- [feedback-original-sounds](feedback-original-sounds.md): Car ports use the source game's original engine sound files (MW confirmed; try for other NFS games too)
- [mw-source-remaster](mw-source-remaster.md): ALL Most Wanted assets (geometry, textures, interiors, sounds, kits) come from the MW Remaster Edition install, never Rework IV unless the user says so
- [feedback-tyre-width](feedback-tyre-width.md): every port: check tyre WIDTH front and rear in game, not just the outer edge position; rear-only wheel meshes are ignored by the game
- [feedback-keep-source-parts](feedback-keep-source-parts.md): keep every extra part a source car has (parachute, side-exit pipes, wheelie bar...) even if it does nothing in game
- [feedback-delete-stray-parts](feedback-delete-stray-parts.md): on every port, check for source parts that must be deleted (underside/backfacing geometry, duplicate layers poking through)
- [feedback-strip-base-parts](feedback-strip-base-parts.md): every Motor Town port must lose ALL of the base car's own body parts (hood, bumpers, wing, skirts, fenders, lamps, roof, trunk, bullbar)
- [feedback-gauges-mirrors-gate](feedback-gauges-mirrors-gate.md): never hand over a car port without verified gauges and mirrors; run check_gauges.py + check_mirrors.py before every build
- [feedback-port-drivetrain](feedback-port-drivetrain.md): Every new car port uses the source car's/mod's own drivetrain data (engine curve, boost, gear ratios, final drive)
- [feedback-match-power](feedback-match-power.md): Car ports must MATCH the source car's hp and torque, never scale them; verify boosted cars actually reach the rated hp
- [feedback-whole-interior](feedback-whole-interior.md): Check the interior" means the WHOLE cabin (wheel size/position, seats, dash, cluster, console, door cards, trim colours, eye position), not just one part
- [feedback-interior-quality](feedback-interior-quality.md): Converted car interiors must be high detail; never ship a rough low-poly game cabin (e.g. MW 2005 cabins) - source a detailed cabin of the same real car
- [feedback-interior-fitment-check](feedback-interior-fitment-check.md): Every interior/cabin change must be followed by a full clipping + fitment check (cabin poking out, shards, offsets visible from outside)
- [feedback-no-blanket-passes](feedback-no-blanket-passes.md): Never run automatic whole-car fix passes (fix_exterior, lining) across cars; targeted per-car fixes shown before building
- [feedback-one-car-at-a-time](feedback-one-car-at-a-time.md): Work strictly one car at a time - finish, verify, build+install that car alone, user checks, then next
- [feedback-lamp-texture-colours](feedback-lamp-texture-colours.md): How to pick blinker/reverse sections on a ported car's tail lamp (user rule 2026-11-28) + Viper/997 specifics
- [feedback-reproduce-user-view](feedback-reproduce-user-view.md): car-port screenshot fixes: recreate the user's exact view, pick the faces there, verify from that view
- [feedback-driver-eye](feedback-driver-eye.md): Motor Town ports - camera from the source car's DRIVEREYES, seat so the player head is at the camera; never hand-tune eye height
- [feedback-fix-every-video-issue](feedback-fix-every-video-issue.md): When the user sends a video/screenshots to fix, go frame by frame and fix EVERY visible issue on every car shown, not a chosen subset
- [feedback-delete-ref-check](feedback-delete-ref-check.md): Before deleting working data, search references with slashes normalised (specs mix C:\\\\Users\\\\... and / paths)
- [reference-doug-demuro](reference-doug-demuro.md): Doug DeMuro's YouTube reviews are the user's preferred reference for real-car details (lamps, interior, variants) of cars we port
