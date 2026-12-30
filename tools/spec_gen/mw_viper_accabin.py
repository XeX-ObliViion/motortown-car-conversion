"""MW Viper SRT-10 with an Assetto Corsa Viper SRT-10 cabin (Legend ECF mod, unencrypted kn5 -> ~/nfs-work/ac/viper/geo;
data.acd left packed). User 2026-11-24: MW cabins far too rough -> detailed cabin of the real car. LHD (US car).
Frame: windscreen top x 5 / z 110.9, base x 61.6 / z 81.6 (AC) vs about -3 / 103 and 50 / 72 (MW); roof 122.6 vs
110.6 => OFF (-9, 0, -11).
Real SRT-10 layout: tach + speedo + fuel in the binnacle, oil temp / water temp / oil pressure / volts in the centre
stack. All art is already US (mph, degF) on white faces and kept; the game needles get the art's own sweeps
(gauge_ranges start/end): tach 70.4..345.4 (the art's 0-1 step is compressed: fitted on 1..7), speedo 145..397,
fuel 230..309, water temp 228.7..315.3 for degF 140..260 (= degC 60..126.7).
usage: mw_viper_accabin.py cars/mw_viper.json   (run on the cars/mw_viper.before_accabin.json copy)"""
import json, math, os, sys
import numpy as np
from PIL import Image

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_viper.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/viper")
GEO, TEX = AC + "/geo", AC + "/textures"
OFF = [-9.0, 0.0, -11.0]
sh = lambda v: [round(float(v[k]) + OFF[k], 2) for k in range(3)]
T = "Tex_ACVIP_"
src = {"geo": GEO, "prefix": "AC_VIPER", "xform": {"t": OFF}, "src_scale": 100.0}
os.makedirs(TEX + "/baked", exist_ok=True)

ao = np.array(Image.open(TEX + "/int_ao.dds").convert("L")).astype(float); ao = ao / max(1.0, ao[ao > 8].mean())
BAKE = {"LEATHER": (28, 28, 29), "PLAST": (32, 32, 33), "PDARK": (24, 24, 25), "METAL": (140, 140, 144), "SMOOTH": (30, 30, 31),
        "SPEAK": (30, 30, 31), "RED": (200, 12, 10), "SEAT": (36, 36, 37), "CARPET": (40, 40, 41), "CARBON": (40, 40, 42)}
for tag, col in BAKE.items():
    Image.fromarray(np.clip(ao[..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(TEX + "/baked/VIP_%s.png" % tag)
for tag, col in {"BLACK": (20, 20, 21), "SILVER": (175, 175, 178), "ALU": (160, 160, 163)}.items():
    Image.new("RGB", (8, 8), col).save(TEX + "/baked/VIP_%s.png" % tag)
MAT = {"int_leather": "LEATHER", "int_plastic": "PLAST", "int_plastic_dark": "PDARK", "int_metal": "METAL",
       "int_leather_smooth": "SMOOTH", "int_speaker_2": "SPEAK", "int_plastic_red": "RED", "int_seat_fabric": "SEAT",
       "int_carpet": "CARPET", "int_carbon": "CARBON", "int_stich": "BLACK", "grid": "BLACK", "int_stripes": "SILVER",
       "int_pedals": "ALU", "int_gears": "SILVER"}
for m, tag in MAT.items():
    s["texture_slots"][m] = T + tag; s.setdefault("texture_sources", {})[T + tag] = "baked/VIP_%s.png" % tag
DIRECT = {"int_decals": ("DECALS", "int_decals.dds"), "int_speaker": ("GRILLE", "grille_circle.dds"),
          "int_gauges": ("DIALS", "int_gauges.dds"), "int_misc": ("DIALS", "int_gauges.dds"), "steer_logo": ("LOGO", "dodge_diffuse.dds")}
for m, (tag, f) in DIRECT.items():
    s["texture_slots"][m] = T + tag; s["texture_sources"][T + tag] = f
for t in set(T + v for v in MAT.values()) | set(T + v[0] for v in DIRECT.values()):
    s.setdefault("texture_dirs", {})[t] = TEX
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "DECALS"})
s.setdefault("texture_upscale", {})[T + "DIALS"] = 2

body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if (q if isinstance(q, str) else q.get("part")) != "KIT00_INTERIOR"
                 and not (isinstance(q, dict) and q.get("geo") == GEO)]
body["drop_slots"] = sorted(set(body.get("drop_slots", [])) | {"Tex_VIPER_INTERIOR"})
NEEDLES, CAPS = [9, 12, 13, 16, 17, 19, 22], [10, 11, 14, 15, 18, 20, 21]
body["parts"].append(dict(src, part="COCKPIT_HR", skip_groups=NEEDLES + CAPS + [3, 4, 32, 40, 41, 42, 44],
                          note="out: AC needles + caps (game needles), wheel/seat decals, cabin window layer, room-mirror glass, dial glass"))
for part, slot in (("STEER_LEATHER", "SW_LEATHER"), ("STEER_CARBON", "SW_CARBON")):
    body["parts"].append(dict(src, part=part, slot=T + slot))
    s["texture_sources"][T + slot] = s["texture_sources"][T + slot[3:]]; s["texture_dirs"][T + slot] = TEX
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "headliner / pillar-top / stalk faces poking out of the MW roof (check_pokethru); lower = dash ends + vents at the doors get cut"}
body.pop("reduce", None)   # no UE LOD reduction: the quadric reduce tore thin cabin parts (see-through vents/pillars, black shards, blotchy shifter; user 2026-11-26)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ps_to_mt as P
P.PS_SCALE = 100.0
def mt_pts(part, groups=None):
    gg = P.load_src(GEO, "AC_VIPER", part, "A", {"src_scale": 100.0})
    q = np.array([c[0] for gi, (m, tl) in enumerate(gg) if groups is None or gi in groups for t in tl for c in t]) * 100
    q[:, 1] *= -1
    return q
w = mt_pts("STEER_LEATHER"); wc = sh((w.min(0) + w.max(0)) / 2)
rad = float(max(w.max(0)[1] - w.min(0)[1], w.max(0)[2] - w.min(0)[2]) / 2)
s["extract"] = {"SteeringWheel": {"from": "Body", "center": wc, "radius": round(rad + 1, 1), "x_range": [wc[0] - 12, wc[0] + 12],
                                  "socket": "SteeringWheel", "align_x": True, "static_behind": 7,   # column/stalks static; no LOD reduction (user: polygonal, black shards on turning)
                                 
                                  "uv_slots": [T + "SW_LEATHER", T + "SW_CARBON"]}}

N = np.array([-0.94, 0.0, 0.34]); N /= np.linalg.norm(N)
tilt = round(-90 + math.degrees(math.asin(N[2])), 1)
HUB = {"Niddle_RPM": ((28.36, -39.03, 80.2), 0.1), "Niddle_Speed": ((27.19, -28.62, 76.87), 0.1),
       "Niddle_Fuel": ((27.51, -47.94, 77.81), 0.1), "Niddle_Temp": ((18.62, -11.36, 69.96), 0.5)}   # temp: centre-stack face turned 15 deg
dash = dict(s.get("dashboard", {}))
dash["sockets"] = [{"name": k, "loc": [round(float(v), 2) for v in np.array(sh(c)) + o * N], "rot": [0, -90, tilt]} for k, (c, o) in HUB.items()]
s["dashboard"] = dash
s.pop("gauge_faces", None)
s["gauge_ranges"] = {"RPM": {"max": 7, "start": 70.4, "end": 345.4},
                     "Speed": {"max": 220, "value_scale": 1.609344, "start": 145, "end": 397},   # mph face: the game feeds km/h
                     "Fuel": {"start": 230, "end": 309}, "Temp": {"min": 60, "max": 126.7, "start": 228.7, "end": 315.3}}
s.pop("gauge_style", None)
bx = sh([10, -60, 55]) + sh([34, -4, 92])
body["uv_split"] = [{"from": T + "DIALS", "to": "Gauges", "box": [-2, -2, 3, 3], "box3d": bx}]
PX = [(261, 256, 0.25), (765, 767, 0.25), (131, 709, 0.11), (665, 389, 0.11), (350, 882, 0.11), (107, 986, 0.11), (859, 194, 0.11)]
s["emissive_slots"] = dict({k: v for k, v in s.get("emissive_slots", {}).items() if k != "Gauges"},
                           Gauges={"texture_slot": T + "DIALS", "glow": 0.8, "mask_from_gauges": True,
                                   "glow_circles": [[x / 1024, y / 1024, r] for x, y, r in PX]})

eye = [round(wc[0] - 50, 1), round(wc[1], 1), round(wc[2] + 25, 1)]
bp = s["blueprint"]
bp["cockpit_camera"] = eye
bp["seats"].update({"DriverSeat_GEN_VARIABLE": [eye[0] + 3, eye[1], round(eye[2] - 79, 1)],
                    "PassengerSeat1_GEN_VARIABLE": [eye[0] + 3, -eye[1], round(eye[2] - 79, 1)]})
# two-seater: the Tuscan's rear seats 2/3 onto the front seats (2026-11-26)
bp["seats"]["PassengerSeat2_GEN_VARIABLE"] = list(bp["seats"]["PassengerSeat1_GEN_VARIABLE"])
bp["seats"]["PassengerSeat3_GEN_VARIABLE"] = list(bp["seats"]["PassengerSeat1_GEN_VARIABLE"])
mq = mt_pts("COCKPIT_HR", [42]); mir = sh((mq.min(0) + mq.max(0)) / 2)
body["drop_boxes"] = [[mir[0] - 6, -12, mir[2] - 7, mir[0] + 22, 12, mir[2] + 9]]   # housing + stalk (it reaches through the lower MW glass)
body["boxes_union"] = True
dv = np.array(mir) - np.array(eye); dv /= np.linalg.norm(dv)
r = np.array([-1.0, 0.0, 0.02]); r /= np.linalg.norm(r)
n = r - dv; X = -n / np.linalg.norm(n)
bp["components"]["RoomMirror_GEN_VARIABLE"] = mir
bp["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1),
                                                         round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
# dark reversed copy of the MW roof/pillar skin (single-sided, culled from inside): any gap between the AC trim and the
# MW shell shows dark headliner instead of sky (user 2026-11-26: C6 B/C-pillar slivers, Viper roof hole - the AC Viper
# is the roadster, it has no headliner)
body["inner_skin"] = {"boxes": [[-130, 0, 85, 20, 90, 125]], "slot": T + "BLACK", "uv": [0.5, 0.5], "only_slots": ["Paint", "Bottom", "Tex_VIPER_MISC"], "inset": 0.8}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
json.dump(s, open(p, "w"), indent=1)
print("AC Viper cabin in:", p, "eye", eye, "wheel", wc, "r", round(rad, 1), "mirror", mir)
