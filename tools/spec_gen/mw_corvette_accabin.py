"""MW Corvette C6 with an Assetto Corsa C6 Z06 cabin (Maid Cafe mod, unencrypted kn5 -> ~/nfs-work/ac/c6/geo; data.acd
left packed). User 2026-11-24: MW cabins far too rough -> detailed cabin of the real car. LHD (US car).
Frame: windscreen x 10.9..85.9 / z 77.8..112 (AC) vs 5.6..75.7 / 65.3..99.4 (MW), roof 122.5 vs 110.3
=> OFF (-7.5, 0, -12.5). The AC cockpit includes the hatch cargo area (to x -200).
Cluster (real US C6 Z06, already mph): tach 0-7 keeps its art with its own needle sweep (136..312 deg: game
NiddleStart/EndDegree via gauge_ranges); the real speedo is non-linear (0-40 compressed) -> its ring is blanked and a
linear 0-220 mph scale drawn; fuel and water temp (degF 100-260 = degC 37.8-126.7) keep their art, sweep 180..360.
usage: mw_corvette_accabin.py cars/mw_corvette.json   (run on the cars/mw_corvette.before_accabin.json copy)"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_corvette.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/c6")
GEO, TEX = AC + "/geo", AC + "/textures"
OFF = [-7.5, 0.0, -12.5]
sh = lambda v: [round(float(v[k]) + OFF[k], 2) for k in range(3)]
T = "Tex_ACC6_"
src = {"geo": GEO, "prefix": "AC_C6", "xform": {"t": OFF}, "src_scale": 100.0}
os.makedirs(TEX + "/baked", exist_ok=True)

# ---- AC multimap: AO_Interior(_1) = grey AO, colour from txDetail (ebony C6 cabin) -> baked AO x colour ----
AO = {}
for f in ("AO_Interior.dds", "AO_Interior_1.dds", "AO_A_Pillar.dds"):
    a = np.array(Image.open(TEX + "/" + f).convert("L")).astype(float); AO[f] = a / max(1.0, a[a > 8].mean())
BAKE = {"LEATHER": ("AO_Interior.dds", (28, 28, 29)), "DASH": ("AO_Interior.dds", (36, 36, 37)), "PLAST": ("AO_Interior_1.dds", (34, 34, 35)),
        "PDARK": ("AO_Interior_1.dds", (24, 24, 25)), "TRIM": ("AO_Interior.dds", (118, 118, 122)), "SPEAK": ("AO_Interior.dds", (20, 20, 21)),
        "PEDAL": ("AO_Interior.dds", (150, 150, 152)), "PATTERN": ("AO_Interior.dds", (46, 46, 47)), "CEIL": ("AO_Interior.dds", (46, 46, 48)),
        "CARPET": ("AO_Interior.dds", (36, 36, 37)), "RED": ("AO_Interior_1.dds", (170, 25, 20)), "BLUE": ("AO_Interior_1.dds", (40, 60, 120)),
        "PILLAR": ("AO_A_Pillar.dds", (36, 36, 37))}
for tag, (f, col) in BAKE.items():
    Image.fromarray(np.clip(AO[f][..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(TEX + "/baked/C6_%s.png" % tag)
for tag, col in {"BLACK": (14, 14, 15), "CHROME": (185, 185, 190), "LIGHT": (210, 210, 205)}.items():
    Image.new("RGB", (8, 8), col).save(TEX + "/baked/C6_%s.png" % tag)
# dial texture: the non-linear speedo ring blanked (centre emblem + MPH kept), linear scale drawn by gauge_faces
g = Image.open(TEX + "/gauge_d.dds").convert("RGBA")
HUBPX = {"tach": (252, 244), "speed": (782, 248), "temp": (262, 426), "fuel": (770, 428)}
mask = Image.new("L", g.size, 0); md = ImageDraw.Draw(mask); cx, cy = HUBPX["speed"]
md.pieslice([cx - 266, cy - 266, cx + 266, cy + 266], 160, 412, fill=255)   # the art sweep 171..403 (lower-left dials stay)
md.ellipse([cx - 112, cy - 112, cx + 112, cy + 112], fill=0)
g.paste((30, 30, 30, 255), (0, 0), mask); g.convert("RGB").save(TEX + "/baked/C6_DIALS.png")
MAT = {"INT_Leather": "LEATHER", "INT_Plastic_Bump": "DASH", "INT_Plastic": "PLAST", "INT_Plastic_Dark": "PDARK", "INT_Trim": "TRIM",
       "INT_Speakers": "SPEAK", "INT_Pedals": "PEDAL", "INT_Pattern": "PATTERN", "INT_Ceiling": "CEIL", "INT_Carpet": "CARPET",
       "INT_Carpet_NM": "CARPET", "INT_Plastic_Steer_PH": "PLAST", "INT_Plastic_Red": "RED", "INT_Plastic_Blue": "BLUE",
       "INT_A_Pillar_Misc": "PILLAR", "INT_Mirror_Black": "BLACK", "INT_Belt_Chrome": "CHROME", "INT_Light_Innner": "LIGHT",
       "INT_Gauge": "DIALS"}
for m, tag in MAT.items():
    s["texture_slots"][m] = T + tag; s.setdefault("texture_sources", {})[T + tag] = "baked/C6_%s.png" % tag
DIRECT = {"INT_Stitching_C": ("STITCH", "INT_Stiches_DIFF.dds"), "INT_Stitching_S": ("KNOBST", "knob_s_d.dds"),
          "INT_Badge": ("BADGE", "int_badge.dds"), "INT_Z06_Seat": ("Z06SEAT", "z06_seat_d.dds"), "INT_Belt": ("BELT", "cinture.dds"),
          "INT_Badge_Steer": ("SBADGE", "steer_badge.dds"), "INT_Emblem_BG": ("EMBG", "144.DDS"), "INT_Emblem_Steer": ("SEMB", "steer_emblem_d.dds"),
          "INT_MFD": ("MFD", "mfd_logo.dds"), "INT_Badge_Mirror": ("MBADGE", "int_badge_mirror.dds"), "INT_Climate_Screen": ("CLIMATE", "climate_screen.dds"),
          "INT_Shift_Pattern": ("SHIFTPAT", "shift_pattern_d.dds"), "INT_RedBlue": ("REDBLUE", "attempt1.dds"),
          "INT_Gauge_screen": ("DIC", "dvd_disp.dds"), "INT_Carpet_Vette": ("MAT", "c6_carpet_d.dds")}
for m, (tag, f) in DIRECT.items():
    s["texture_slots"][m] = T + tag; s["texture_sources"][T + tag] = f
s["texture_slots"]["EXT_TL_Glass_Q"] = "Glass"
for t in set(T + v for v in MAT.values()) | set(T + v[0] for v in DIRECT.values()):
    s.setdefault("texture_dirs", {})[t] = TEX
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "STITCH", T + "SEMB", T + "Z06SEAT"})
s.setdefault("texture_upscale", {})[T + "DIALS"] = 2

# ---- the MW cabin out, AC cabin in ----
body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if (q if isinstance(q, str) else q.get("part")) != "KIT00_INTERIOR"
                 and not (isinstance(q, dict) and q.get("geo") == GEO)]
body["drop_slots"] = sorted(set(body.get("drop_slots", [])) | {"Tex_CORVETTE_INTERIOR"})
for k in ("inner_skin", "drop_uv_boxes"):           # old MW-cabin fixes
    body.pop(k, None)
body["recolor_boxes"] = [r for r in body.get("recolor_boxes", []) if r.get("to") != "Tex_CORVETTE_INTERIOR"]
SKIP = list(range(0, 37)) + [37, 38, 39, 42, 43, 47, 48, 49, 50, 51, 61, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 80,
                             82, 87, 92, 97, 100, 101, 109]
body["parts"].append(dict(src, part="COCKPIT_HR", skip_groups=SKIP,
                          note="out: HUD, frit/gradient/windscreen/defrost layers, room-mirror glass, needles+caps, dial glass, warning overlay, duplicate groups 100/101"))
SW = {0: "SBADGE", 1: "EMBG", 2: "DASH", 3: "PLAST", 4: "TRIM", 5: "PLAST", 6: "SEMB", 8: "LEATHER", 9: "KNOBST"}
for gi, tag in SW.items():
    body["parts"].append(dict(src, part="STEER_HR", groups=[gi], slot=T + "SW_" + tag))
    s["texture_sources"][T + "SW_" + tag] = s["texture_sources"][T + tag]; s["texture_dirs"][T + "SW_" + tag] = TEX
s["masked_texture_slots"] = sorted(set(s["masked_texture_slots"]) | {T + "SW_SEMB"})
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "headliner / pillar-top / stalk faces poking out of the MW roof (check_pokethru); lower = dash ends + vents at the doors get cut"}
body.pop("reduce", None)   # no UE LOD reduction: the quadric reduce tore thin cabin parts (see-through vents/pillars, black shards, blotchy shifter; user 2026-11-26)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ps_to_mt as P
P.PS_SCALE = 100.0
def mt_pts(part, groups=None):
    gg = P.load_src(GEO, "AC_C6", part, "A", {"src_scale": 100.0})
    q = np.array([c[0] for gi, (m, tl) in enumerate(gg) if groups is None or gi in groups for t in tl for c in t]) * 100
    q[:, 1] *= -1
    return q
w = mt_pts("STEER_HR", [8]); wc = sh((w.min(0) + w.max(0)) / 2)
rad = float(max(w.max(0)[1] - w.min(0)[1], w.max(0)[2] - w.min(0)[2]) / 2)
s["extract"] = {"SteeringWheel": {"from": "Body", "center": wc, "radius": round(rad + 1, 1), "x_range": [wc[0] - 12, wc[0] + 12],
                                  "socket": "SteeringWheel", "align_x": True, "static_behind": 7,   # column/stalks static; no LOD reduction (user: polygonal, black shards on turning)
                                 
                                  "uv_slots": sorted(set(T + "SW_" + t for t in SW.values()))}}

# ---- gauges ----
N = np.array([-0.95, 0.0, 0.30]); N /= np.linalg.norm(N)
tilt = round(-90 + math.degrees(math.asin(N[2])), 1)
HUB = {"Niddle_RPM": (35.08, -43.0, 74.37), "Niddle_Speed": (34.15, -32.37, 74.65),
       "Niddle_Fuel": (32.35, -21.4, 70.43), "Niddle_Temp": (32.51, -54.16, 70.43)}
dash = dict(s.get("dashboard", {}))
dash["sockets"] = [{"name": k, "loc": [round(float(v), 2) for v in np.array(sh(c)) + 0.1 * N], "rot": [0, -90, tilt]} for k, c in HUB.items()]
s["dashboard"] = dash
W_, H_ = 1024, 512
INK = [236, 236, 232]
s["gauge_faces"] = {T + "DIALS": [
    dict(center=[HUBPX["speed"][0] / W_, HUBPX["speed"][1] / H_], radius=0.205, min=0, max=220, text_step=20, line_step=10,
         start=171, end=403, font=0.13, number_radius=0.74, tick_major=0.84, tick_minor=0.91, captions=[["MPH", 0.42, 90]], caption_font=0.09, face_color=[30, 30, 30], ink=INK,
         minor_ink=[205, 205, 200], red_color=[200, 50, 30], font_file="ariali.ttf")]}
s["gauge_ranges"] = {"RPM": {"max": 7, "start": 136, "end": 312},
                     "Speed": {"max": 220, "value_scale": 1.609344, "start": 171, "end": 403},   # mph face: the game feeds km/h
                     "Fuel": {"start": 180, "end": 360}, "Temp": {"min": 37.8, "max": 126.7, "start": 180, "end": 360}}
s.pop("gauge_style", None)
bx = sh([28, -64, 62]) + sh([40, -12, 84])
body["uv_split"] = [{"from": T + "DIALS", "to": "Gauges", "box": [-2, -2, 3, 3], "box3d": bx}]
circ = [[HUBPX[k][0] / W_, HUBPX[k][1] / H_, r] for k, r in (("tach", 0.24), ("temp", 0.085), ("fuel", 0.085))]
circ += [[430 / W_, 429 / H_, 0.085], [601 / W_, 428 / H_, 0.085]]     # oil pressure + volts (art only)
s["emissive_slots"] = dict({k: v for k, v in s.get("emissive_slots", {}).items() if k != "Gauges"},
                           Gauges={"texture_slot": T + "DIALS", "glow": 2.0, "mask_from_gauges": True, "glow_circles": circ})

# ---- driving position + room mirror ----
eye = [round(wc[0] - 50, 1), round(wc[1], 1), round(wc[2] + 27, 1)]
bp = s["blueprint"]
bp["cockpit_camera"] = eye
bp["seats"].update({"DriverSeat_GEN_VARIABLE": [eye[0] + 3, eye[1], round(eye[2] - 79, 1)],
                    "PassengerSeat1_GEN_VARIABLE": [eye[0] + 3, -eye[1], round(eye[2] - 79, 1)]})
mq = mt_pts("COCKPIT_HR", [61]); mir = sh((mq.min(0) + mq.max(0)) / 2)
body["drop_boxes"] = [[mir[0] - 6, -12, mir[2] - 7, mir[0] + 9, 12, mir[2] + 9]]   # the AC mirror housing + stalk
body["boxes_union"] = True
body["drop_centroid_boxes"] = {"prefix": [T], "boxes": [[mir[0] - 9, -17, mir[2] - 10, mir[0] + 12, 17, mir[2] + 8]],
                               "note": "AC mirror housing faces straddling the vertex box (C6 'C' frame in the windscreen)"}
dv = np.array(mir) - np.array(eye); dv /= np.linalg.norm(dv)
r = np.array([-1.0, 0.0, 0.02]); r /= np.linalg.norm(r)
n = r - dv; X = -n / np.linalg.norm(n)
bp["components"]["RoomMirror_GEN_VARIABLE"] = mir
bp["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1),
                                                         round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
# dark reversed copy of the MW roof/pillar skin (single-sided, culled from inside): any gap between the AC trim and the
# MW shell shows dark headliner instead of sky (user 2026-11-26: C6 B/C-pillar slivers, Viper roof hole - the AC Viper
# is the roadster, it has no headliner)
# + the 2026-11-06 fix (user: "done"): flush black backs on the MW pillars/door tops/roof edge (were in the dropped
# Tex_CORVETTE_INTERIOR slot -> lost in the cabin swap = B-pillar crack + roof-corner holes, user 2026-11-26); the
# recolor boxes turn the ones seen from outside (roof rear corner, hatch corner) back to paint
MWSKIN = ["Paint", "Bottom", "Trim", "Tex_CORVETTE_MISC"]
body["inner_skin"] = [{"boxes": [[-160, 60, 40, 90, 110, 125], [-160, 40, 80, 0, 110, 125], [25, 45, 75, 90, 110, 125], [30, 0, 95, 90, 110, 125]],
                       "slot": T + "PDARK", "uv": [0.5, 0.5], "only_slots": MWSKIN, "inset": 0.0},
                      {"boxes": [[-145, 0, 85, 20, 90, 125]], "slot": T + "CEIL", "uv": [0.5, 0.5], "only_slots": ["Paint", "Tex_CORVETTE_MISC"], "inset": 0.8}]
for r in body.get("recolor_boxes", []):
    if r.get("from") in ("Tex_CORVETTE_INTERIOR", T + "PDARK") and r.get("only_uv"):
        r["from"], r["only_uv"] = T + "PDARK", [0.5, 0.5]
body["recolor_boxes"] = [r for r in body["recolor_boxes"] if r.get("to") != T + "PDARK"] + [
    {"from": "Bottom", "to": T + "PDARK", "uv": [0.5, 0.5], "box": [-160, 0, 54, 60, 78, 112],
     "note": "cabin-side Bottom lips (hatch corners, dash ends) to black: M_Body_Bottom renders beige (2026-11-06 fix)"}]
body["recolor_boxes"].sort(key=lambda r: r["from"] != "Bottom")   # Bottom lips first, then the PDARK -> Paint corners
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
# see-through slits between the door glass and the A/B pillars (white shard behind the seat, user 2026-11-26): sealed by
# tools/blender_fill_gaps.py strips (cars/fill/mw_corvette_body.json); black plug boxes showed as teeth outside (removed)
s["add_shapes"] = [a for a in s.get("add_shapes", []) if not a.get("pillar_plug")]
# AC hatch-surround slivers sticking up out of the MW roof rear edge (black wisps outside, 2026-11-26)
body["drop_centroid_boxes"]["boxes"] = [b for b in body["drop_centroid_boxes"]["boxes"] if b[0] != -113] + [
    [-113, -43, 99, -105, -28, 104], [-113, 28, 99, -105, 43, 104],
    [-134, -73, 79.3, -114, -55, 84], [-134, 55, 79.3, -114, 73, 84]]   # AC trim twigs on the rear deck by the hatch (video 1755)
# AC B-pillar trim crossing the MW pillar skin = jagged crack outside (user 2026-11-26): drop AC faces at/through it
body["drop_near_skin"] = {"prefix": [T], "boxes": [[-105, 45, 70, -77, 95, 115]], "margin": 1.0,
                          "shell_slots": ["Paint", "Glass", "Tex_CORVETTE_MISC"], "skip_uv": [0.5, 0.5]}
# slits left at the B-pillar front edge / A-pillar base / roof rear corner: black two-sided Blender seals only (the
# painted outward copies made a flap over the window, user 2026-11-26); boxes in cars/fill/mw_corvette_body.boxes.txt
# + the roof-rear-corner paint faces of the 2026-11-06 build (copies of the dropped MW cabin there; corner.json = those
# 18 faces outward in paint + their black backs)
body["extra_tris"] = [{"file": "cars/fill/mw_corvette_body.json", "slot": T + "PDARK", "uv": [0.5, 0.5]},
                      {"file": "cars/fill/mw_corvette_corner.json", "slot": T + "PDARK", "slot_out": "Paint", "uv": [0.5, 0.5]}]
json.dump(s, open(p, "w"), indent=1)
print("AC C6 cabin in:", p, "eye", eye, "wheel", wc, "r", round(rad, 1), "mirror", mir)
