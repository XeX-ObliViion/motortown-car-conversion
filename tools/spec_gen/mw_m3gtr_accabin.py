"""MW M3 GTR with an Assetto Corsa E46 M3 cabin ("Maid Cafe" mod, 6-speed manual, unencrypted kn5 -> ~/nfs-work/ac/e46m3/geo).
User 2026-11-24: MW cabin far too rough (wheel too small, low poly). Frame AC -> MW: windscreen x 16.1..98.0 -> 41.0..119.9,
z 90.3..133.2 -> 76.4..116.5, roof 140.8 -> 122.5 => OFF (23.5, 0, -17) (headliner ends just under the MW roof).
AC multimap: diffuse = grey AO, colour from txDetail (this mod: black leather / black plastic) -> baked to real colours.
Stage 1 = geometry + materials; gauges / eye / mirror follow (needle pivots projected onto gauge_d)."""
import json, math, os, sys
import numpy as np
from PIL import Image

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_m3gtr.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/e46m3")
GEO, TEX = AC + "/geo", AC + "/textures"
OFF = [23.5, 0.0, -17.0]
sh = lambda v: [round(v[k] + OFF[k], 2) for k in range(3)]
T = "Tex_ACE46_"
src = {"geo": GEO, "prefix": "AC_E46", "xform": {"t": OFF}, "src_scale": 100.0}

# ---- bake AO x real colour (real E46 M3: black Nappa, black plastics, Titanshadow trim, anthracite headliner) ----
BAKE = {  # material: (AO base, colour, tag)
    "INT_Leather": ("AO_Interior_1.dds", (30, 30, 31), "LEATHER"), "INT_Leather_Colored": ("AO_Interior_1.dds", (30, 30, 31), "LEATHER"),
    "INT_Plastic_Bump": ("AO_Interior_1.dds", (34, 34, 35), "PBUMP"), "INT_Plastic": ("AO_Interior.dds", (36, 36, 37), "PLASTIC"),
    "INT_Plastic_Red": ("AO_Interior.dds", (120, 22, 20), "PRED"), "INT_Trim": ("AO_Interior_1.dds", (64, 66, 70), "TRIM"),
    "INT_Rubber": ("AO_Interior_2.dds", (20, 20, 21), "RUBBER"), "INT_Metal": ("AO_Interior_2.dds", (140, 140, 142), "METAL"),
    "INT_Ceiling": ("AO_Interior_2.dds", (52, 52, 54), "CEIL"), "INT_Carpet": ("AO_Interior_2.dds", (32, 32, 33), "CARPET"),
    "INT_Plastic_Gauge": ("AO_Gauge.dds", (34, 34, 35), "GAUGEPL"), "INT_SRS": ("AO_NM_Int.dds", (36, 36, 37), "NMINT"),
    "INT_Footrest": ("AO_NM_Int.dds", (36, 36, 37), "NMINT"), "INT_Leather_Logo": ("AO_Misc.dds", (30, 30, 31), "LOGO")}
FLAT = {"BLACK": (14, 14, 15), "LIGHTS": (90, 90, 92)}
os.makedirs(TEX + "/baked", exist_ok=True)
done = set()
for mat, (base, col, tag) in BAKE.items():
    out = "baked/ACE46_%s.png" % tag
    if tag not in done:
        a = np.array(Image.open(TEX + "/" + base).convert("L")).astype(float)
        a = a / max(1.0, a[a > 8].mean())
        Image.fromarray(np.clip(a[..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(TEX + "/" + out)
        done.add(tag)
    s["texture_slots"][mat] = T + tag; s.setdefault("texture_sources", {})[T + tag] = out
for tag, col in FLAT.items():
    Image.new("RGB", (8, 8), col).save(TEX + "/baked/ACE46_%s.png" % tag); s["texture_sources"][T + tag] = "baked/ACE46_%s.png" % tag
for mat in ("INT_Pedals", "INT_Ridges", "INT_Tris", "EXT_Black", "INT_Gauge_Misc", "INT_Arrow_Plastic"):
    s["texture_slots"][mat] = T + "BLACK"
s["texture_slots"]["INT_Lights"] = T + "LIGHTS"
DIRECT = {"INT_Gauge": ("GAUGE", "gauge_d.dds"), "INT_Gauge_Symbol": ("SYMBOL", "int_gauge_xmas.dds"),
          "INT_Badge_1": ("BADGE1", "int_badge_1.dds"), "INT_Badge_2": ("BADGE2", "int_badge_2.dds"),
          "INT_Badge_3": ("BADGE3", "int_badge_3.dds"), "INT_BMW_Emblem": ("EMBLEM", "rim_badge.dds"),
          "INT_Shifter": ("SHIFT", "int_shift.dds"), "INT_Belt": ("BELT", "cinture.dds"), "INT_Speakers": ("SPEAKER", "speaker.dds"),
          "INT_Gauge_Screen": ("SCREEN", "head_unit.dds"), "INT_Stitch": ("STITCH", "110.dds")}
for mat, (tag, f) in DIRECT.items():
    s["texture_slots"][mat] = T + tag; s["texture_sources"][T + tag] = f
s["texture_slots"]["INT_Chrome"] = "Trim"
for m in ("INT_Gauge_Glass", "INT_Lamp_Glass"):
    s["texture_slots"][m] = "Glass"
for t in set(s["texture_slots"][m] for m in list(BAKE) + list(DIRECT)) | {T + "BLACK", T + "LIGHTS"}:
    s.setdefault("texture_dirs", {})[t] = TEX
# dial art and symbols are alpha-tested markings over the dark cluster plastic (dark faces, white numerals)
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "GAUGE", T + "SYMBOL", T + "NMINT", T + "LOGO", T + "STITCH"})

# ---- body: MW cabin out, AC cockpit in ----
body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if not (isinstance(q, dict) and q.get("geo") == GEO)]
body["parts"] = [q for q in body["parts"] if (q if isinstance(q, str) else q["part"]) != "KIT00_INTERIOR"]
SKIP = [29, 30, 33, 34, 37,                  # needles (the game turns its own)
        28, 31, 32, 35, 36,                  # needle caps
        1, 2, 51, 58, 46, 60, 61,            # headlamp bulbs, duplicate windscreen, defrost / frit decals
        59, 63, 11, 71, 22,                  # room-mirror glass (game RoomMirror), mirror light, gradient overlays, net
        40, 47, 48, 49, 70, 73, 74, 75, 76]  # untextured tach-light quads
body["parts"].append(dict(src, part="COCKPIT_HR", skip_groups=SKIP))
body["drop_slots"] = sorted(set(body.get("drop_slots", [])) | {"Tex_M3GTR_INTERIOR"})   # MW cabin leftovers in the body shell
SW = {0: "LEATHER", 1: "PLASTIC", 2: "PBUMP", 3: "EMBLEM", 4: "NMINT", 5: "BADGE1", 6: "STITCH"}
for g, tag in SW.items():     # own slots so the extract takes only the wheel
    body["parts"].append(dict(src, part="STEER_HR", groups=[g], slot=T + "SW_" + tag))
    s["texture_sources"][T + "SW_" + tag] = s["texture_sources"][T + tag]; s["texture_dirs"][T + "SW_" + tag] = TEX
s["masked_texture_slots"] = sorted(set(s["masked_texture_slots"]) | {T + "SW_NMINT", T + "SW_STITCH"})
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "headliner / pillar-top / stalk faces poking out of the MW roof (check_pokethru); lower = dash ends + vents at the doors get cut"}
body["reduce"] = 0.45          # 296k-tri AC cockpit (0.25 tore thin parts)
s["extract"] = {"SteeringWheel": {"from": "Body", "center": sh([22.3, -35.2, 89.3]), "radius": 21, "x_range": [11 + OFF[0], 34 + OFF[0]],
                                  "socket": "SteeringWheel", "align_x": True, "reduce": 0.5, "static_behind": 7,
                                  "uv_slots": sorted(set(T + "SW_" + t for t in SW.values()))}}
s.pop("add_shapes", None)
json.dump(s, open(p, "w"), indent=1)
print("AC E46 cabin in (stage 1); wheel centre", s["extract"]["SteeringWheel"]["center"])

# ---- stage 2: gauges, driving position, room mirror ----
s = json.load(open(p))
# dial plane = alpha-tested markings; M_Glow is opaque -> bake the markings onto the dark face colour (real E46 M3: dark
# faces, white numerals, orange-red night lighting)
g = Image.open(TEX + "/gauge_d.dds").convert("RGBA")
face = Image.new("RGBA", g.size, (28, 28, 30, 255)); face.alpha_composite(g)
face.convert("RGB").save(TEX + "/baked/ACE46_GAUGEFACE.png")
s["texture_sources"][T + "GAUGE"] = "baked/ACE46_GAUGEFACE.png"
s["masked_texture_slots"] = [x for x in s["masked_texture_slots"] if x != T + "GAUGE"]
NRM = (-0.933, 0.0, 0.36)
def sock(name, q):
    return {"name": name, "loc": [round(q[k] + 0.3 * NRM[k], 2) for k in range(3)], "rot": [0, -90, round(-90 + math.degrees(math.asin(0.36)), 1)]}
# speedo (left) / tach (right): dial-art centres; fuel (left small) / coolant (right small): needle pivot ends
s["dashboard"] = {"sockets": [sock("Niddle_Speed", (74.93, -38.68, 76.49)), sock("Niddle_RPM", (75.08, -29.51, 76.8)),
                              sock("Niddle_Fuel", (73.89, -48.21, 73.8)), sock("Niddle_Temp", (74.62, -22.19, 75.45))],
                  "parent_socket": "SteeringWheel"}
s["gauge_faces"] = {T + "GAUGE": [   # km/h speedo -> US E46 M3 0-160 mph in the same style; tach (0-9, oil temp) kept
    {"center": [0.768, 0.247], "face": [0.768, 0.247, 0.24], "radius": 0.2, "min": 0, "max": 160, "text_step": 20,
     "line_step": 10, "start": 140, "end": 400, "font": 0.15, "captions": [["MPH", 0.42, 90]], "caption_font": 0.08,
     "face_color": [28, 28, 30], "ink": [240, 240, 236], "minor_ink": [220, 220, 216], "glow_color": [255, 120, 40]}]}
s.pop("gauge_style", None)
s["gauge_ranges"] = {"RPM": {"max": 9}, "Speed": {"max": 160, "value_scale": 1.609344}}   # mph face: the game feeds km/h
s["meshes"]["Body"]["uv_split"] = [{"from": T + "GAUGE", "to": "Gauges", "box": [-0.1, -1.1, 1.1, 0.1]}]
s["emissive_slots"] = {"Gauges": {"texture_slot": T + "GAUGE", "glow": 2.5, "mask_from_gauges": True,
                                  "glow_base": TEX + "/gauge_d.dds", "glow_tint": [255, 120, 40]},
                       "NeedleGlow": s.get("emissive_slots", {}).get("NeedleGlow", {"texture_slot": "Tex_M3GTR_NEEDLE", "glow": 2.0})}
# driving position: AC wheel hub (45.8, -35.2, 72.3) -> eye ~52 cm behind, 21 cm above (E46 seat), headliner ~121
eye = (-6.0, -35.2, 93.0)
s["blueprint"]["seats"].update({"DriverSeat_GEN_VARIABLE": [eye[0] - 2, eye[1], eye[2] - 81],
                                "PassengerSeat1_GEN_VARIABLE": [eye[0] - 2, -eye[1], eye[2] - 81]})
s["blueprint"]["cockpit_camera"] = list(eye)
mir = (43.0, 0.0, 104.0)     # AC room-mirror glass x 14.9..24.5 + 23.5, z 118.2..124 - 17
body = s["meshes"]["Body"]
body["drop_boxes"] = [[36, -16, 98, 50, 16, 110]]; body["boxes_union"] = True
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
print("stage 2: gauges / eye", eye)
