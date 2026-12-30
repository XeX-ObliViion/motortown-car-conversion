"""MW Elise with the Assetto Corsa Elise 111R '05 cabin (Kunos model, Miroke update; ShareMods lotus_elise.zip ->
~/nfs-work/ac/elise111r/geo). User 2026-12-11: MW cabin too rough (faceted cluster, blocky door card) -> cabin swap.
In the MW frame the AC cabin is LHD (loader mirrors y), like the MW car. Frame AC -> MW: roof 113.5 -> 100.5, windscreen top
x 21.8 -> 25.5, wheel hub (22, 25.3, 64.9) lands at the MW hub (23..26, 52..54) => OFF (4, 0, -13).
AC multimap: diffuse = grey AO (int_occ), colour from txDetail -> baked AO x real colour (real 111R: black leather /
cloth, dark grey plastics, bare aluminium tub and pedals, white-faced RPM / MPH dials)."""
import json, math, os, sys
import numpy as np
from PIL import Image

p = sys.argv[1] if len(sys.argv) > 1 else "cars/mw_elise.json"
s = json.load(open(p))
AC = os.path.expanduser("~/nfs-work/ac/elise111r/geo")
GEO, TEX = AC + "/geo", AC + "/textures"
OFF = [4.0, 0.0, -13.0]
sh = lambda v: [round(v[0] + OFF[0], 2), round(-v[1], 2), round(v[2] + OFF[2], 2)]   # the dae loader mirrors AC y
T = "Tex_ACELI_"
src = {"geo": GEO, "prefix": "AC_ELI", "xform": {"t": OFF}, "src_scale": 100.0}

BAKE = {  # material: (AO base, colour, tag)
    "INT_aluminium": ("int_occ.dds", (160, 160, 163), "ALU"), "INT_grey_plastic": ("int_occ.dds", (46, 46, 48), "GREY"),
    "INT_black_plastic": ("int_occ.dds", (30, 30, 31), "PLASTIC"), "INT_blac_leather": ("int_occ.dds", (28, 28, 29), "LEATHER"),
    "INT_leather_dotted": ("int_occ.dds", (30, 30, 31), "DOTTED"), "INT_spotted_plastic": ("int_occ.dds", (38, 38, 39), "SPOTTED"),
    "INT_velvet_seat": ("int_occ.dds", (36, 36, 38), "CLOTH"), "INT_velvet": ("int_occ.dds", (30, 30, 30), "CARPET"),
    "INT_plastic_door": ("int_occ.dds", (34, 34, 35), "DOOR"), "INT_chrome": ("int_occ.dds", (150, 150, 152), "CHROME"),
    "INT_carbon": ("int_occ.dds", (24, 24, 25), "CARBON"),
    "INT_leather_dotted_wheel": ("int_occ.dds", (30, 30, 31), "WDOT"), "INT_blac_leather_wheel": ("int_occ.dds", (28, 28, 29), "WLEATHER")}
FLAT = {"BLACK": (14, 14, 15), "RED": (150, 22, 20)}
os.makedirs(TEX + "/baked", exist_ok=True)
for mat, (base, col, tag) in BAKE.items():
    out = "baked/ACELI_%s.png" % tag
    a = np.array(Image.open(TEX + "/" + base).convert("L")).astype(float)
    a = a / max(1.0, a[a > 8].mean())
    Image.fromarray(np.clip(a[..., None] * np.array(col, float), 0, 255).astype(np.uint8), "RGB").save(TEX + "/" + out)
    s["texture_slots"][mat] = T + tag; s.setdefault("texture_sources", {})[T + tag] = out
for tag, col in FLAT.items():
    Image.new("RGB", (8, 8), col).save(TEX + "/baked/ACELI_%s.png" % tag); s["texture_sources"][T + tag] = "baked/ACELI_%s.png" % tag
for mat in ("INT_black_matte", "CAR_black_plastic", "CAR_dark"):
    s["texture_slots"][mat] = T + "BLACK"
s["texture_slots"]["INT_red_plastic"] = T + "RED"
s["texture_slots"]["CAR_chassis"] = "Paint"            # door inner skins are body colour on the real car
s["texture_slots"]["CAR_LOGO_elise"] = T + "LOGO"
DIRECT = {"INT_seams": ("STITCH", "cuciture.dds"), "int_decals": ("DECALS", "lotus_decals.dds"),
          "INT_controlpanel_D": ("PANEL", "INT_control_panel.dds"), "INT_belt": ("BELT", "Cockpit_Belt.dds"),
          "elise radio": ("RADIO", "radio.dds"), "lotus_gauges_05": ("GAUGE", "dash_05.dds"),
          "INT_white_plastic": ("WHITE", "Col_White_D.dds"), "INT_side_light": ("SIDELIGHT", "car_refractor_d.dds"),
          "INT_speakers_cover": ("SPEAKER", "INT_LeatherBlack_D.dds"), "CAR_LOGO_elise": ("LOGO", "CAR_logo_D.dds")}
for mat, (tag, f) in DIRECT.items():
    s["texture_slots"][mat] = T + tag; s["texture_sources"][T + tag] = f
for m in ("INT_glass", "INT_glass_dark", "INT_Vetro"):
    s["texture_slots"][m] = "Glass"
for t in [k for k in s["texture_sources"] if k.startswith(T)]:
    s.setdefault("texture_dirs", {})[t] = TEX
s["masked_texture_slots"] = sorted(set(s.get("masked_texture_slots", [])) | {T + "STITCH", T + "DECALS"})

# ---- body: MW cabin out, AC cockpit in ----
body = s["meshes"]["Body"]
body["parts"] = [q for q in body["parts"] if not (isinstance(q, dict) and q.get("geo") == GEO)]
body["parts"] = [q for q in body["parts"] if (q if isinstance(q, str) else q["part"]) != "KIT00_INTERIOR"]
SKIP = [59, 60, 61, 62, 63, 64, 65, 66, 67, 68,   # needles + caps (the game turns its own)
        4, 13, 48]                                # cluster glass, rear-window and windscreen inner glass (MW glass stays)
body["parts"].append(dict(src, part="COCKPIT_HR", skip_groups=SKIP))
for g_ in ("GEO_GUAINA_CAMBIO_SUB0", "GEO_GUAINA_CAMBIO_SUB1"):   # gear-lever gaiter: lever floated over an open tunnel hole (user 2026-12-12)
    body["parts"].append(dict(src, part=g_))
SW = {0: "LOGO", 1: "ALU", 2: "WDOT", 3: "WLEATHER", 4: "PLASTIC"}
for g, tag in SW.items():     # own slots so the extract takes only the wheel
    body["parts"].append(dict(src, part="STEER_HR", groups=[g], slot=T + "SW_" + tag))
    s["texture_sources"][T + "SW_" + tag] = s["texture_sources"][T + tag]; s["texture_dirs"][T + "SW_" + tag] = TEX
body["drop_outside_shell"] = {"prefix": [T], "z_min": 70}
body.pop("reduce", None)
body.pop("recolor_boxes", None)   # MISC->Glass made the outer window trim see-through (user 2026-12-11)
s["mirror_check"] = {"room_max": 60, "note": "48 cm2 = the black lining of the windscreen header 2-4 cm above the mirror mount (header was see-through before; 2026-12-12)"}
body["inner_skin"] = [{"boxes": [[-92, 0, 82, 28, 84, 106]], "slot": T + "BLACK", "uv": [0.5, 0.5],
                        "only_slots": ["Paint", "Bottom", "Tex_ELISE_MISC", "Tex_ELISE_BRAKELIGHT"], "inset": 0.0,
                        "smooth": True, "note": "inset 0: an inset copy cracked open along the roof centre crease"},
                      {"boxes": [[-100, 36, 62, -20, 84, 82], [-100, 36, 82, -92, 84, 98]], "slot": T + "BLACK", "uv": [0.5, 0.5],
                       "only_slots": ["Paint", "Bottom", "Tex_ELISE_MISC"], "inset": 0.0,
                       "note": "rear side panels / B-pillar behind the door glass: single-sided, see-through from the seat (user 2026-12-12)"},
                      {"boxes": [[-126, 56, 40, 14, 87, 62], [14, 56, 40, 58, 87, 62]], "slot": "Paint", "uv": [0.5, 0.5],
                       "only_slots": ["Paint", "Bottom", "Tex_ELISE_MISC"], "inset": 0.0, "smooth": True,
                       "note": "door / rear-quarter top under the window: single-sided paint, a see-through slit and a black strip from the seat; real Elise sill is body colour (user 2026-12-12)"},
                      {"boxes": [[28, 36, 62, 52, 84, 106], [14, 36, 62, 28, 70, 82]], "slot": T + "BLACK", "uv": [0.5, 0.5],
                       "only_slots": ["Paint", "Bottom", "Tex_ELISE_MISC"], "inset": 0.0, "smooth": True,
                       "note": "AC cabin is the roadster (no roof): MW hardtop roof + A-pillars single-sided, invisible from inside (user 2026-12-11)"}]
body["extra_tris"] = [{"file": "cars/fill/mw_elise_header.json", "slot": T + "BLACK", "uv": [0.5, 0.5], "note": "windscreen header plate: hole left by the dropped MW mirror base, seen from inside (2026-12-11)"}]
body["recolor_boxes"] = [r for r in body.get("recolor_boxes", []) if r.get("from") != "Glass"] + [{"from": "Glass", "to": "Glass", "uv": [0, 0], "box": [42, 54, 62, 60, 60, 73],
    "note": "windscreen bottom corners: thin glass faces on the black border = black spikes at the A-pillar bases from the seat (user 2026-12-13); from==to drops them"}]
body["drop_centroid_boxes"] = [{"boxes": [[42, 59, 59.5, 58, 64, 70.5], [42, -64, 59.5, 58, -59, 70.5]], "prefix": ["Tex_ACELI_PLASTIC", "Tex_ACELI_BLACK", "Bottom"], "note": "cut-off ends of the AC roadster A-pillar trim = black spikes at the windscreen pillar bases (user 2026-12-13)"}]
body["extra_tris"].append({"file": "cars/fill/mw_elise_rear_slits.json", "slot": "Tex_ACELI_BLACK", "uv": [0.5, 0.5], "note": "slits behind the seats seen from the raised eye (check_seethru yaw 240/132, 2026-12-13)"})
body["extra_tris"].append({"file": "cars/fill/mw_elise_aseal.json", "slot": "Tex_ACELI_BLACK", "uv": [0.5, 0.5], "note": "gap between door front end and dash end / A-pillar base (user 37.webp, 2026-12-13); blender_fill_gaps box 40,-68,52,58,-58,62 gap 5 --mirror-y"})
s["mirror_check"] = {"room_max": 150, "note": "black windscreen header plate above the room mirror faces the real (AC DRIVEREYES) eye; not a source mirror (2026-12-13)"}
# cowl strip (cars/fill/mw_elise_cowl.json) removed 2026-12-13: jagged black teeth along the dash top (user); seethru unchanged without it
hub = sh([22.3, 25.25, 64.9])
s["extract"] = {"SteeringWheel": {"from": "Body", "center": hub, "radius": 17, "x_range": [14 + OFF[0], 33 + OFF[0]],
                                  "socket": "SteeringWheel", "socket_offset": [0, 0, 0], "align_x": True, "static_behind": 7,
                                  "uv_slots": sorted(set(T + "SW_" + t for t in SW.values()))}}

# ---- gauges: white RPM (left, 0-10) / MPH (right, 0-160) dials; caps: group 60 = RPM (dial u 0.25), 62 = MPH (u 0.75) ----
sys.path.insert(0, "tools")
import ps_to_mt as P
G = P.load_dae(GEO + "/AC_ELI_COCKPIT_HR_A.dae")
F = np.array([[c[0] for c in t] for t in G[69][1]], float) * 100
nrm = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]).sum(0); nrm /= np.linalg.norm(nrm)
if nrm[0] > 0: nrm = -nrm                                   # faces the driver (-x)
cap = lambda g: (np.array([[c[0] for c in t] for t in G[g][1]], float).reshape(-1, 3) * 100).mean(0)
pitch = round(-90 + math.degrees(math.asin(max(-1, min(1, nrm[2])))), 1)
sock = lambda name, q: {"name": name, "loc": sh([q[k] + 0.3 * nrm[k] for k in range(3)]), "rot": [0, -90, pitch]}
s["dashboard"] = {"sockets": [sock("Niddle_RPM", cap(60)), sock("Niddle_Speed", cap(62))], "parent_socket": "SteeringWheel"}
s.pop("gauge_faces", None); s.pop("gauge_style", None)
s["gauge_ranges"] = {"RPM": {"max": 10, "start": 135, "end": 405}, "Speed": {"max": 160, "start": 154, "end": 385, "value_scale": 1.609344}}   # speedo: 0 / 160 mph ticks measured on dash_05.dds (user 2026-12-13: read low)
body["uv_split"] = [u for u in body.get("uv_split", []) if u.get("to") != "Gauges"] + [{"from": T + "GAUGE", "to": "Gauges", "box": [-0.1, -1.1, 1.1, 0.1]}]
s["emissive_slots"] = {"Gauges": {"texture_slot": T + "GAUGE", "glow": 1.2, "mask_from_gauges": True},
                       "NeedleGlow": s.get("emissive_slots", {}).get("NeedleGlow", {"texture_slot": "Tex_ELISE_NEEDLE", "glow": 2.0})}

# ---- LHD driving position ----
eye = tuple(sh([-21.74, 25.115, 87.57]))   # AC car.ini DRIVEREYES (0.25115, 0.875721, -0.217415) m -> (z, x, y) cm, as the 350Z; never hand-tune the eye (user 2026-12-13: +27/+32/+36 all wrong)
bp = s["blueprint"]
bp["seats"].update({"DriverSeat_GEN_VARIABLE": [eye[0], eye[1], round(eye[2] - 64, 1)], "PassengerSeat1_GEN_VARIABLE": [round(eye[0] + 3, 1), -eye[1], 0]})
bp["cockpit_camera"] = [round(v, 1) for v in eye]
mir = bp["components"]["RoomMirror_GEN_VARIABLE"]
d = [m_ - e_ for m_, e_ in zip(mir, eye)]; dl = math.sqrt(sum(x * x for x in d)); d = [x / dl for x in d]
r = [-1.0, 0.0, -0.05]; rl = math.sqrt(sum(x * x for x in r)); r = [x / rl for x in r]
n = [a - b for a, b in zip(r, d)]; nl = math.sqrt(sum(x * x for x in n)); X = [-x / nl for x in n]
bp["component_rotations"]["RoomMirror_GEN_VARIABLE"] = [round(math.degrees(math.asin(X[2])), 1), round(math.degrees(math.atan2(X[1], X[0])), 1), 0]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acmask import auto_mask
auto_mask(s, T)
json.dump(s, open(p, "w"), indent=1)
print("AC 111R cabin in; hub", hub, "eye", bp["cockpit_camera"], "needle pitch", pitch, "sockets", s["dashboard"]["sockets"])
