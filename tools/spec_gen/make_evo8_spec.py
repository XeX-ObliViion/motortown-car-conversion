"""spec for Highway Outlaws' lowboost_mitsubishi_evo8_amsbuilt (AC, plain KN5) on the Neo (the game's AWD car-height base;
Mitage/Muhan are SUVs). Frames: geo/*.dae = x fwd, y LEFT, z up (cm, ground = tyre bottoms, kn5 zmin 0.77 cm);
spec boxes/sockets are Motor Town (y right) unless noted |y|. RHD (JDM). Performance = the mod's ui_car.json (boost baked:
1971 Nm @5525, 1809 bhp @7556), drivetrain.ini gearing, limiter 8125, 1325 kg."""
import json, math, re, os
import numpy as np
from PIL import Image
ROOT = r"C:/Users/noust/OneDrive/Documents/claude/ps2motortown/"
SRC = r"C:/Users/noust/nfs-work/ac/evo8/"
MOD = r"C:/Users/noust/nfs-work/ac/highway_outlaws/Highway Outlaws Official/content/cars/lowboost_mitsubishi_evo8_amsbuilt/"
T = "Tex_AC_EVO8_"
inv = json.load(open(SRC + "inventory.json"))
special = {"body": "Paint", "window": "Glass", "glass": "Glass", "rubber_trim": "Bottom", "matte_colors": "Bottom",
           "black_glass": "Bottom", "black": "Bottom", "int_solid": "Bottom", "broadway_plastic": "Bottom", "frame": "Bottom",
           "EXT_Mechanics_Flat": "Bottom", "braket": "Bottom", "ac_Material #31": "Bottom", "gold_rim": T + "RIMGOLD",
           "exh1": "Trim", "kogtourer": "Trim", "wast": "Trim"}
# real Evo VIII cabin: black dash/door plastics, grey-blue Recaro cloth (the detail maps are tiled swatches)
REAL = {"int_bumpdashplastic": (34, 34, 35), "int_roof_bump": (70, 70, 72), "int_carpet_bump": (26, 26, 27),
        "int_floormat": (22, 22, 23), "supra_interior_steer_02": (30, 30, 31),
        "wing": (28, 28, 30)}   # deep-dish wheel: black leather; Evo VIII wing: carbon fibre
slots, src = {}, {}
def tex_stats(f):
    a = np.asarray(Image.open(SRC + "textures/" + f).convert("RGBA").resize((64, 64)), dtype=np.float32)
    return a[..., :3].mean((0, 1)), a[..., 3].mean() / 255.0
for m in inv["materials"]:
    n, tx = m["name"], m["tex"]
    dif, det = tx.get("txDiffuse", ""), tx.get("txDetail", "")
    if n in special:
        slots[n] = special[n]; continue
    tag = re.sub(r"[^A-Za-z0-9]", "", n).upper()[:22]
    if "MultiMap" in m["shader"] and det and det != "NULL.dds" and os.path.exists(SRC + "textures/" + det) \
            and os.path.exists(SRC + "textures/" + dif) and n != "body":
        # AC multimap: diffuse = grey AO, colour from the tiled detail map -> bake AO x colour (skill: cabin AO bake)
        col = np.array(REAL.get(n, tex_stats(det)[0]), np.float32)
        a = np.asarray(Image.open(SRC + "textures/" + dif).convert("L"), dtype=np.float32)
        if a.mean() > 6:
            a = a / max(1.0, a[a > 8].mean() if (a > 8).any() else a.mean())
            img = Image.fromarray(np.clip(a[..., None] * col, 0, 255).astype(np.uint8), "RGB")
        else:
            img = Image.new("RGB", (8, 8), tuple(int(c) for c in col))
        out = "EVO8BAKE_%s.png" % tag
        img.save(SRC + "textures/" + out)
        slots[n] = T + tag; src[T + tag] = out
        continue
    s = T + re.sub(r"[^A-Za-z0-9]", "", dif.rsplit(".", 1)[0]).upper()[:22]
    slots[n] = s; src[s] = dif
Image.new("RGB", (8, 8), (150, 120, 40)).save(SRC + "textures/EVO8_RIMGOLD.png")   # Volk CE28N bronze (the mod: black.jpg + reflection)
src[T + "RIMGOLD"] = "EVO8_RIMGOLD.png"
# the steering wheel gets its own slots so extract uv_slots takes only the wheel
slots["supra_interior_steer_02"] = T + "STEER"; slots["01_-_default"] = T + "STEERB"
src[T + "STEER"] = src.pop(T + "SUPRAINTERIORSTEER02", "int_drift_steer_diff.dds"); src[T + "STEERB"] = "int_drift_steer_diff.dds"
src.pop(T + "01DEFAULT", None)
GA = slots["int_gauge_emissive"]

# hubs (dae frame, y left) from the tyre bounds (ac_Material #31); offset = (-x, +y, -z) in the MT frame
hub = {"LF": (131.65, 77.0, 30.25), "RF": (131.35, -77.0, 30.2), "LR": (-130.85, 76.5, 30.25), "RR": (-131.15, -76.5, 30.2)}
off = lambda h: [round(-h[0], 2), round(h[1], 2), round(-h[2], 2)]
# real 245 F / 265 R (ui_car): the mod uses the 245 wheel at both ends -> rears 8% wider
wheel = lambda k, sc=None: {"parts": [dict({"part": "WHEEL_" + k, "offset": off(hub[k])}, **({"scale": sc} if sc else {}))], "reduce": 0.3}
HEAD, SIGF, TAIL, REV, SIGR = "HeadEvo", "SigEvoF", "TailEvo", "RevEvo", "SigEvoR"
g = lambda part, groups, **k: dict({"part": part, "groups": groups}, **k)
lights_plain = [0, 3, 4, 5, 10, 11, 12, 13, 16, 17]
# COCKPIT_HR: 2 gauge glass, 18/20/22/25 AC needles, 31-33 AC rear-view mirror (game RoomMirror goes there)
cockpit = [i for i in range(42) if i not in (2, 18, 20, 22, 31, 32, 33)]   # 25 = AMS boost gauge needle: stays (static)
body_parts = [g("BODY", [0, 1, 2, 3, 4, 5, 6, 8, 9, 10], note="7 = rear-window defroster lines out"), "BODY_SUB5",
              "F_BUMP", "HOOD", "HOOD_SUB0", "HOOD_SUB2", "R_BUMP", "LINE001", "MISC_A_L1_SUB001", "OBJECT001", "PLANE003",
              "EXH1_D_MAX_REVOLVER001_SUB0", "EXH1_D_MAX_REVOLVER001_SUB1",
              g("MIRROR", [0, 2]), g("WINDOW_STICKERS_INT", [2, 3, 4], note="0/1/6 = sticker + inner tint layers"),
              g("COCKPIT_HR", cockpit), "STEER_HR_SUB0", "STEER_HR_SUB1",
              g("LIGHTS", lights_plain), g("LIGHTS", [1, 2], slot=HEAD), g("LIGHTS", [6], slot=SIGF),
              g("LIGHTS", [8, 9, 14], slot=TAIL), g("LIGHTS", [15], slot=REV), g("LIGHTS", [7], slot=SIGR)]
# driver eye = car.ini DRIVEREYES (-0.367903, 1.09041, -0.195488) m through the exporter's axes (x fwd, y left) - zmin
eye = (-19.6, 36.8, 108.3)
mir = (29.0, 0.0, 123.0)       # where the AC rear-view mirror (broadway, COCKPIT_HR 31-33) was
d = [m - e for m, e in zip(mir, eye)]; dl = math.sqrt(sum(x * x for x in d)); d = [x / dl for x in d]
r = [-1.0, 0.0, 0.02]; rl = math.sqrt(sum(x * x for x in r)); r = [x / rl for x in r]
n = [a - b for a, b in zip(r, d)]; nl = math.sqrt(sum(x * x for x in n)); X = [-x / nl for x in n]
myaw = math.degrees(math.atan2(X[1], X[0])); mpitch = math.degrees(math.asin(X[2]))
PANEL_N = (-0.995, 0.0, 0.104)
sock = lambda p: [round(p[0] + 0.4 * PANEL_N[0], 2), round(p[1], 2), round(p[2] + 0.4 * PANEL_N[2], 2)]
ROT = [0, -90, round(-90 + math.degrees(math.asin(PANEL_N[2])), 1)]
spec = {
    "car": "AC_EVO8", "display_name": "Mitsubishi Lancer Evolution VIII (AMS Built)", "prefix": "AC_EVO8",
    "base_vehicle": "Neo", "base_wheel": "Vista", "base_wheel_mesh": "Micky", "default_slot": "Bottom", "source_scale": 100.0,
    "wheel_align": True,
    "geometry_dir": SRC + "geo", "texture_dir": SRC + "textures",
    "out_dir": "C:/Users/noust/mt-work/build/AC_EVO8/meshes", "cost": 120000, "wheel_part": True,
    "wheel_display_name": "Volk CE28N (Evo VIII)",
    "texture_slots": slots, "texture_sources": src,
    "meshes": {
        "Body": {"parts": body_parts, "drop_centroid_boxes": {"boxes": [[26, -12.8, 119, 35.5, 12.8, 127.2]]},
                 "drop_uv_boxes": [{"slot": GA, "uv": [0.294, 1.084, 0.306, 1.112], "note": "static 3D temp needle (the game needle turns there)"},
                                   {"slot": slots["gauge_red"], "uv": [-0.05, 1.5, 1.05, 2.05],
                                    "note": "mod's red day-marking overlay over the speedo/tach (redrawn); fuel/temp keep theirs"}],
                 "drop_note": "AC rear-view mirror head (int_plastic): the game RoomMirror goes there"},
        "SideMirror_L": {"parts": [g("MIRROR", [1], slot="Mirror")], "drop_boxes": [[0, 0, 0, 150, 200, 200]], "planar_uv": {}},
        "SideMirror_R": {"parts": [g("MIRROR", [1], slot="Mirror")], "drop_boxes": [[0, -200, 0, 150, 0, 200]],
                         "planar_uv": {"flip_u": True}},
        "Wheel_L": wheel("LF"), "Wheel_R": wheel("RF"), "Wheel_RL": wheel("LR"), "Wheel_RR": wheel("RR")},
    "rear_wheel_meshes": True, "rear_wheel_part": True,
    "mesh_names": {"Wheel_L": "AC_EVO8_L", "Wheel_R": "AC_EVO8_R", "Wheel_RL": "AC_EVO8_REAR_L", "Wheel_RR": "AC_EVO8_REAR_R",
                   "SteeringWheel": "AC_EVO8"},
    "final_slot_names": {"Paint": "Body_01", "Glass": "Window", HEAD: "HeadLight", TAIL: "TailLight", REV: "ReverseLight",
                         "Signal_L_F": "LeftSignalLight", "Signal_R_F": "RightSignalLight",
                         "Signal_L_R": "LeftSignalLight", "Signal_R_R": "RightSignalLight"},
    "mirror_check": {"hidden_max": 25, "note": "RHD: the passenger-side mirror's inner edge sits behind the door sail/A-pillar from the real DRIVEREYES (80% visible), as on the real car"},
    "mirror_sockets": {"SideMirror_L": "SideMirror_L", "SideMirror_R": "SideMirror_R"},
    "wheels": {"front_x": 131.5, "rear_x": -131.0, "half_track": 73.5, "rear_half_track": 73.0, "z": 30.5, "rear_z": 30.5,
               "radius": 30.2, "auto_arches": False, "note": "AC hubs (wheelbase 262.5 = real 2625 mm)"},
    "collision_boxes": [{"center": [0, 0, 40], "size": [440, 172, 50]}, {"center": [-25, 0, 105], "size": [250, 145, 60]}],
    "strip_part_slots": ["FrontBumper", "RearBumper", "Bonnet", "Fender", "Headlight", "SideSkirt", "Trunk", "RearWing"],
    "sockets": {"Body": [{"name": "Exhaust_Left", "loc": [-222, 54, 25], "rot": [0, 180, 0], "note": "single right-side tip"},
                         {"name": "Exhaust_Right", "loc": [-222, 54, 25], "rot": [0, 180, 0]},
                         {"name": "RearWing", "loc": [-200, 0, 100], "rot": [0, 0, 0], "note": "trunk-lid top under the stock wing"},
                         {"name": "TaxiRoofSign", "loc": [-30, 0, 139], "rot": [0, 0, 0]},
                         {"name": "TrailerHitch", "loc": [-224, 0, 22], "rot": [0, 0, 0]}]},
    "blueprint": {
        "seats": {"DriverSeat_GEN_VARIABLE": [eye[0], eye[1], round(eye[2] - 64, 1)],
                  "PassengerSeat1_GEN_VARIABLE": [eye[0], -eye[1], round(eye[2] - 64, 1)],
                  "PassengerSeat2_GEN_VARIABLE": [-85, -36.8, 42], "PassengerSeat3_GEN_VARIABLE": [-85, 36.8, 42]},
        "cockpit_camera": list(eye),
        "components": {"RoomMirror_GEN_VARIABLE": list(mir), "CabinDomeLightSlot_GEN_VARIABLE": [-50, 0, 130],
                       "FrontDomeLightSlot_GEN_VARIABLE": [15, 0, 130],
                       "HeadLight_Left_GEN_VARIABLE": [205, -60, 57], "HeadLight_Right_GEN_VARIABLE": [205, 60, 57],
                       "BlinkerLight_01_GEN_VARIABLE": [208, 78, 54], "BlinkerLight_02_GEN_VARIABLE": [208, -78, 54],
                       "TaliLight_01_GEN_VARIABLE": [-216, -70, 72], "TaliLight_02_GEN_VARIABLE": [-216, 70, 72],
                       "ReverseLight_01_GEN_VARIABLE": [-217, -50, 71], "ReverseLight_02_GEN_VARIABLE": [-217, 50, 71]},
        "component_rotations": {"RoomMirror_GEN_VARIABLE": [round(mpitch, 1), round(myaw, 1), 0]},
        "hide_meshes": [], "keep_body_materials": 1, "body_mass": 905},
    "extract": {"SteeringWheel": {"from": "Body", "center": [36.0, 37.4, 82.8], "radius": 21.0, "x_range": [20, 52],
                                  "uv_box": [-1e6, -1e6, 1e6, 1e6], "uv_slots": [T + "STEER", T + "STEERB"],
                                  "socket": "SteeringWheel", "align_x": True, "static_behind": 7, "reduce": 0.5}},
    "signal_lamps": [{"tag": "_F", "from": SIGF, "box": [150, -110, 30, 230, 110, 80]},
                     {"tag": "_R", "from": SIGR, "box": [-230, -110, 40, -180, 110, 100]}],
    "lamp_slots": {HEAD: {"kind": "head", "texture_slot": slots["head_light"]},
                   TAIL: {"kind": "tail", "texture_slot": slots["light_brake"]},
                   REV: {"kind": "reverse", "texture_slot": slots["reverse_light_lod0"]},
                   "Signal_L_F": {"kind": "signal", "texture_slot": slots["hazard_front"]},
                   "Signal_R_F": {"kind": "signal", "texture_slot": slots["hazard_front"]},
                   "Signal_L_R": {"kind": "signal", "texture_slot": slots["hazard_rear"]},
                   "Signal_R_R": {"kind": "signal", "texture_slot": slots["hazard_rear"]}},
    "dashboard": {"sockets": [
        {"name": "Niddle_RPM", "loc": sock((64.25, 37.45, 83.6)), "rot": ROT},
        {"name": "Niddle_Speed", "loc": sock((64.1, 28.55, 83.1)), "rot": ROT},
        {"name": "Niddle_Fuel", "loc": sock((64.1, 45.2, 81.2)), "rot": ROT},
        {"name": "Niddle_Temp", "loc": sock((64.45, 45.95, 85.9)), "rot": ROT}],
        "note": "AC needle-cap hubs (speedo/tach/fuel); temp hub = centre of the mod's static temp-needle knob; panel n (-0.995,0,0.104)"},
    "gauge_style": {"face_color": [236, 236, 234], "ink": [214, 38, 28], "minor_ink": [214, 38, 28], "red_color": [214, 38, 28],
                    "caption_color": [214, 38, 28], "font_file": "arialbi.ttf", "glow_face": True,
                    "tick_major": 0.82, "tick_minor": 0.89, "tick_w_major": 0.03, "tick_w_minor": 0.016, "number_radius": 0.64},
    "gauge_faces": {GA: [
        {"center": [0.2075, 0.2003], "face": [0.2075, 0.2003, 0.2], "radius": 0.175, "rotate": 0, "min": 0, "max": 200,
         "text_step": 20, "line_step": 10, "start": 140, "end": 400, "font": 0.1, "captions": [["MPH", 0.3, 90]],
         "caption_font": 0.08, "note": "mod art 0-340 km/h redrawn in mph (its inner mph ring ends at 200)"},
        {"center": [0.6154, 0.1991], "face": [0.6154, 0.1991, 0.205], "radius": 0.18, "rotate": 0, "min": 0, "max": 10,
         "text_step": 1, "line_step": 0.5, "start": 140, "end": 400, "red_from": 8, "font": 0.13,
         "captions": [["x1000r/min", 0.32, 90]], "caption_font": 0.07, "note": "Evo VIII art (red from 8k) on the game sweep"}]},
    "gauge_ranges": {"RPM": {"max": 10}, "Speed": {"max": 200, "value_scale": 1.609344},
                     "Temp": {"min": 50, "max": 125, "start": 135, "end": 227}, "Fuel": {"start": 147, "end": 230},
                     "note": "fuel/temp keep the mod's dial art: hub on the right, sweep up the left side (angles from the cluster render)"},
    "needle_color": [225, 35, 25], "needle_width": 0.45,
    "needle_scales": {"RPM": 0.82, "Speed": 0.82, "Fuel": 0.69, "Temp": 0.69},
    "emissive_slots": {GA: {"texture_slot": GA, "glow": 1.5}},
    "masked_texture_slots": [slots[k] for k in ("grille1_alpha", "car_chr", "emblem", "GENERIC_LICPLATE_EURO")],
    "performance_source": "ui_car.json: 1971 Nm @5525, 1809 bhp @7556 (Highway Outlaws 'lowboost' tune, boost 3.9 baked); "
                          "drivetrain.ini AWD 30/70, R -3.455, 3.5/1.889/1.42/1.134/0.957/0.711, final 3.5; limiter 8125; 1325 kg",
    "custom_parts": {
        "transmissions": [{"row": "AC_EVO8_6MT", "base_row": "6SpeedSportsLP670", "asset": "AC_EVO8_6MT",
                           "base_asset": "Cars/Parts/Transmission/Manual6SpeedSports_LP670", "display_name": "6-Speed Manual (Evo VIII)",
                           "cost": 9000, "mass": 90,
                           "ratios": {"R": -3.455, "1": 3.5, "2": 1.889, "3": 1.42, "4": 1.134, "5": 0.957, "6": 0.711},
                           "note": "AC final 3.5 -> FinalDriveRatio row 103 (3.55)"}],
        "engines": []},
    "part_overrides": {"Engine": "AC_EVO8_4G63T", "Transmission": "AC_EVO8_6MT", "FinalDriveRatio": "103",
                       "CoolantRadiator": "SmallRadiator_110",
                       "Tire0": "PerformanceTire_46", "Tire1": "PerformanceTire_46", "Tire2": "PerformanceTire_46", "Tire3": "PerformanceTire_46",
                       "Wheel0": "AC_EVO8", "Wheel1": "AC_EVO8", "Wheel2": "AC_EVO8_REAR", "Wheel3": "AC_EVO8_REAR",
                       "BrakePad0": "BrakePad_Small_02", "BrakePad1": "BrakePad_Small_02", "BrakePad2": "BrakePad_Small_02",
                       "BrakePad3": "BrakePad_Small_02", "Turbocharger": "PS_Boost_580psi"},
    "drivetrain_note": "Neo is AWD from the factory (Evo VIII: AWD, ACD centre diff)",
}
# NA curve (data/power.lut); the boost comes from the PS turbo part like the AC RX-7 (user 2026-12-13: small engine, big boost)
tc = [tuple(map(float, l.split(";")[0].split("|"))) for l in open(MOD + "data/power.lut") if "|" in l]
tc = [(r, t) for r, t in tc if r >= 500]
mx, lim = max(t for _, t in tc), 8125
BOOST_PSI = 58.0   # 1 + 0.08 x 58 = x5.64 -> 321 hp NA peak x5.64 = 1810 hp (mod rating 1809 hp)
curve = [[round(rr / lim, 4), round(t / mx, 4)] for rr, t in tc] + [[5.0, 0.15]]
spec["custom_parts"]["engines"].append({
    "row": "AC_EVO8_4G63T", "base_row": "I4_150HP", "asset": "AC_EVO8_4G63T", "base_asset": "Cars/Parts/Engine/S58",
    "display_name": "4G63 Turbo (Evo VIII AMS Built)", "mass": 170, "cost": 60000, "max_torque_nm": round(mx), "max_rpm": lim,
    "curve": curve, "curve_note": "data/power.lut (NA 385 Nm @4250, 321 hp @7500); boost from PS_Boost_580psi",
    "physics_from": "Cars/Parts/Engine/I4Sport_150HP",
    "sound_cue": {"cue_base": "Cars/Parts/Engine/Sound/s58/SC_V8Engine", "dir": "AC_EVO8",
                  "loops": [["l1", 1470], ["l2", 1857], ["l3", 2410], ["l4", 2913], ["l5", 3433], ["l6", 3894], ["l7", 4337],
                            ["l8", 4933], ["l9", 5546], ["l10", 5868], ["l11", 6504]],
                  "note": "the mod's own bank (lowboost_mitsubishi_evo8_amsbuilt.bank): rpm-labelled steady loops EngA_01470 + ExhL_01857..06504, mono"}})
peak = max(t * rr for rr, t in tc) / 7121.0
json.dump(spec, open(ROOT + "cars/ac_evo8.json", "w"), indent=1)
print("room mirror rot", round(mpitch, 1), round(myaw, 1), "| NA peak", round(mx), "Nm,", round(peak), "hp; at", BOOST_PSI, "psi", round(peak * (1 + 0.08 * BOOST_PSI)), "hp (target 1809)")
print("baked", sorted(k for k in src if "EVO8BAKE" in str(src[k])))
