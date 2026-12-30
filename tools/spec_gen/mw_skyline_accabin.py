"""MW Skyline R34 with an Assetto Corsa R34 GT-R cabin (Nasher edit, Omori Factory S1 model; unencrypted kn5 ->
~/nfs-work/ac/r34n/geo; data.acd left packed). User 2026-11-24: MW cabins far too rough -> detailed cabin of the real car.
RHD like the MW car. Frame: windscreen top x 29.5 / z 119.6 (AC) vs 23.9 / 108.3 (MW), bottom x 93.5 vs 86.2,
roof 127.9 vs 115.8 => OFF (-6.4, 0, -11.7). Door cards (AC groups 3-9 / 10-16) ride in the door meshes.
Cluster: NISMO 0-11k tach keeps its art (sweep = the game's 140..400); 320 km/h speedo redrawn 0-200 mph; fuel and
temp keep their art (drawn rotated in the atlas: top arcs on the car, like the game's sweep).
usage: mw_skyline_accabin.py cars/mw_skyline.json   (run on the cars/mw_skyline.before_accabin.json copy)"""
import json, math, os, sys
import numpy as np
from PIL import Image

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_skyline.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/r34n")
GEO, TEX = AC + "/geo", AC + "/textures"
OFF = [-6.4, 0.0, -11.7]
sh = lambda v: [round(float(v[k]) + OFF[k], 2) for k in range(3)]
T = "Tex_ACR34_"
src = {"geo": GEO, "prefix": "AC_R34N", "xform": {"t": OFF}, "src_scale": 100.0}
os.makedirs(TEX + "/baked", exist_ok=True)

# ---- AC multimap: INT_cockpit_OCC = grey AO (L), colour from txDetail -> baked ----
ao = np.array(Image.open(TEX + "/INT_cockpit_OCC.dds").convert("L")).astype(float); ao = ao / max(1.0, ao[ao > 8].mean())
COL = {"ALC": (60, 60, 61), "PLAST": (32, 33, 32), "LEATHER": (26, 26, 27), "BMETAL": (110, 110, 112), "METAL": (118, 118, 120),
       "CARPET": (38, 38, 40), "HEADLINER": (52, 52, 54)}
for tag, col in COL.items():
    Image.fromarray(np.clip(ao[..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(TEX + "/baked/R34_%s.png" % tag)
# dial overlay (alpha) composed over a dark face: one opaque dial texture, the grey backing layer is left out
d = Image.open(TEX + "/gauges_dials.dds").convert("RGBA"); bg = Image.new("RGBA", d.size, (30, 30, 32, 255))
Image.alpha_composite(bg, d).convert("RGB").save(TEX + "/baked/R34_DIALS.png")
Image.new("RGB", (8, 8), (24, 24, 25)).save(TEX + "/baked/R34_RUBBER.png")
MAT = {"Fabric": "ALC", "Fabric_P2": "ALC", "Plastico": "PLAST", "Leather": "LEATHER", "Fabric_P1": "LEATHER",
       "INT_Skin_Rig": "LEATHER", "Metal_Brushed": "BMETAL", "Metal": "METAL", "Carpet": "CARPET", "Headliner": "HEADLINER",
       "INT_Dials_Alfa": "DIALS", "INT_Rubber": "RUBBER"}
for m, tag in MAT.items():
    s["texture_slots"][m] = T + tag; s.setdefault("texture_sources", {})[T + tag] = "baked/R34_%s.png" % tag
DIRECT = {"INT_Details_Extra": ("EXTRA", "INT_Details_EXTRA.dds"), "INT_Plastic": ("EXTRA", "INT_Details_EXTRA.dds"),
          "INT_Metal": ("EXTRA", "INT_Details_EXTRA.dds"), "interior_logo": ("EXTRA", "INT_Details_EXTRA.dds"),
          "INT_DEcals": ("DECALS", "INT_Decals.dds"), "INT_Seams": ("SEAMS", "Cuci.png"), "INT_Grid_Round": ("GRID", "grille_circle.dds"),
          "INT_Belt": ("BELT", "cinture.dds"), "INT_MFD": ("MFD", "MFD.dds"), "Pedals": ("PEDALS", "pedals.dds"),
          "EXT_Black": ("BLACK", "black.dds"), "Cluster_plastic": ("CLUSTER", "dash_plastic01.dds")}
for m, (tag, f) in DIRECT.items():
    s["texture_slots"][m] = T + tag; s["texture_sources"][T + tag] = f
s["texture_slots"]["EXT_Carpaint"] = "Paint"
for t in set(T + v for v in MAT.values()) | set(T + v[0] for v in DIRECT.values()):
    s.setdefault("texture_dirs", {})[t] = TEX
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "DECALS", T + "SEAMS", T + "GRID", T + "MFD"})
s.setdefault("texture_upscale", {})[T + "DIALS"] = 4

# ---- MW cabin out (Body + door cards), AC cabin in ----
isgeo = lambda q: isinstance(q, dict) and q.get("geo") == GEO
for mn in ("Body", "Door_Left", "Door_Right"):
    m = s["meshes"][mn]
    m["parts"] = [q for q in m["parts"] if (q if isinstance(q, str) else q.get("part")) != "KIT00_INTERIOR" and not isgeo(q)]
    m["drop_slots"] = sorted(set(m.get("drop_slots", [])) | {"Tex_SKYLINE_INTERIOR", "Tex_SKYLINE_GAUGES"})
# door cards (AC groups 3-9 / 10-16) stay in the Body: Motor Town doors don't open, and riding in the door meshes left a
# visible gap at the dash (user 2026-11-26)
body = s["meshes"]["Body"]
body["clip_skip_prefix"] = [T]     # the Body's door cut-outs (clip_boxes drop) must not remove the AC door cards
SKIP = [0, 1, 17, 18, 19, 20, 21, 22, 23, 24, 66, 67]
body["parts"].append(dict(src, part="COCKPIT_HR", skip_groups=SKIP,
                          note="out: dial glass, room-mirror glass, AC needles+caps (game needles), grey dial backing, door cards (doors)"))
SW = {0: "EXTRA", 1: "PLAST", 2: "LEATHER", 3: "DECALS", 4: "SEAMS"}
for g, tag in SW.items():
    body["parts"].append(dict(src, part="STEER_HR", groups=[g], slot=T + "SW_" + tag))
    s["texture_sources"][T + "SW_" + tag] = s["texture_sources"][T + tag]; s["texture_dirs"][T + "SW_" + tag] = TEX
s["masked_texture_slots"] = sorted(set(s["masked_texture_slots"]) | {T + "SW_DECALS", T + "SW_SEAMS"})
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "headliner / pillar-top / stalk faces poking out of the MW roof (check_pokethru); lower = dash ends + vents at the doors get cut"}
body.pop("reduce", None)   # no UE LOD reduction: the quadric reduce tore thin cabin parts (see-through vents/pillars, black shards, blotchy shifter; user 2026-11-26)
# keep the MW body's own drop_uv_boxes (outer tail-lamp lens covers) - popping them lost that fix

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ps_to_mt as P
P.PS_SCALE = 100.0
def mt_pts(part, groups=None):
    g = P.load_src(GEO, "AC_R34N", part, "A", {"src_scale": 100.0})
    q = np.array([c[0] for gi, (m, tl) in enumerate(g) if groups is None or gi in groups for t in tl for c in t]) * 100
    q[:, 1] *= -1
    return q
w = mt_pts("STEER_HR", [2]); wc = sh((w.min(0) + w.max(0)) / 2)
rad = float(max(w.max(0)[1] - w.min(0)[1], w.max(0)[2] - w.min(0)[2]) / 2)
s["extract"] = {"SteeringWheel": {"from": "Body", "center": wc, "radius": round(rad + 1, 1), "x_range": [wc[0] - 12, wc[0] + 12],
                                  "socket": "SteeringWheel", "align_x": True, "static_behind": 7,   # column/stalks static; no LOD reduction (user: polygonal, black shards on turning)
                                 
                                  "uv_slots": sorted(set(T + "SW_" + t for t in SW.values()))}}

# ---- gauges ----
N = np.array([-0.93, 0.0, 0.36]); N /= np.linalg.norm(N)
tilt = round(-90 + math.degrees(math.asin(N[2])), 1)
HUB = {"Niddle_RPM": (69.43, 30.65, 80.19), "Niddle_Speed": (69.39, 44.64, 80.17),
       "Niddle_Fuel": (67.87, 54.98, 76.24), "Niddle_Temp": (67.87, 20.49, 76.26)}
dash = dict(s.get("dashboard", {}))
dash["sockets"] = [{"name": k, "loc": [round(float(v), 2) for v in np.array(sh(c)) + 0.1 * N], "rot": [0, -90, tilt]} for k, c in HUB.items()]
s["dashboard"] = dash
F = dict(face_color=[30, 30, 32], ink=[238, 238, 236], minor_ink=[210, 210, 208], red_color=[215, 30, 25], font_file="arialbd.ttf")
# the AC overlay's tach/fuel/temp markings are BLACK (made for a lit grey backing layer we leave out): invisible on the dark
# face day and night (user 2026-11-26: only the speedo readable). Tach: white markings drawn over the art (no face, so the
# oil-pressure sub-dial stays); fuel + temp: new faces on the game's top-arc sweep (their art arcs were on the dial sides,
# the needles swept the top: UVs are upright on the car, uvscale check).
s["gauge_faces"] = {T + "DIALS": [
    dict(F, center=[0.7025, 0.7103], face=[0.7025, 0.7103, 0.29], radius=0.27, min=0, max=200, text_step=20, line_step=10,
         start=140, end=400, font=0.13, number_radius=0.68, captions=[["MPH", 0.4, 90]], caption_font=0.08),
    dict(F, center=[0.2892, 0.2893], radius=0.27, min=0, max=11, text_step=1, line_step=0.5, start=140, end=400,
         font=0.17, number_radius=0.8, tick_major=0.88, tick_minor=0.93, tick_outer=1.0, red_from=9),
    dict(F, center=[0.8661, 0.2772], face=[0.8661, 0.2772, 0.15], radius=0.13, min=0, max=1, text_step=1, line_step=0.25,
         start=210, end=330, font=0.32, number_radius=0.62, labels={"0": "E", "1": "F"}, tick_major=0.8, tick_minor=0.88),
    dict(F, center=[0.1466, 0.7307], face=[0.1466, 0.7307, 0.165], radius=0.13, min=40, max=120, text_step=80, line_step=20,
         start=210, end=330, font=0.32, number_radius=0.62, labels={"40": "C", "120": "H"}, red_from=110,
         tick_major=0.8, tick_minor=0.88)]}

s["gauge_ranges"] = {"RPM": {"max": 11}, "Speed": {"max": 200, "value_scale": 1.609344}}   # mph face: the game feeds km/h
s.pop("gauge_style", None)
bx = sh([58, 4, 60]) + sh([78, 70, 95])
# keep the MW body's other uv_splits: BRAKELIGHT -> HEADLIGHT (the shared lamp atlas' headlamp part). Replacing the list
# lost it and the headlamps glowed with the brake-light art = red (user 2026-11-26)
body["uv_split"] = [u for u in body.get("uv_split", []) if u.get("to") != "Gauges"] + [
    {"from": T + "DIALS", "to": "Gauges", "box": [-2, -2, 3, 3], "box3d": bx}]
s["emissive_slots"] = dict({k: v for k, v in s.get("emissive_slots", {}).items() if k != "Gauges"},
                           Gauges={"texture_slot": T + "DIALS", "glow": 2.0, "mask_from_gauges": True,
                                   "glow_circles": [[0.2892, 0.2893, 0.29], [0.8661, 0.2772, 0.155], [0.1466, 0.7307, 0.16]]})

# ---- driving position + room mirror ----
eye = [round(wc[0] - 52, 1), round(wc[1], 1), round(wc[2] + 25, 1)]
bp = s["blueprint"]
bp["cockpit_camera"] = eye
bp["seats"].update({"DriverSeat_GEN_VARIABLE": [eye[0] + 3, eye[1], round(eye[2] - 79, 1)],
                    "PassengerSeat1_GEN_VARIABLE": [eye[0] + 3, -eye[1], round(eye[2] - 79, 1)]})
mq = mt_pts("COCKPIT_HR", [1]); mir = sh((mq.min(0) + mq.max(0)) / 2)
body["drop_boxes"] = [[mir[0] - 6, -12, mir[2] - 7, mir[0] + 9, 12, mir[2] + 9]]   # the AC mirror housing + stalk
body["boxes_union"] = True
# + the AC door's outer shut faces (rear-edge metal strip, front-edge black/rubber shards) standing out of the MW skin
# at the door seams now the doors are in the Body (user video 2026-11-26)
_edge = [b for sy in (-1, 1) for b in ([-59, *sorted((sy * 79, sy * 92)), 90], [62, *sorted((sy * 79, sy * 92)), 90])]
_edge = [[e[0], e[1], 15, e[0] + 6 if e[0] < 0 else 74, e[2], 90] for e in _edge]   # |y| > 79: only what stands out
body["drop_centroid_boxes"] = {"prefix": [T], "boxes": [[mir[0] - 9, -17, mir[2] - 10, mir[0] + 12, 17, mir[2] + 8]] + _edge,
                               "note": "AC mirror housing faces straddling the vertex box (C6 'C' frame in the windscreen)"}
dv = np.array(mir) - np.array(eye); dv /= np.linalg.norm(dv)
r = np.array([-1.0, 0.0, 0.02]); r /= np.linalg.norm(r)
n = r - dv; X = -n / np.linalg.norm(n)
bp["components"]["RoomMirror_GEN_VARIABLE"] = mir
bp["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1),
                                                         round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
# doors stay in the one-piece Body (MT doors never open; the cut-out doors read as pushed in from outside, user
# 2026-11-26): no Body door cut-out, the door components keep a hidden stub + a collision box over each door
for k in ("clip_boxes", "clip_mode", "clip_skip_prefix"):
    body.pop(k, None)
for mn, sy in (("Door_Left", -1), ("Door_Right", 1)):
    y0, y1 = sorted((sy * 62, sy * 88))
    s["meshes"][mn]["placeholder"] = [-57, y0, 15, 69, y1, 103]
# the MW door's cabin-side window frame / mirror sail (MISC atlas, tan) -> black like the real R34 trim
s["slot_boxes"] = [b for b in s.get("slot_boxes", []) if not b.get("door_frame")] + [
    {"meshes": ["Body"], "from": "Tex_SKYLINE_MISC", "to": "Bottom", "box": [25, 54, 68, 70, 78, 104],
     "abs_y": True, "centroid": True, "door_frame": True}]
# inner sill covers: the MW inner sill trim went with its cabin; gap between the AC carpet edge (|y| 70) and the sill (78)
s["add_shapes"] = [a for a in s.get("add_shapes", []) if not a.get("sill_cover")] + [
    {"mesh": "Body", "type": "box", "slot": "Bottom", "uv": [0.5, 0.5], "center": [11, sy * 74.5, 16], "size": [142, 8, 32],
     "sill_cover": True} for sy in (-1, 1)]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
# MW rear door seam: the quarter panel's front lip stands 1.5-2 cm proud of the door + quarter (diagonal x -52..-66 for
# z 18..66) = "doors not sitting flush" (user 2026-11-26) -> pulled in to the skin line
body["flatten_ridges"] = {"boxes": [[-70, 78, 14, -48, 92, 72]], "span": 6, "slots": ["Paint"]}
# black teeth at the rear-glass lower corners: the AC parcel shelf's cut edge over the MW deck (paint between the teeth,
# user 2026-11-26) -> black Blender seals between the shelf teeth and the MW glass frame (boxes in cars/fill/*.boxes.txt)
body.pop("extra_tris", None)   # tried: Blender seals there made more shards; dropping the shards (below) is cleaner
body["drop_near_skin"] = {"mode": "over_skin", "prefix": [T, "Bottom", "Tex_SKYLINE_MISC"], "boxes": [[-175, 40, 76, -145, 70, 95]],
                          "margin": 4.0, "shell_slots": ["Paint"]}
# door handle pocket = soft shadow decal in the masked BADGING atlas: alpha clip tore it into ragged holes (user video
# 2026-11-26) -> opaque on dark inside its box
s["texture_alpha_fill"] = {"Tex_SKYLINE_BADGING": [{"box": [0.385, 0.425, 0.78, 0.535], "min_alpha": 16}]}
json.dump(s, open(p, "w"), indent=1)
print("AC R34 cabin in:", p, "eye", eye, "wheel", wc, "r", round(rad, 1), "mirror", mir)
