# Motor Town car porting kit

Tools and Claude Code skill used to port Need for Speed ProStreet / Most Wanted cars into
**Motor Town: Behind The Wheel** (UE 5.5.4) as pak mods, plus the in-game F8 menu (spawner, tuning, admin tools)
and the NFS dealership map patch.

This repository holds **code only**: no game files, no converted cars, no textures, no encryption keys.
Cars converted from EA games are for personal use; don't publish them.

## Layout

| Folder | What |
|---|---|
| `skill/motortown-custom-cars/` | The Claude Code skill (copy to `%USERPROFILE%\.claude\skills\`). It is the full how-to and the list of every fix found so far. |
| `skill/dotty-queue/` | Skill for handing side jobs (audits, checks) to a second AI assistant through a local file queue. |
| `memories/` | The working rules and lessons learned per car, as Claude Code memory files. Start with `memories/README.md`. |
| `DOTTY.md` | Start page for the second AI assistant: where to look and the facts every job needs. |
| `docs/game_update/` | The steps and scripts used when the game gets a new build. |
| `tools/` | Python/shell pipeline: `ps_to_mt.py` (mesh conversion), `make_mt_assets.py` (blueprints, vehicle and part tables), `add_mw_parts.py`, `pack_car.py` / `pack_common.py`, renderers, rims, wings, liveries, `ue_build.sh`. |
| `ue_scripts/` | Unreal Editor Python scripts run by `ue_build.sh` (`build_car.py`, `fix_rim_parents.py`, `import_sounds.py`). |
| `cars/` | One spec per car (`350z.json` is the template) and per-car helper scripts. |
| `mappatch/` | C# tool (UAssetAPI) that patches the world map: dealer spots, copying a dealership showroom, map icon labels. |
| `dealers/` | Dealer spot list and `rebuild_dealers.sh` (client / `PLATFORM=server`), NFS dealership spec + generator. |
| `modpack/` | Builds the friends' modpack zip and its README. |
| `mt-spawner/` | F8 menu: DX12 ImGui overlay (`src/`, proxy `version.dll`), UE4SS Lua mod (`lua/MTSpawner`), server mod (`server/MTAdminServer`). |

## What you need to set up yourself

- Motor Town (the scripts assume the same game version the paks are built for; servers often run the beta branch).
- The game's AES key in `~/mt-work/aes.key` (not included; find it yourself).
- Unreal Engine 5.5 with a project at `C:/UE/Projects/MotorTown` (cooking, `ue_scripts/` are run in it).
- [repak](https://github.com/trumank/repak), [UAssetGUI](https://github.com/atenfyr/UAssetGUI),
  [UAssetAPI](https://github.com/atenfyr/UAssetAPI) (built by `mappatch.csproj`), .NET 8 SDK.
- For the source cars: NFS ProStreet / Most Wanted and the NFS model tools (e.g. NFS-ModTools) to export them.
- [UE4SS](https://github.com/UE4SS-RE/RE-UE4SS) for the F8 menu's Lua side and in-game probes; the menu's `build.sh`
  expects ImGui + MinHook and the llvm-mingw toolchain next to it (see `mt-spawner/README.md`).
- Python 3.13 with numpy / Pillow (see the imports at the top of each script).

Paths in the scripts and the skill are the original author's (`C:\Users\noust\...`, `D:\SteamLibrary\...`);
change them to yours, or let Claude Code adapt them while it follows the skill.

## What's new (2026-12-31)
- **R34 kit and body fixes** (`tools/mw_kits/skyline/`): kit side panels made from the stock faces, clean door gaps, one rim barrel instead of overlapping ones, lamps on the right signals, brake discs on the wheel meshes.
- **Viper kits** (`tools/mw_kits/viper/`): the whole outer shell lives in the bumper parts, so no stock paint pokes through; `idle/` holds the engine idle tools.
- **Game updates:** `docs/game_update/` has the full procedure with the lab-copy and local server tests.
- **`DOTTY.md`:** start page for handing jobs to a second assistant.

## What's new (2026-12-30)
- **Seamless body kits** (`tools/mw_kits/`, see its README): lay a Most Wanted kit over Motor Town's always-visible stock body without torn edges, z-fighting or stock paint poking through. Used for the Diablo SV and Clio V6 kits. Includes slice, ray-pick and stock-in-front checkers.
- **Detailed cabins** (`tools/spec_gen/*_accabin.py`): swap the rough 2005 cabins for a detailed cabin of the same real car.
- **More gates:** `check_exterior.py`, `check_seethru.py`, `check_pokethru.py`, `check_seating.py`, `check_dial_centres.py`.
- **Game updates:** `tools/game_update/` compares a new game build with your patched files; notes for 0.7.21 are in the skill.
- **New spec:** Evo VIII (`cars/ac_evo8.json`); refreshed specs for most other cars. Large glass/fill mesh patches the specs may name (`cars/fill/`) are not included.
- **Skill and memories:** the skill has all lessons up to today, and `memories/` holds the working rules.

## What's new (2026-11-20)
- **Game 0.7.20:** turbo parts write both the Gasoline and Diesel fuel sub-structs (`make_mt_assets.py`); new paks start disabled in the game's mod review list.
- **Assetto Corsa cars** (`tools/kn5_to_obj.py`, `ac_cut_loops.py`, `ac_rims.py`): 8 Second Shootout Supra / Gallardo / Civic EG / RX-7 FD / Unicorn C5, Silverado, F40 (`cars/ac_*.json`). Dense meshes use per-mesh `reduce`.
- **NFS Heat and BeamNG cars** (`tools/heat/`, `cars/heat_*.json`, `cars/bng_*.json`).
- **Pop-up headlights** (`tools/make_popup.py`, `ue_scripts/import_popup.py`): a Headlight part with a skeletal pod mesh + open animation; pods painted natively via blueprint `cdo_names {BodyMaterialName}`. RX-7 FC builds its pods from MW's raised-pod hood (`tools/spec_gen/make_rx7fc_spec.py`).
- **Spec generators** (`tools/spec_gen/`): one script per car writes `cars/<car>.json`; kit fixups (x_clip seams, lifted skirts, widebody keep boxes, double-sided vent shells) run after `add_body_kits_mw.py`.
- **Gates:** `check_gauges.py` and `check_mirrors.py` must pass before a build; `aim_mirrors.py` aims every mirror from this car's eye; `render_cockpit.py` / `render_body.py` for quick checks.
- **Cabin swaps:** parts can come from another game's geometry (`geo`, `prefix`, `xform`), e.g. the AC Supra cabin in the MW Supra (`tools/spec_gen/mw_supra_accabin.py`).
- **Gauges:** `drop_uv_boxes` removes a source model's static 3D needles; `emissive_slots.glow_circles` backlights dials kept as source art; `masked_texture_slots` for badge atlases with alpha.
- **F8 menu:** works under qxZap's Plugin Loader (`mt_plugin_MTSpawner.dll`), 0.7.20 flip fix, server-side spawn via MTAdminServer.

## What's new (2026-10-31)
- **Most Wanted twins** (`tools/mw_twin.py`, `tools/mw_materials.py`): build a car on its own MW body (so MW body kits fit natively), copying drivetrain, stance, blueprint and gauges from an existing ProStreet port, and mapping MW materials to Motor Town slots by texture. Examples: `cars/mw_supra.json`, `mw_viper.json`, `mw_elise.json`, `mw_350z.json`.
- **One-piece bodies on door bases:** `drop_coincident_with` takes `keep_only` (cut doors out of a one-piece body along a reference car's door panels).
- **Add-on / modder cars:** generic material names are keyed by texture hash automatically; driver figures are dropped via a texture slot (`cars/mw_diablosv.json`).
- **Police vehicles** (`cars/mw_copsuv.json`): `base_vehicle` can be a variant blueprint (`base_dir`, `base_parts`), e.g. the game's Muhan_Police, which brings the police tags, licence, siren, light bar and NPC police AI. Light-bar lenses go to slots `EmergencyRed` / `EmergencyBlue`.
- **Lamps:** reverse lamps (signal rule tag `_V`), masked overlay kinds `reverse_overlay` / `signal_overlay` for lenses that mix red with white/amber; keep red brake sections in `TailLight` (signal-named slots don't get the brake glow).
- **Gauges:** `gauge_faces` entries take `flip_x` for dash art that is UV-mirrored on the car.
- **Wheels / meshes:** `smooth_normals` (per-mesh), `radius_slot` to give a rim lip its own material; `slot_boxes` take `drop: true`.
- **Dealerships:** second copied showroom (`dealers/nfs_dealership/showroom_mw.txt`); `skip <class regex>` removes source actors (e.g. the turntable); `bay <CAR> x y z yaw` adds a fixed world-space bay; mappatch now remaps (multicast) delegates when transplanting/cloning actors (copied lights work).
- **Base car defaults:** strip every default part the base row fits that would sit on your body (`strip_part_slots`, e.g. SideSkirt/Fender/Bonnet); see the skill for the full checklist.
