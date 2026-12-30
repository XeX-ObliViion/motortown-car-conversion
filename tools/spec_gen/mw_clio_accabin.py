"""MW Clio V6 with an Assetto Corsa Renault Sport Clio V6 Phase II cabin (accr mod 2.1 via Modland, unencrypted kn5 ->
~/nfs-work/ac/clio/geo; data.acd left packed). User 2026-11-27: the MW Clio cabin has real holes (header/headliner)
-> detailed cabin of the real car. LHD like the AC car (the MW model was RHD).
Frame: windscreen top x 23.8 / z 131.1, base x 81.1 / z 93.3 (AC) vs 25.1 / 112.9 and 80.1 / 75.9 (MW); rear glass
mean x -164.8 (AC) vs -157.5 (MW): the MW cabin is ~7 cm shorter -> x scaled 0.966 about the front, z -17.8.
The mod has no AO map: flat colours per material (relative AC ksDiffuse levels), interior paint follows the body colour.
Cluster: tach 0-8 keeps its art (sweep 134.4..388), km/h speedo blanked + 0-160 mph drawn on the art's sweep
145.6..394.7; fuel (40 -> -40) and temp (130..235) arcs keep their art.
usage: mw_clio_accabin.py cars/mw_clio.json   (run on the cars/mw_clio.before_accabin.json copy)"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_clio.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/clio")
GEO, TEX = AC + "/geo", AC + "/textures"
SC, OFF = [0.966, 1.0, 1.0], [1.75, 0.0, -17.8]
sh = lambda v: [round(float(v[k]) * SC[k] + OFF[k], 2) for k in range(3)]
T = "Tex_ACCLIO_"
src = {"geo": GEO, "prefix": "AC_CLIO", "xform": {"s": SC, "t": OFF}, "src_scale": 100.0}
os.makedirs(TEX + "/baked", exist_ok=True)

# ---- materials: flat colours (no AO in this mod) ----
FLAT = {"LEATHER": (28, 28, 29), "SUEDE": (36, 36, 38), "PLAST": (31, 31, 32), "HEAD": (62, 62, 64), "TRIM": (78, 78, 80),
        "CARPET": (38, 38, 39), "METAL": (140, 140, 144), "RED": (170, 20, 15), "YELLOW": (200, 150, 20), "LIGHT": (205, 205, 200),
        "WHITE": (220, 220, 218), "BLACK": (14, 14, 15)}
for tag, col in FLAT.items():
    Image.new("RGB", (8, 8), col).save(TEX + "/baked/CLIO_%s.png" % tag)
MAT = {"INT_leather_seat": "LEATHER", "INT_leather_doors": "LEATHER", "INT_leather_dash": "LEATHER", "INT_leather_console": "LEATHER",
       "INT_leather_handbrake": "LEATHER", "INT_suedeperforated_seat": "SUEDE", "INT_alcantara": "SUEDE", "INT_velvet": "SUEDE",
       "INT_chrome_smooth": "SUEDE", "INT_fabric_hoodliner": "HEAD", "INT_leather_visors": "HEAD", "INT_plastic_grey": "HEAD",
       "INT_plastic_white": "TRIM", "INT_fabric": "CARPET", "INT_plastic_red": "RED", "INT_plastic_yellow": "YELLOW",
       "INT_glass_projector": "LIGHT", "INT_lights_lamp": "LIGHT", "INT_decals_white": "WHITE", "INT_decals_steer": "PLAST",
       "INT_rubber": "BLACK", "INT_metal_sled": "BLACK", "INT_metal_nodet": "BLACK", "INT_display": "BLACK", "INT_plastic_gauge": "BLACK"}
for m in ("INT_plastic_pillar", "INT_plastic_rough", "INT_plastic_button", "INT_plastic_smooth", "INT_plastic_console", "INT_plastic_dash",
          "INT_plastic_doors", "INT_plastic_speaker", "INT_woofer", "INT_plastic_hazard", "INT_plastic_shelf", "INT_plastic_shelf_cap",
          "EXT_plastic", "INT_plastic_embossed", "INT_plastic_shiny", "INT_plastic_vents", "EXT_frame"):
    MAT[m] = "PLAST"
for m in ("INT_chrome_satin", "INT_aluminium_brushed", "INT_PEDALS", "INT_chrome_polished_seat", "INT_metal", "INT_chrome_polished",
          "INT_aluminum_satin"):
    MAT[m] = "METAL"
for m, tag in MAT.items():
    s["texture_slots"][m] = T + tag; s.setdefault("texture_sources", {})[T + tag] = "baked/CLIO_%s.png" % tag
MAT["INT_carpaint"] = "PLAST"   # AC painted metal (floor, tunnel, door frames, header): as Paint it showed body colour through the glass and at the window tops (user 2026-11-27)
s["texture_slots"]["INT_carpaint"] = T + "PLAST"
# dial texture: the km/h speedo disc blanked, a 0-160 mph scale drawn by gauge_faces on the art's sweep
g = Image.open(TEX + "/ren_clio_03_gauges_diff.dds").convert("RGB")
SPD, TACH, FUEL, TEMP = (635.6, 245.9), (210.9, 247.3), (854.1, 98.5), (1006.4, 385.8)
ImageDraw.Draw(g).ellipse([SPD[0] - 214, SPD[1] - 214, SPD[0] + 214, SPD[1] + 214], fill=(49, 49, 49))
g.save(TEX + "/baked/CLIO_DIALS.png")
DIRECT = {"INT_decals": ("DECALS", "ren_clio_03_symbols_diff.dds"), "INT_fuel": ("DECALS", "ren_clio_03_symbols_diff.dds"),
          "INT_decals_embossed": ("EMBOSS", "ren_clio_03_symbols_embossed_opac.dds"), "INT_fabric_renault": ("EMBLEM", "ren_emblem_004_opac.dds"),
          "INT_plate": ("TAGS", "ren_clio_03_doortags_diff.dds"), "INT_decals_renault": ("TAGS", "ren_clio_03_doortags_diff.dds"),
          "INT_seams": ("STITCH", "stitch.png"), "INT_screw": ("SCREW", "screw.png"), "INT_screw_small": ("SCREWS", "screwSMALL.png"),
          "INT_shifter_gear": ("SHIFT", "ruf_shifter_001_diff.dds"), "INT_speaker": ("GRILLE", "grid_square.dds"), "INT_BELT": ("BELT", "cinture.dds"),
          "INT_gauge": ("DIALS", "baked/CLIO_DIALS.png")}
for m, (tag, f) in DIRECT.items():
    s["texture_slots"][m] = T + tag; s["texture_sources"][T + tag] = f
for t in set(T + v for v in MAT.values()) | set(T + v[0] for v in DIRECT.values()):
    s.setdefault("texture_dirs", {})[t] = TEX
s.setdefault("texture_upscale", {}).pop("Tex_CLIO_INTERIOR", None)
s["texture_upscale"][T + "DIALS"] = 2

# ---- the MW cabin out, AC cabin in (Tex_CLIO_INTERIOR stays: the glass/frit fills use its dark texel) ----
body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if (q if isinstance(q, str) else q.get("part")) != "KIT00_INTERIOR"
                 and not (isinstance(q, dict) and q.get("geo") == GEO)]
body["extra_tris"] = [e for e in body.get("extra_tris", []) if "lining" not in e["file"]]   # MW-cabin lining: redone after the swap
NEEDLES, CAPS = [106, 107, 109, 112], [105, 108, 110, 111]
body["parts"].append(dict(src, part="COCKPIT_HR", skip_groups=NEEDLES + CAPS + [3, 4, 82],
                          note="out: AC needles + caps (game needles), room-mirror housing + glass (game mirror), dial glass"))
SW = {0: "METAL", 1: "LEATHER", 2: "PLAST", 3: "STITCH", 4: "TAGS", 5: "PLAST", 6: "DECALS", 7: "PLAST"}
for gi, tag in SW.items():
    body["parts"].append(dict(src, part="STEER_HR", groups=[gi], slot=T + "SW_" + tag))
    s["texture_sources"][T + "SW_" + tag] = s["texture_sources"][T + tag]; s["texture_dirs"][T + "SW_" + tag] = TEX
body.pop("reduce", None)   # no UE LOD reduction (tears thin cabin parts, user 2026-11-26)
body["drop_outside_shell"] = {"prefix": [T], "z_min": 84, "note": "AC faces poking out of the MW roof/window tops (as on the other AC cabins)"}

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ps_to_mt as P
P.PS_SCALE = 100.0
def mt_pts(part, groups=None):
    gg = P.load_src(GEO, "AC_CLIO", part, "A", {"src_scale": 100.0})
    q = np.array([c[0] for gi, (m, tl) in enumerate(gg) if groups is None or gi in groups for t in tl for c in t]) * 100
    q[:, 1] *= -1
    return q
cen = lambda q: sh((q.min(0) + q.max(0)) / 2)
w = mt_pts("STEER_HR", [1]); wc = cen(w)
rad = float(max(w.max(0)[1] - w.min(0)[1], w.max(0)[2] - w.min(0)[2]) / 2)
s["extract"] = {"SteeringWheel": {"from": "Body", "center": wc, "radius": round(rad + 1, 1), "x_range": [wc[0] - 12, wc[0] + 12],
                                  "socket": "SteeringWheel", "align_x": True, "static_behind": 7,
                                  "uv_slots": sorted(set(T + "SW_" + t for t in SW.values()))}}

# ---- gauges: needle sockets on the AC caps ----
N = np.array([-0.827, -0.007, 0.562]); N /= np.linalg.norm(N)
tilt = round(-90 + math.degrees(math.asin(N[2])), 1)
HUB = {"Niddle_RPM": 108, "Niddle_Speed": 105, "Niddle_Fuel": 111, "Niddle_Temp": 110}
dash = dict(s.get("dashboard", {}))
dash["sockets"] = [{"name": k, "loc": [round(float(v), 2) for v in np.array(cen(mt_pts("COCKPIT_HR", [gi]))) + 0.1 * N], "rot": [0, -90, tilt]}
                   for k, gi in HUB.items()]
if "mfd" in dash:
    dash["mfd"]["up"] = -2.4      # odometer window under the speedo hub
s["dashboard"] = dash
W_, H_ = 1024, 512
s["gauge_faces"] = {T + "DIALS": [
    dict(center=[SPD[0] / W_, SPD[1] / H_], radius=0.2, min=0, max=160, text_step=20, line_step=10, start=145.6, end=394.7,
         font=0.15, number_radius=0.72, tick_major=0.84, tick_minor=0.91, red_from=999, captions=[["MPH", 0.36, 270]], caption_font=0.1,
         face_color=[49, 49, 49], ink=[238, 238, 234], minor_ink=[205, 205, 200], red_color=[200, 30, 20], font_file="arialbd.ttf")]}
s["gauge_ranges"] = {"RPM": {"max": 8, "start": 134.4, "end": 388},
                     "Speed": {"max": 160, "value_scale": 1.609344, "start": 145.6, "end": 394.7},   # mph face: the game feeds km/h
                     "Fuel": {"start": 40, "end": -40}, "Temp": {"min": 50, "max": 130, "start": 130, "end": 235}}
s.pop("gauge_style", None)
bx = sh([43, -52, 80]) + sh([56, -16, 96])
body["uv_split"] = [{"from": T + "DIALS", "to": "Gauges", "box": [-2, -2, 3, 3], "box3d": bx}]
circ = [[TACH[0] / W_, TACH[1] / H_, 0.21], [SPD[0] / W_, SPD[1] / H_, 0.21], [FUEL[0] / W_, FUEL[1] / H_, 0.115], [TEMP[0] / W_, TEMP[1] / H_, 0.115]]
s["emissive_slots"] = dict({k: v for k, v in s.get("emissive_slots", {}).items() if k != "Gauges"},
                           Gauges={"texture_slot": T + "DIALS", "glow": 1.5, "mask_from_gauges": True, "glow_circles": circ, "glow_gain": 1.4})

# ---- driving position (LHD) + room mirror ----
eye = [round(wc[0] - 50, 1), round(wc[1], 1), round(wc[2] + 25, 1)]
bp = s["blueprint"]
bp["cockpit_camera"] = eye
seat = [eye[0] + 3, eye[1], round(eye[2] - 79, 1)]; pas = [seat[0], -seat[1], seat[2]]
bp["seats"].update({"DriverSeat_GEN_VARIABLE": seat, "PassengerSeat1_GEN_VARIABLE": pas,
                    "PassengerSeat2_GEN_VARIABLE": list(pas), "PassengerSeat3_GEN_VARIABLE": list(pas)})   # two-seater (mid engine)
mir = cen(mt_pts("COCKPIT_HR", [3, 4]))
body.pop("drop_boxes", None)
s["mirror_check"] = {"hidden_max": 0.2, "room_max": 260,
                     "note": "LHD: right mirror partly behind the right A-pillar from the driver's seat (real car); room: the AC windscreen cover + header sit right above the mirror and face the driver, line of sight clear (render 2026-11-27)"}
dv = np.array(mir) - np.array(eye); dv /= np.linalg.norm(dv)
r = np.array([-1.0, 0.0, 0.02]); r /= np.linalg.norm(r)
n = r - dv; X = -n / np.linalg.norm(n)
bp["components"]["RoomMirror_GEN_VARIABLE"] = mir
bp["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1),
                                                         round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
json.dump(s, open(p, "w"), indent=1)
print("AC Clio cabin in:", p, "eye", eye, "wheel", wc, "r", round(rad, 1), "mirror", mir)
