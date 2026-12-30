"""MW 350Z with an Assetto Corsa Fairlady Z (Z33) cabin (BangerJP mod, unencrypted kn5 -> ~/nfs-work/ac/z33/geo).
User 2026-11-24: MW cabins far too rough -> detailed cabin of the same real car. The mod is the JDM Fairlady Z: RHD
(kept RHD, like the MW Supra's AC cabin), Recaro buckets; its half cage is left out.
The whole AC car is one node (DUMMY001): the cabin is picked by material group. AC frame -> MT: y negated by load_src.
Frame: windscreen x 17.0..74.8 / z 87.1..117.0 (AC) vs 17.0..75.6 / 79.9..111.2 (MW), roof 123.6 vs 117.0
=> OFF (0.4, 0, -6.6). Eye = the mod's DRIVEREYES (-27.8, +37.0, 95.3) + OFF.
Cluster (real Z33): speedo outboard, tach centre, fuel + temp pod inboard (two pivots). Tach keeps the AC art (its
sweep matches the game's 140..400 deg); speedo redrawn 0-160 mph; fuel/temp pod redrawn on the game's top-arc sweep.
usage: mw_350z_accabin.py cars/mw_350z.json   (run on cars/mw_350z.before_accabin.json copy)"""
import json, math, os, sys
import numpy as np
from PIL import Image

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_350z.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/z33")
GEO, TEX = AC + "/geo", AC + "/textures"
OFF = [0.4, 0.0, -6.6]
sh = lambda v: [round(v[k] + OFF[k], 2) for k in range(3)]
T = "Tex_ACZ33_"
src = {"geo": GEO, "prefix": "AC_Z33", "xform": {"t": OFF}, "src_scale": 100.0}
os.makedirs(TEX + "/baked", exist_ok=True)

# ---- materials. Seats: bancos.dds is a grey AO (LA) -> baked x the real colour ----
a = np.array(Image.open(TEX + "/bancos.dds").convert("L")).astype(float); a = a / max(1.0, a[a > 8].mean())
SEAT = {"ALC": (36, 36, 37), "CARB": (44, 44, 46), "SMETAL": (120, 120, 122), "SPLAST": (30, 30, 31)}
for tag, col in SEAT.items():
    Image.fromarray(np.clip(a[..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(TEX + "/baked/Z33_%s.png" % tag)
MAT = {"banco_alcantara0": ("ALC", "baked/Z33_ALC.png"), "banco_alcantara1": ("ALC", "baked/Z33_ALC.png"),
       "banco_fitting": ("ALC", "baked/Z33_ALC.png"), "banco_carbono": ("CARB", "baked/Z33_CARB.png"),
       "banco_metal": ("SMETAL", "baked/Z33_SMETAL.png"), "banco_plastico": ("SPLAST", "baked/Z33_SPLAST.png"),
       "recaro_logo": ("RECARO", "3a6a3ef5-fe58-47a3-91bd-eaf5d8c00f44.png"),
       "intplastic": ("PLASTIC", "common_plastic01_black02_diffuse.dds"), "int1": ("LOD0", "interior_lod0.dds"),
       "intdecals": ("DECALS", "interior_lod0.dds"), "intchrome": ("CHROME", "gray.dds"), "intblack": ("BLACK", "BLACK.DDS"),
       "carpet": ("CARPET", "Carpet.dds"), "carbon_uv_int": ("CARBON", "carbon_fiber2.dds"),
       "ism_jzx100int_chrome": ("SHIFT", "Chrome_White.png"), "c35int_handle_glass": ("KNOB", "BLACK.DDS"),
       "ac_Material #1868": ("WHEEL1", "STEER_HR1.png"), "ac_Material #1870": ("WHEEL2", "STEER_HR2.png")}
for m, (tag, f) in MAT.items():
    s["texture_slots"][m] = T + tag
    s.setdefault("texture_sources", {})[T + tag] = f
    s.setdefault("texture_dirs", {})[T + tag] = TEX
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "DECALS", T + "RECARO"})
s.setdefault("texture_upscale", {})[T + "LOD0"] = 4          # 512 px atlas: crisp redrawn dials, legible switchgear

# ---- the MW cabin out (Body + door cards), AC cabin in ----
for mn in ("Body", "Door_L", "Door_R"):
    s["meshes"][mn].pop("inner_skin", None)    # black reversed copies (old see-through quarter fix): the AC trims close it now
    s["meshes"][mn]["drop_slots"] = sorted(set(s["meshes"][mn].get("drop_slots", [])) | {"Tex_350Z_INTERIOR"})
body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if not (isinstance(q, dict) and q.get("geo") == GEO)]   # re-runnable
CABIN = [50, 51, 52, 53, 54, 63, 64, 65, 66, 67, 69, 70, 71, 74, 75, 76, 77, 78]
body["parts"] += [dict(src, part="DUMMY001", groups=CABIN,
                       note="cabin groups only; out: 72 cluster glass, 73/81/82 static fuel/temp/pod needles, 68 room-mirror glass"),
                  dict(src, part="COCKPIT_HR", skip_groups=[0, 1, 2, 3], note="Recaros; AC tach/speedo needles out (game needles)"),
                  dict(src, part="ISM_JZX100INT_CHROME"), dict(src, part="ISM_JZX100INT_GLASS_STICK"), dict(src, part="OBJECT020")]
for part, tag in (("STEER_HR1", "WHEEL1"), ("STEER_HR2", "WHEEL2")):    # own slots: the extract takes only the wheel
    body["parts"].append(dict(src, part=part, slot=T + "SW_" + tag))
    s["texture_sources"][T + "SW_" + tag] = s["texture_sources"][T + tag]; s["texture_dirs"][T + "SW_" + tag] = TEX
# STEER_HR1 has bright coloured patches painted over the rim (rainbow blotches in game, user video 2026-11-26); the real
# Z33 wheel is plain black leather -> saturated texels (+9 px edge) become the rim's own dark leather
_w = np.array(Image.open(os.path.join(TEX, "STEER_HR1.png")).convert("RGBA"))
_m = (_w[..., :3].max(2).astype(int) - _w[..., :3].min(2)) > 25
_grow = lambda m, n: [m := m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1) for _ in range(n)][-1]
_m = _grow(_m, 9)
_w[_m, :3] = np.median(_w[_grow(_m, 10) & ~_m][:, :3], 0).astype(np.uint8)   # the leather right round the patches
os.makedirs(os.path.join(TEX, "baked"), exist_ok=True)
Image.fromarray(_w, "RGBA").save(os.path.join(TEX, "baked", "Z33_SW_WHEEL1.png"))
s["texture_sources"][T + "SW_WHEEL1"] = "Z33_SW_WHEEL1.png"; s["texture_dirs"][T + "SW_WHEEL1"] = os.path.join(TEX, "baked")
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "headliner / pillar-top / stalk faces poking out of the MW roof (check_pokethru); lower = dash ends + vents at the doors get cut"}
body["reduce"] = 0.5                     # ~250k-tri Recaros + cabin (0.3 tore thin parts, user 2026-11-26)

wc = sh([20.9, 38.4, 78.8])              # STEER_HR1 centre (y mirrored: RHD)
s["extract"] = {"SteeringWheel": {"from": "Body", "center": wc, "radius": 19.5, "x_range": [wc[0] - 12, wc[0] + 12],
                                  "socket": "SteeringWheel", "align_x": True, "reduce": 0.5, "static_behind": 7,
                                  "uv_slots": [T + "SW_WHEEL1", T + "SW_WHEEL2"]}}   # column/stalks stay static
s.pop("add_shapes", None)

# ---- gauges: game needles on the AC needle hubs; faces on the AC atlas (u, row = 2 - v) ----
N = np.array([-0.95, 0.0, 0.31]); N /= np.linalg.norm(N)
tilt = round(-90 + math.degrees(math.asin(N[2])), 1)
HUB = {"Niddle_RPM": (42.95, 37.4, 81.85), "Niddle_Speed": (42.2, 48.3, 79.6),
       "Niddle_Fuel": (43.05, 22.75, 79.45), "Niddle_Temp": (42.7, 29.6, 79.5)}
dash = dict(s.get("dashboard", {}))
dash["sockets"] = [{"name": k, "loc": [round(float(v), 2) for v in np.array(sh(c)) + 0.1 * N], "rot": [0, -90, tilt]}
                   for k, c in HUB.items()]
s["dashboard"] = dash
INK = [205, 75, 30]                      # Z33 orange-red markings on black
F = dict(face_color=[12, 12, 13], ink=INK, minor_ink=INK, red_color=[235, 40, 25], font_file="arialbd.ttf")
s["gauge_faces"] = {T + "LOD0": [
    dict(F, center=[0.218, 0.6162], face=[0.218, 0.6162, 0.215], radius=0.185, min=0, max=160, text_step=20, line_step=10,
         start=140, end=400, font=0.16, captions=[["MPH", 0.35, 90]], caption_font=0.1),
    ]}
# fuel/temp pod keeps the real Z33 art (user 2026-11-26: the redraw left E/H outside the lit face, unreadable at night):
# fuel pivots at the pod's left edge (E 35 deg -> F -40 deg, needle pointing inboard), temp at its right edge (C 148 -> H 217)
s["gauge_ranges"] = {"RPM": {"max": 8}, "Speed": {"max": 160, "value_scale": 1.609344},   # mph face: the game feeds km/h
                     "Fuel": {"start": 35, "end": -40}, "Temp": {"start": 148, "end": 217}}   # mph face: the game feeds km/h
s.pop("gauge_style", None)
bx = sh([36, 14, 70]) + sh([49, 57, 90])
body["uv_split"] = [u for u in body.get("uv_split", []) if u.get("to") != "Gauges"] + [
    {"from": T + "LOD0", "to": "Gauges", "box": [-2, -2, 3, 3], "box3d": bx, "note": "cluster faces only (box3d)"}]
es = {"texture_slot": T + "LOD0", "glow": 2.5, "mask_from_gauges": True, "glow_circles": [[0.639, 0.2003, 0.2], [0.212, 0.213, 0.17]],
      "glow_gain": 1.6}   # tach + fuel/temp pod art: brightened to match the redrawn speedo at night
s["emissive_slots"] = dict({k: v for k, v in s.get("emissive_slots", {}).items() if k != "Gauges"}, Gauges=es)

# ---- driving position (RHD) + room mirror ----
eye = sh([-27.8, 37.0, 98.3])          # DRIVEREYES z 95.3 + 3 (user 2026-11-26: original seat a few cm low)
bp = s["blueprint"]
bp["cockpit_camera"] = eye
# seats (F6 log 2026-11-26, seats at eye - 79): the driver VIEW is the CockpitCamera (seat-independent) but the body's
# head bone sat 15 cm under it (hips on the floor) -> driver seat +15. The passenger view is seat + 53.6 (measured) and
# was 25.4 under the driver eye -> passenger seats at eye - 53.6. Two-seater: spare seats 2/3 on the passenger side.
_p = [eye[0] + 3, -eye[1], round(eye[2] - 53.6, 1)]
bp["seats"].update({"DriverSeat_GEN_VARIABLE": [eye[0] + 3, eye[1], round(eye[2] - 64, 1)],
                    "PassengerSeat1_GEN_VARIABLE": _p, "PassengerSeat2_GEN_VARIABLE": list(_p),
                    "PassengerSeat3_GEN_VARIABLE": list(_p)})
bp["passenger_rule"] = False   # user: passenger = the driver's position mirrored
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ps_to_mt as P
P.PS_SCALE = 100.0
mg = P.load_src(GEO, "AC_Z33", "DUMMY001", "A", {"src_scale": 100.0})[68][1]
mp = np.array([c[0] for t in mg for c in t]) * 100
mir = sh([float(mp[:, 0].mean()), -float(mp[:, 1].mean()), float(mp[:, 2].mean())])
body["drop_boxes"] = [[mir[0] - 5, -12, mir[2] - 7, mir[0] + 9, 12, mir[2] + 9]]   # the AC mirror housing + stalk
body["boxes_union"] = True
body["drop_centroid_boxes"] = {"prefix": [T], "boxes": [[mir[0] - 8, -16, mir[2] - 9, mir[0] + 12, 16, mir[2] + 8]],
                               "note": "AC mirror housing/stalk faces straddling the vertex box clipped the game's mirror"}
d = np.array(mir) - np.array(eye); d /= np.linalg.norm(d)
r = np.array([-1.0, 0.0, 0.02]); r /= np.linalg.norm(r)
n = r - d; X = -n / np.linalg.norm(n)
bp["components"]["RoomMirror_GEN_VARIABLE"] = mir
bp["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1),
                                                         round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
json.dump(s, open(p, "w"), indent=1)
print("AC Z33 cabin in:", p, "eye", eye, "wheel", wc, "mirror", mir)
