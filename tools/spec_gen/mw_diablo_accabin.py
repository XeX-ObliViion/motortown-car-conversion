"""MW Diablo SV with the Assetto Corsa Diablo SV cabin (Opperslang mod, unencrypted kn5 -> ~/nfs-work/ac/diablo/geo;
data.acd left packed). User 2026-11-24: MW cabins far too rough -> detailed cabin of the same real car.
The MW Diablo body is ~12% smaller than the real car (windscreen 82 x 28.5 cm vs 94 x 32.7, roof 100 vs 114), so the
AC cabin is fitted per axis: MT = S * AC + T with S (0.88, 0.94, 0.88); the steering wheel keeps its real size.
Cluster (VDO, white faces): speedo 0-360 km/h redrawn 0-220 mph; tach (0-9k, sweep = game's 140..400), fuel and water
temp keep the AC art; oil pressure / oil temp stay as art (the game has no needles for them).
usage: mw_diablo_accabin.py cars/mw_diablosv.json   (run on the cars/mw_diablosv.before_accabin.json copy)"""
import json, math, os, sys
import numpy as np
from PIL import Image

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_diablosv.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/diablo")
GEO, TEX = AC + "/geo", AC + "/textures"
S, TR = [0.88, 0.94, 0.88], [12.7, 0.0, -2.75]
fit = lambda v: [round(S[k] * v[k] + TR[k], 2) for k in range(3)]
T = "Tex_ACDIA_"
src = {"geo": GEO, "prefix": "AC_DIABLO", "xform": {"s": S, "t": TR}, "src_scale": 100.0}
os.makedirs(TEX + "/baked", exist_ok=True)

# ---- AC multimap: diffuse = grey AO, colour from txDetail (all-black SV cabin) -> baked AO x colour ----
BAKE = {"LEATHER": ("int_leather.dds", (34, 34, 35)), "PLASTIC": ("int_rest.dds", (28, 28, 29)),
        "METAL": ("int_rest.dds", (140, 140, 142)), "CHROME": ("int_rest.dds", (200, 200, 205)),
        "CARPET": ("int_rest.dds", (38, 38, 39)), "RED": ("int_rest.dds", (198, 44, 23)),
        "GREEN": ("int_rest.dds", (18, 127, 43)), "GREEN2": ("int_rest.dds", (150, 196, 168)),
        "SOFT": ("int_rest.dds", (211, 211, 211)), "CARBON": ("int_carbon.dds", (45, 45, 47)),
        "STEER": ("steer.dds", (30, 30, 31))}
for tag, (base, col) in BAKE.items():
    a = np.array(Image.open(TEX + "/" + base).convert("L")).astype(float); a = a / max(1.0, a[a > 8].mean())
    Image.fromarray(np.clip(a[..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(TEX + "/baked/DIA_%s.png" % tag)
MAT = {"int_leather": "LEATHER", "int_leather_pf": "LEATHER", "int_leather_piping": "LEATHER", "int_leather_black": "LEATHER",
       "int_plastic": "PLASTIC", "int_rubber": "PLASTIC", "int_metal_black": "PLASTIC", "int_metal": "METAL",
       "int_metal_chrome": "CHROME", "int_carpet": "CARPET", "int_plastic_red": "RED", "int_metal_green": "GREEN",
       "int_plastic_green": "GREEN2", "int_plastic_soft": "SOFT", "int_carbon": "CARBON", "steer_leather": "STEER"}
for m, tag in MAT.items():
    s["texture_slots"][m] = T + tag; s.setdefault("texture_sources", {})[T + tag] = "baked/DIA_%s.png" % tag
DIRECT = {"int_stitch": ("STITCH", "cuciture.dds"), "icons": ("ICONS", "icons.dds"), "icons_b": ("ICONSB", "int_icons_b.dds"),
          "gauges": ("DIALS", "gauges.dds"), "int_seatbelt": ("BELT", "seatbelt.dds"), "int_speakers": ("GRILLE", "grille1.dds"),
          "screen": ("SCREEN", "screen.dds"), "bull_emb": ("BLACK", "blackmaterial.dds"), "steer_stitch": ("BLACK", "blackmaterial.dds"),
          "steer_shield": ("BADGE", "steer_badge.dds")}
for m, (tag, f) in DIRECT.items():
    s["texture_slots"][m] = T + tag; s["texture_sources"][T + tag] = f
s["texture_slots"]["body_int"] = "Paint"           # painted body metal inside the cabin (sills, tunnel sides)
for t in set(T + v for v in MAT.values()) | set(T + v[0] for v in DIRECT.values()):
    s.setdefault("texture_dirs", {})[t] = TEX
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "STITCH", T + "ICONS", T + "ICONSB"})
s.setdefault("texture_upscale", {})[T + "DIALS"] = 2

# ---- MW cabin out: its interior atlas (LOGO slot) + interior trim inside the cabin volume; old wheel/shifter shapes ----
body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if not (isinstance(q, dict) and q.get("geo") == GEO)]   # re-runnable
CAB = [-85, -86, -2, 122, 86, 99]
s["slot_boxes"] = [b for b in s.get("slot_boxes", []) if not b.get("old_cabin")] + [
    {"meshes": ["Body"], "from": f, "to": "OldCabin_" + f, "box": CAB, "drop": True, "centroid": True, "keep_up_above": 84, "old_cabin": True}
    for f in ("Tex_DIABLO_LOGO", "Trim")] + [
    {"meshes": ["Body"], "from": "Bottom", "to": "OldCabin_Bottom", "box": [-60, -70, 15, 110, 70, 100], "drop": True, "keep_up_above": 84,
     "centroid": True, "old_cabin": True, "note": "MW seats / console sides (the old cabin_remap box)"}]
for k in ("add_shapes", "cabin_remap", "tessellate"):     # old MW-cabin fixes (remap Bottom panels, round off the cabin)
    s.pop(k, None)
SKIP = [2, 4, 5, 27, 33, 45, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 64, 70]
body["parts"] += [dict(src, part="COCKPIT_HR", skip_groups=SKIP,
                       note="out: AC needles + caps (game needles), dial glass, room-mirror glass, cabin-side window layers, frit dots")]
# steering wheel at real size, centred where the fitted cabin puts it
ST = P = None
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ps_to_mt as P
P.PS_SCALE = 100.0
def mt_pts(part, groups=None):
    g = P.load_src(GEO, "AC_DIABLO", part, "A", {"src_scale": 100.0})
    q = np.array([c[0] for gi, (m, tl) in enumerate(g) if groups is None or gi in groups for t in tl for c in t]) * 100
    q[:, 1] *= -1
    return q
w = mt_pts("STEER_LEATHER"); wc_ac = (w.min(0) + w.max(0)) / 2
wc = fit(wc_ac); wt = [round(wc[k] - wc_ac[k], 2) for k in range(3)]
for part, slot in (("STEER_LEATHER", "SW_STEER"), ("STEER_STITCH", "SW_BLACK"), ("STEER_BADGEB", "SW_BADGE")):
    body["parts"].append({"geo": GEO, "prefix": "AC_DIABLO", "part": part, "src_scale": 100.0, "xform": {"t": wt}, "slot": T + slot})
    s["texture_sources"][T + slot] = s["texture_sources"][T + slot[3:]]; s["texture_dirs"][T + slot] = TEX
rad = float(max(w.max(0)[1] - w.min(0)[1], w.max(0)[2] - w.min(0)[2]) / 2)
s["extract"] = {"SteeringWheel": {"from": "Body", "center": wc, "radius": round(rad + 1, 1), "x_range": [wc[0] - 12, wc[0] + 12],
                                  "socket": "SteeringWheel", "align_x": True, "static_behind": 7,   # column/stalks static; no LOD reduction (user: polygonal, black shards on turning)
                                 
                                  "uv_slots": [T + "SW_STEER", T + "SW_BLACK", T + "SW_BADGE"]}}
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "headliner / pillar-top / stalk faces poking out of the MW roof (check_pokethru); lower = dash ends + vents at the doors get cut"}
body.pop("reduce", None)   # no UE LOD reduction: the quadric reduce tore thin cabin parts (see-through vents/pillars, black shards, blotchy shifter; user 2026-11-26)

# ---- gauges: game needles on the AC needle hubs (fitted); cluster faces vertical, facing the driver ----
HUB = {"Niddle_RPM": (89.05, -28.01, 71.21), "Niddle_Speed": (88.91, -37.06, 71.2),
       "Niddle_Fuel": (89.22, -18.97, 66.61), "Niddle_Temp": (89.16, -21.87, 70.02)}
dash = dict(s.get("dashboard", {}))
dash["sockets"] = [{"name": k, "loc": [round(v, 2) for v in np.array(fit(c)) + np.array([-0.3, 0, 0])], "rot": [0, -90, -90]}
                   for k, c in HUB.items()]
s["dashboard"] = dash
# needles sized to the small VDO dials (user 2026-11-26: needles overshoot): cluster ~18.2 cm per u (uvscale, 2:1 atlas);
# big dials 0.17 u = 3.1 cm -> game needle 4.39 cm x 0.62; small 0.085 u = 1.55 cm -> x 0.30 (85% of the radius)
s["needle_scales"] = {"RPM": 0.62, "Speed": 0.62, "Fuel": 0.3, "Temp": 0.3}
# all live dials redrawn with large print (user: the 3 cm VDO dials' text was unreadable); white VDO faces, maroon ink
INK = [62, 10, 12]
V = dict(face_color=[246, 246, 244], ink=INK, minor_ink=INK, red_color=[150, 20, 20], font_file="arialbd.ttf")
s["gauge_faces"] = {T + "DIALS": [
    dict(V, center=[0.5296, 0.6478], face=[0.5296, 0.6478, 0.178], radius=0.165, min=0, max=220, text_step=40, line_step=10,
         start=140, end=400, font=0.24, number_radius=0.58, captions=[["MPH", 0.42, 90]], caption_font=0.12),
    dict(V, center=[0.1791, 0.6463], face=[0.1791, 0.6463, 0.178], radius=0.165, min=0, max=9, text_step=1, line_step=0.5,
         start=140, end=400, font=0.26, number_radius=0.6, red_from=7.5, captions=[["x1000", 0.42, 90]], caption_font=0.12),
    dict(V, center=[0.8225, 0.5808], face=[0.8225, 0.5808, 0.088], radius=0.08, min=40, max=120, text_step=80, line_step=20,
         start=210, end=330, font=0.5, number_radius=0.5, labels={"40": "C", "120": "H"}, red_from=110),
    dict(V, center=[0.9101, 0.9009], face=[0.9101, 0.9009, 0.088], radius=0.08, min=0, max=1, text_step=1, line_step=0.5,
         start=210, end=330, font=0.5, number_radius=0.5, labels={"0": "E", "1": "F"})]}
s["gauge_ranges"] = {"RPM": {"max": 9}, "Speed": {"max": 220, "value_scale": 1.609344}}   # mph face: the game feeds km/h
s.pop("gauge_style", None)
bx = fit([86, -50, 60]) + fit([92, -14, 78])
body["uv_split"] = [{"from": T + "DIALS", "to": "Gauges", "box": [-2, -2, 3, 3], "box3d": bx}]
circ = [[0.7206, 0.2782, 0.085], [0.907, 0.2618, 0.085]]   # oil dials keep the art (no live needle)
s["emissive_slots"] = dict({k: v for k, v in s.get("emissive_slots", {}).items() if k != "Gauges"},
                           Gauges={"texture_slot": T + "DIALS", "glow": 0.8, "mask_from_gauges": True, "glow_circles": circ})

# ---- driving position + room mirror ----
eye = [round(wc[0] - 48, 1), round(wc[1], 1), round(wc[2] + 23, 1)]
bp = s["blueprint"]
bp["cockpit_camera"] = eye
bp["seats"].update({"DriverSeat_GEN_VARIABLE": [eye[0] + 3, eye[1], round(eye[2] - 79, 1)],
                    "PassengerSeat1_GEN_VARIABLE": [eye[0] + 3, -eye[1], round(eye[2] - 79, 1)]})
mq = mt_pts("COCKPIT_HR", [4]); mir = fit(((mq.min(0) + mq.max(0)) / 2).tolist())
body["drop_boxes"] = [[mir[0] - 10, -12, mir[2] - 8, mir[0] + 8, 12, mir[2] + 8],   # the AC mirror housing + stalk
                      [47, -11.5, 81, 58, 11, 92]]                                    # the old MW room mirror (LOGO atlas)
for b in s["slot_boxes"]:          # the MW stock side-mirror glass (MISC) reaches |y| 83.8: box widened from 93
    if b.get("to") == "MirrorGlassDup":
        b["box"] = [76, 82, 54, 94, 103, 72]
body["boxes_union"] = True
body["drop_centroid_boxes"] = {"prefix": [T], "boxes": [[mir[0] - 9, -17, mir[2] - 10, mir[0] + 12, 17, mir[2] + 8]],
                               "note": "AC mirror housing faces straddling the vertex box (C6 'C' frame in the windscreen)"}
d = np.array(mir) - np.array(eye); d /= np.linalg.norm(d)
r = np.array([-1.0, 0.0, 0.02]); r /= np.linalg.norm(r)
n = r - d; X = -n / np.linalg.norm(n)
bp["components"]["RoomMirror_GEN_VARIABLE"] = mir
bp["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1),
                                                         round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
s["mirror_outward"] = 0.3   # wide rear haunches filled the left mirror at 0.15 (user 2026-11-26)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
# quarter windows behind the doors looked straight through to the ground: dark backing (real car: engine-bay side)
s.setdefault("exterior_check", {})["back_side_glass"] = {"x_max": -20, "x_min": -100}
json.dump(s, open(p, "w"), indent=1)
print("AC Diablo cabin in:", p, "eye", eye, "wheel", wc, "r", round(rad, 1), "mirror", mir)
