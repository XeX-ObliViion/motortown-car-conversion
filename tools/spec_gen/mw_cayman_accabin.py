"""MW Cayman with the Assetto Corsa 987 Cayman S cabin (Wolff mod, unencrypted kn5 -> ~/nfs-work/ac/cayman987/geo).
User 2026-11-24: the MW cabin is far too rough (low poly, 512 px atlas, two steering wheels). Run after
cayman_kit_fixups.py on cars/mw_cayman.json (see ~/mt-work/build/cay_conv.sh).
Frame: AC (kn5 -> cm) -> MW Cayman: windscreen x 17.1..71.7 -> 5.9..63.9, z 86.7..120.8 -> 70.8..103.5 => OFF (-9.5, 0, -16.6).
AC multimap interior: diffuse = grey AO, colour from txDetail (this mod: sand beige) -> baked to a black 987 interior."""
import json, os, sys
import numpy as np
from PIL import Image

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_cayman.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/cayman987")
GEO, TEX = AC + "/geo", AC + "/textures"
OFF = [-9.5, 0.0, -16.6]
sh = lambda v: [round(v[k] + OFF[k], 2) for k in range(3)]
T = "Tex_ACCAY_"
src = {"geo": GEO, "prefix": "AC_CAYMAN", "xform": {"t": OFF}, "src_scale": 100.0}

# ---- bake AO x real colour (black leather / black plastic / aluminium trim) ----
COL = {"LEATHER": (30, 30, 31), "PLASTIC": (34, 34, 35), "HEADLINER": (46, 46, 48), "METAL": (150, 150, 152),
       "BLACK": (14, 14, 15)}
BASE = {"LEATHER": "Interior.dds", "PLASTIC": "Interior_Plastic.dds", "HEADLINER": "Interior.dds", "METAL": "Interior.dds"}
os.makedirs(TEX + "/baked", exist_ok=True)
for tag, col in COL.items():
    out = TEX + "/baked/ACCAY_%s.png" % tag
    if tag == "BLACK":
        Image.new("RGB", (8, 8), col).save(out); continue
    a = np.array(Image.open(TEX + "/" + BASE[tag]).convert("L").resize((2048, 2048))).astype(float)
    a = a / max(1.0, a[a > 8].mean())           # used texels average 1
    Image.fromarray(np.clip(a[..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(out)
MAT = {"bump_leather": "LEATHER", "leather": "LEATHER", "cloth": "LEATHER", "mottled": "LEATHER",
       "bump_plastic": "PLASTIC", "bump_plastic2": "PLASTIC", "plastic": "PLASTIC", "headliner": "HEADLINER",
       "metal": "METAL", "black": "BLACK"}
for m, tag in MAT.items():
    s["texture_slots"][m] = T + tag
    s.setdefault("texture_sources", {})[T + tag] = "baked/ACCAY_%s.png" % tag
DIRECT = {"carbon_fiber": ("CARBON", "Carbon_AO.dds"), "digital_gauge": ("LCD", "digital_gauge.dds"),
          "bump_stitching": ("STITCH", "Stitches.dds")}
for m in ("gauge_emissive", "reflector_cp", "badge_cp", "metal_cp", "headliner_tex", "plastic_cp", "rubber_cp"):
    DIRECT[m] = ("LOD0", "interior_lod0.dds")
for m, (tag, f) in DIRECT.items():
    s["texture_slots"][m] = T + tag; s["texture_sources"][T + tag] = f
s["texture_slots"]["glass"] = "Glass"
for t in set(T + v for v in MAT.values()) | set(T + v[0] for v in DIRECT.values()):
    s.setdefault("texture_dirs", {})[t] = TEX
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "STITCH"})
s.setdefault("texture_upscale", {})[T + "LOD0"] = 2      # crisp redrawn dials

# ---- body: MW cabin out (its interior atlas, the flat MW steering disc), AC cockpit + wheel in ----
body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if not (isinstance(q, dict) and q.get("geo") == GEO)]   # re-runnable
# old MW cabin out forward of the AC cabin's rear end (x -89.5); the MW luggage area behind the seats stays (seen
# through the hatch: the AC model has none -> see-through before, check_seethru.py)
s["slot_boxes"] = [b for b in s.get("slot_boxes", []) if not b.get("old_cabin")] + [
    {"meshes": ["Body"], "from": "Tex_CAYMAN_INTERIOR", "to": "OldCabin", "box": [-90, -120, -20, 250, 120, 200],
     "drop": True, "centroid": True, "old_cabin": True}]
# luggage-area side walls / rear fender insides (single-sided outer panels) seen through the hatch: black inner copies
body["inner_skin"] = {"boxes": [[-195, -96, 15, -88, 96, 100]], "slot": "Bottom", "uv": [0.5, 0.5], "inset": 0.0,
                      "note": "rear luggage area walls were see-through from the seat (check_seethru)"}
body["parts"] += [dict(src, part="COCKPIT_HR", skip_groups=[7, 27, 29, 30, 41, 12, 26, 28, 31, 33],
                       note="AC needles + their black centre caps (26/28/31/33: the black spots the game needles clipped, user 2026-11-26) out, light-glow layer and room-mirror glass out"),
                  ]
# STEER_HR on its own slots (same textures) so the extract takes only the wheel, never the dash beside it
SW = {0: "LOD0", 1: "LEATHER", 2: "PLASTIC", 3: "STITCH", 4: "METAL", 5: "LOD0"}
for g, tag in SW.items():
    body["parts"].append(dict(src, part="STEER_HR", groups=[g], slot=T + "SW_" + tag))
    s["texture_sources"][T + "SW_" + tag] = s["texture_sources"][T + tag]
    s["texture_dirs"][T + "SW_" + tag] = TEX
s["masked_texture_slots"] = sorted(set(s["masked_texture_slots"]) | {T + "SW_STITCH"})
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "headliner / pillar-top / stalk faces poking out of the MW roof (check_pokethru); lower = dash ends + vents at the doors get cut"}
body.pop("reduce", None)   # no UE LOD reduction: the quadric reduce tore thin cabin parts (see-through vents/pillars, black shards, blotchy shifter; user 2026-11-26)

e = {"from": "Body", "center": sh([23.5, -37.4, 77.4]), "radius": 21, "x_range": [3, 26], "socket": "SteeringWheel",
     "align_x": True, "uv_slots": sorted(set(T + "SW_" + t for t in SW.values())), "static_behind": 7}
s["extract"] = {"SteeringWheel": e}
s.pop("add_shapes", None)          # the hand-built 3-spoke wheel goes; the AC 987 wheel replaces it
s["texture_upscale"].pop(T + "LOD0", None)   # the AC atlas is already 2048

# ---- gauges: needle pivots of the AC needles (MW frame), projected onto the dial art (AC v 1..2: row = 2 - v) ----
import math
NRM = (-0.954, 0.0, 0.30)          # cluster faces lean ~17 deg back
def sock(name, q):
    return {"name": name, "loc": [round(q[k] + 0.3 * NRM[k], 2) for k in range(3)], "rot": [0, -90, round(-90 + math.degrees(math.asin(0.30)), 1)]}
# pivots = the AC centre caps (the true dial centres; the old needle-end pivots sat ~1 cm off -> needles swept off-centre)
s["dashboard"] = {"sockets": [sock("Niddle_Speed", (33.6, -46.9, 65.1)), sock("Niddle_RPM", (34.6, -36.9, 66.5)),
                              sock("Niddle_Fuel", (34.07, -24.92, 66.32)), sock("Niddle_Temp", (34.07, -24.92, 66.32))],
                  "parent_socket": "SteeringWheel"}
# real 987 cluster: grey faces, black numerals. Tach (0-8, red 7.2) and fuel/temp keep the AC art; the km/h speedo is
# redrawn in mph (US 987 Cayman S: 0-180 mph) in the same style
s["gauge_faces"] = {T + "LOD0": [
    {"center": [0.8436, 0.4946], "face": [0.8436, 0.4946, 0.14],   # on the AC centre cap = the needle pivot (uv of the socket)
      "radius": 0.112, "min": 0, "max": 180, "text_step": 20,
     "line_step": 10, "start": 140, "end": 400, "font": 0.15, "captions": [["MPH", 0.36, 90]], "caption_font": 0.09,
     "face_color": [188, 189, 187], "ink": [22, 22, 24], "minor_ink": [40, 40, 42], "glow_color": [235, 235, 230]}]}
# right dial (one centre pivot): temp on the top arc 40..120 (243 -> 301.5 deg), fuel on the right arc 0 -> 4/4 (27.5 -> -19 deg)
s["gauge_ranges"] = {"RPM": {"max": 8}, "Speed": {"max": 180, "value_scale": 1.609344},
                     "Temp": {"min": 40, "max": 120, "start": 243, "end": 301.5}, "Fuel": {"start": 27.5, "end": -19}}   # mph face: the game feeds km/h
body["uv_split"] = [{"from": T + "LOD0", "to": "Gauges", "box": [0.62, -1.0, 1.0, -0.07], "box3d": [30, -56, 56, 42, -18, 76], "note": "AC v runs 1..2: uv_split row = 1 - v"}]
s["emissive_slots"] = {"Gauges": {"texture_slot": T + "LOD0", "glow": 2.5, "mask_from_gauges": True,
                                  "glow_base": TEX + "/interior_light.dds"}}

# ---- driving position (AC seat: cushion top z ~45, back top z 99 at x -77..-48; headliner 107) + room mirror ----
eye = (-40.0, -37.4, 86.5)        # 91 put the wheel rim across the cluster (user 2026-11-26)
# seats stay at z 12 (old eye 91 - 79): the game mounts the steering wheel relative to the driver seat, so lowering the
# seat with the eye would lower the wheel too and keep it across the cluster (user 2026-11-26, 350Z)
s["blueprint"]["seats"] = {"DriverSeat_GEN_VARIABLE": [eye[0] + 3, eye[1], 12.0],
                           "PassengerSeat1_GEN_VARIABLE": [eye[0] + 3, -eye[1], 12.0]}
s["blueprint"]["cockpit_camera"] = list(eye)
mir = (9.0, 0.0, 95.0)             # AC room-mirror glass (x 7.3-10.8, z 91.7-98.7), dropped with its housing
body["drop_boxes"] = [[5, -12, 88, 19, 12, 98.5], [4, -14, 89, 14, 14, 101]]
body["boxes_union"] = True
d = [m_ - e_ for m_, e_ in zip(mir, eye)]; dl = math.sqrt(sum(x * x for x in d)); d = [x / dl for x in d]
r = [-1.0, 0.0, 0.02]; rl = math.sqrt(sum(x * x for x in r)); r = [x / rl for x in r]
n = [a - b for a, b in zip(r, d)]; nl = math.sqrt(sum(x * x for x in n)); X = [-x / nl for x in n]
s["blueprint"]["components"]["RoomMirror_GEN_VARIABLE"] = list(mir)
s["blueprint"]["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1),
                                                                     round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
json.dump(s, open(p, "w"), indent=1)
print("AC 987 cabin in (stage 1: geometry); wheel centre", e["center"])
