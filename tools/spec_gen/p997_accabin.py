"""997 Turbo (MW_997TT and PS_997TT) with an Assetto Corsa 997 Turbo cabin (Evolution Motorsports mod, unencrypted kn5 ->
~/nfs-work/ac/p997t/geo). User 2026-11-24: "the interior on the 997TT looks broken". Both bodies share the same cabin
frame (windscreen x 17.2..84.7, z 70.9..108.9, roof 114.3). AC model sits 7.45 cm off-centre in y; windscreen cowl
x 122.2 -> 84.7, roof 126.6 -> 114.3 => OFF (-36.5, -7.45, -12.5).
The AC dial faces are one flat texel (blank) -> five generated dial discs (extra_triangles with UVs) on their own texture,
drawn by gauge_faces (US 997 Turbo: oil pressure | speedo 0-200 mph | tach 0-8, red 6.75 | fuel | water temp).
usage: p997_accabin.py cars/<spec>.json"""
import json, math, os, sys
import numpy as np
from PIL import Image

p = sys.argv[1]
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/p997t")
GEO, TEX = AC + "/geo", AC + "/textures"
OFF = [-36.5, -7.45, -12.5]
T = "Tex_AC997_"
src = {"geo": GEO, "prefix": "AC_997T", "xform": {"t": OFF}, "src_scale": 100.0}
os.makedirs(TEX + "/baked", exist_ok=True)

# ---- materials: plain AC textures where they are colour; multimap AO bases baked x the real colour (black leather) ----
BAKE = {"INT_Plastic_White_Seat": ("INT_Occlusion.dds", (34, 34, 35), "SEATPL"),
        "INT_Skin_pointed": ("INT_Occlusion.dds", (30, 30, 31), "SKIN"), "INT_Skin_Grey_BOTTOM": ("INT_Occlusion.dds", (30, 30, 31), "SKIN"),
        "INT_Skin_Grey": ("INT_Occlusion.dds", (30, 30, 31), "SKIN"),
        "INT_Plastic_Grey_satinata_BOTTOM": ("INT_Occlusion.dds", (34, 34, 35), "SEATPL"),
        "INT_Plastic_Grey_satinata": ("INT_Occlusion.dds", (34, 34, 35), "SEATPL"),
        "INT_Plastic_Flat": ("INT_Occlusion.dds", (34, 34, 35), "SEATPL"), "INT_Metal_Alu": ("INT_Occlusion.dds", (150, 150, 152), "ALU"),
        "INT_Carpet_Base": ("INT_Occlusion.dds", (32, 32, 33), "CARPET")}
done = set()
for mat, (base, col, tag) in BAKE.items():
    if tag not in done:
        a = np.array(Image.open(TEX + "/" + base).convert("L")).astype(float); a = a / max(1.0, a[a > 8].mean())
        Image.fromarray(np.clip(a[..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(TEX + "/baked/AC997_%s.png" % tag)
        done.add(tag)
    s["texture_slots"][mat] = T + tag; s.setdefault("texture_sources", {})[T + tag] = "baked/AC997_%s.png" % tag
DIRECT = {"METAL": ("LOD0", "interior_lod0.png"), "HEADLINER": ("LOD0", "interior_lod0.png"), "PLASTIC": ("LOD0", "interior_lod0.png"),
          "BADGE": ("LOD0M", "interior_lod0.png"), "MOTTLED": ("LEATHER", "leather.dds"), "BUMP_LEATHER": ("LEATHER", "leather.dds"),
          "LEATHER": ("LEATHER", "leather.dds"), "CLOTH": ("LEATHER", "leather.dds"), "REFLECTOR": ("LIGHTS", "lights_lod0.png"),
          "DIGITAL_GAUGE": ("BLACK", "common_black.dds"), "RUBBER": ("BLACK", "common_black.dds"), "SOLID": ("BLACK", "common_black.dds"),
          "GAUGE_EMISSIVE": ("BLACK", "common_black.dds"),
          "INT_DECALS_Flat_alfa": ("DECALS", "INT_Decals_DIF.dds"), "INT_DECALS_Metal_alfa": ("DECALS", "INT_Decals_DIF.dds"),
          "INT_DECALS_Plastic_ref": ("DECALS", "INT_Decals_DIF.dds"), "INT_DECALS_Plastic_base": ("DECALS", "INT_Decals_DIF.dds"),
          "INT_Stich": ("STITCH", "INT_Stiches_DIFF.dds"), "INT_Logo": ("LOGO", "LOGO.dds")}
for mat, (tag, f) in DIRECT.items():
    s["texture_slots"][mat] = T + tag; s["texture_sources"][T + tag] = f
for m in ("GLASS", "int_glass"):
    s["texture_slots"][m] = "Glass"
for t in set(v[2] for v in BAKE.values()) | set(v[0] for v in DIRECT.values()):
    s.setdefault("texture_dirs", {})[T + t] = TEX
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "LOD0M", T + "STITCH", T + "DECALS"})
s.setdefault("texture_upscale", {})[T + "LOD0"] = 4          # 512 px atlas: switchgear lettering legible

# ---- body: the old cabin out (the source car's interior texture slots), AC cockpit + seats + carpets in ----
body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if not (isinstance(q, dict) and q.get("geo") == GEO)]
old_int = [v for k, v in s["texture_slots"].items() if "INTERIOR" in v.upper() and not v.startswith(T)]
body["drop_slots"] = sorted(set(body.get("drop_slots", [])) | set(old_int))
body["parts"] += [dict(src, part="COCKPIT_HR", skip_groups=[14, 25, 27, 29, 6, 0, 1],
                       note="AC needles out (game needles), room-mirror glass, blank dial faces + LCD plates (generated dials replace them)"),
                  dict(src, part="CARPETS"), dict(src, part="CARPETSURROUND")]
SW = {0: "DECALS", 1: "STITCH", 2: "SKIN", 3: "SEATPL", 4: "ALU", 5: "LOGO", 6: "DECALS", 7: "DECALS", 8: "DECALS", 9: "DECALS"}
for g, tag in SW.items():
    body["parts"].append(dict(src, part="STEER_HR", groups=[g], slot=T + "SW_" + tag))
    s["texture_sources"][T + "SW_" + tag] = s["texture_sources"][T + tag]; s["texture_dirs"][T + "SW_" + tag] = TEX
s["masked_texture_slots"] = sorted(set(s["masked_texture_slots"]) | {T + "SW_STITCH", T + "SW_DECALS"})
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "headliner / pillar-top / stalk faces poking out of the MW roof (check_pokethru); lower = dash ends + vents at the doors get cut"}
body.pop("reduce", None)   # no UE LOD reduction: the quadric reduce tore thin cabin parts (see-through vents/pillars, black shards, blotchy shifter; user 2026-11-26)
wc = [74.8 + OFF[0], -28.7 + OFF[1], 75.3 + OFF[2]]
s["extract"] = {"SteeringWheel": {"from": "Body", "center": [round(v, 2) for v in wc], "radius": 21,
                                  "x_range": [wc[0] - 11, wc[0] + 11], "socket": "SteeringWheel", "align_x": True, "static_behind": 7,   # column/stalks static; no LOD reduction (user: polygonal, black shards on turning)
                                 
                                  "uv_slots": sorted(set(T + "SW_" + t for t in SW.values()))}}
s.pop("add_shapes", None)

# ---- five generated dial faces over the AC (blank) ones ----
N = np.array([-0.978, 0.012, 0.205]); N /= np.linalg.norm(N)                 # faces the driver
RIGHT = np.array([0.0, 1.0, 0.0]); RIGHT -= RIGHT.dot(N) * N; RIGHT /= np.linalg.norm(RIGHT)
UP = np.cross(N, RIGHT); UP = UP if UP[2] > 0 else -UP
DIALS = [  # name, face centre (x on the AC face, y, z), radius cm, texture cell centre u
    ("oil", (56.83, -52.1, 64.8), 3.2, 0.1), ("speed", (56.64, -45.65, 66.73), 4.4, 0.3), ("tach", (56.95, -36.47, 68.43), 4.9, 0.5),
    ("fuel", (56.83, -25.7, 66.69), 4.4, 0.7), ("temp", (57.2, -20.27, 64.84), 3.2, 0.9)]
RU, RR, ROW = 0.095, 0.095 * 2048 / 512, 0.5                                # texture 2048 x 512, one cell per dial
Image.new("RGB", (2048, 512), (14, 14, 15)).save(TEX + "/baked/AC997_DIALS.png")
s["texture_sources"][T + "DIALS"] = "baked/AC997_DIALS.png"; s["texture_dirs"][T + "DIALS"] = TEX
pos, uvs, centres = [], [], {}
for name, c, r, cu in DIALS:
    c = np.array(c) + 0.15 * N; centres[name] = c
    seg = 40
    for k in range(seg):     # clockwise as the driver sees it -> normal towards the driver
        a0, a1 = -2 * math.pi * k / seg, -2 * math.pi * (k + 1) / seg
        for q in (np.zeros(2), np.array([math.cos(a0), math.sin(a0)]), np.array([math.cos(a1), math.sin(a1)])):
            pos.append([round(float(v), 3) for v in c + r * (q[0] * RIGHT + q[1] * UP)])
            uvs.append([round(cu + q[0] * RU, 5), round(1 - (ROW - q[1] * RR), 5)])
body["extra_triangles"] = [e for e in body.get("extra_triangles", []) if e.get("slot") != T + "DIALS"] + [
    {"slot": T + "DIALS", "positions": pos, "uvs": uvs, "note": "generated 997 dial faces"}]
F = dict(face_color=[14, 14, 15], ink=[240, 240, 236], minor_ink=[215, 215, 212], red_color=[225, 40, 25],
         glow_color=[255, 255, 250], font_file="arialbd.ttf")
cell = lambda cu, r: {"center": [cu, ROW], "face": [cu, ROW, RU * 0.98], "radius": RU * 0.86}
s["gauge_faces"] = {T + "DIALS": [
    # far-left oil-pressure dial: the game drives no oil needle -> plain dark face (no painted static needle)
    dict(cell(0.3, 4.4), min=0, max=200, text_step=20, line_step=10, start=140, end=400, font=0.15, captions=[["MPH", 0.35, 90]], caption_font=0.1, **F),
    dict(cell(0.5, 4.9), min=0, max=8, text_step=1, line_step=0.5, start=140, end=400, red_from=6.75, font=0.2, captions=[["x1000/min", 0.35, 90], ["turbo", 0.55, 90]], caption_font=0.09, **F),
    dict(cell(0.7, 4.4), min=0, max=1, text_step=1, line_step=0.25, start=210, end=330, font=0.3, labels={"0": "0", "1": "1/1"}, captions=[["FUEL", 0.35, 90]], caption_font=0.12, **F),
    dict(cell(0.9, 3.2), min=40, max=120, text_step=80, line_step=20, start=210, end=330, font=0.3, labels={"40": "C", "120": "H"}, red_from=110, captions=[["°C", 0.35, 90]], caption_font=0.12, **F)]}
s["gauge_ranges"] = {"RPM": {"max": 8}, "Speed": {"max": 200, "value_scale": 1.609344}}   # mph face: the game feeds km/h
s.pop("gauge_style", None)
body["uv_split"] = [u for u in body.get("uv_split", []) if u.get("to") != "Gauges"] + [
    {"from": T + "DIALS", "to": "Gauges", "box": [-0.1, -0.1, 1.1, 1.1]}]
s["emissive_slots"] = {"Gauges": {"texture_slot": T + "DIALS", "glow": 2.5, "mask_from_gauges": True}}
tilt = round(-90 + math.degrees(math.asin(0.205)), 1)
sock = lambda nm, c: {"name": nm, "loc": [round(float(v), 2) for v in c + 0.3 * N], "rot": [0, -90, tilt]}
s["dashboard"] = {"sockets": [sock("Niddle_Speed", centres["speed"]), sock("Niddle_RPM", centres["tach"]),
                              sock("Niddle_Fuel", centres["fuel"]), sock("Niddle_Temp", centres["temp"])],
                  "parent_socket": "SteeringWheel"}

# ---- driving position + room mirror ----
eye = (wc[0] - 50, wc[1], wc[2] + 25)
s["blueprint"]["cockpit_camera"] = [round(v, 1) for v in eye]
s["blueprint"]["seats"].update({"DriverSeat_GEN_VARIABLE": [round(eye[0] + 3, 1), round(eye[1], 1), round(eye[2] - 79, 1)],
                                "PassengerSeat1_GEN_VARIABLE": [round(eye[0] + 3, 1), round(-eye[1], 1), round(eye[2] - 79, 1)]})
mir = (30.4, 0.0, 96.6)
body["drop_boxes"] = [[24, -16, 90, 37, 16, 103]]; body["boxes_union"] = True
d = [m_ - e_ for m_, e_ in zip(mir, eye)]; dl = math.sqrt(sum(x * x for x in d)); d = [x / dl for x in d]
r = [-1.0, 0.0, 0.02]; rl = math.sqrt(sum(x * x for x in r)); r = [x / rl for x in r]
n = [a - b for a, b in zip(r, d)]; nl = math.sqrt(sum(x * x for x in n)); X = [-x / nl for x in n]
s["blueprint"]["components"]["RoomMirror_GEN_VARIABLE"] = list(mir)
s["blueprint"]["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1),
                                                                     round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
json.dump(s, open(p, "w"), indent=1)
print("AC 997 cabin in:", p, "eye", s["blueprint"]["cockpit_camera"], "dropped old slots", old_int)
# PS body: its old mirror glass (MISC) stays in the housings in front of the working mirrors (gate: stock-glass faces)
s = json.load(open(p))
s["slot_boxes"] = [b for b in s.get("slot_boxes", []) if not b.get("old_mirror_glass")] + [
    {"meshes": ["Body"], "from": "Tex_997TT_MISC", "to": "Tex_997TT_MISC", "drop": True, "abs_y": True,
     "box": [18, 78, 66, 36, 97, 86], "old_mirror_glass": True}] if s["car"] == "PS_997TT" else     [b for b in s.get("slot_boxes", []) if not b.get("old_mirror_glass")]
# the AC cluster's own faint km/h dial markings (BADGE layer) float in front of the generated dials -> out of the cluster
s["slot_boxes"] = [b for b in s["slot_boxes"] if not b.get("ac_dial_marks")] + [
    {"meshes": ["Body"], "from": T + "LOD0M", "to": T + "LOD0M", "drop": True, "box": [52, -57, 58, 62, -15, 77], "ac_dial_marks": True}]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
json.dump(s, open(p, "w"), indent=1)
