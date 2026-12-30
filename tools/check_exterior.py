"""Exterior fitment check: rays from cameras all around the car (Blender BVH, back faces culled like the game, glass
transparent) find
  A  cabin faces seen from OUTSIDE with no glass in front (shards / black triangles poking through the body);
  B  rays that enter through glass and pass only culled (single-sided) cabin/body faces = you see through the car
     (the game's yellow selection outline shows these as holes inside the windows, user 2026-11-26).
Fixes are written for ps_to_mt mesh option `fix_tris` (json {mesh: {drop: [key], double: [key]}}):
  A, nothing culled in front -> drop the cabin face (it pokes out); A behind a culled body face -> double that body face;
  B -> double the first culled face after the glass (its back side is what should be seen).
usage: python check_exterior.py <cars/spec.json> [--write cars/fix/<car>.json] [--res 360] [--views 12]
Exit report: counts per class + leftover pure holes (no face at all along a ray through the glass)."""
import json, os, re, subprocess, sys, tempfile

BLENDER = os.environ.get("BLENDER", r"D:\SSD GANG\tools\blender-4.5.16-windows-x64\blender.exe")
CABIN = re.compile(r"^Tex_AC|INTERIOR|SEAT|DASH|GAUGE|Gauges|CARPET|LEATHER|CEIL|HEADLIN|CABIN|STEER|NeedleGlow", re.I)

BL = r'''
import bpy, json, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
job = json.load(open(a[0]))
verts, polys, info, orig = [], [], [], []
for m in job["meshes"]:
    d = json.load(open(m["path"]))
    for si, sl in enumerate(d["slots"]):
        P = sl["positions"]
        for i in range(0, len(P) - 2, 3):
            o_ = m.get("off", [0, 0, 0]); b = len(verts)
            verts += [tuple(P[i + j][k] + o_[k] for k in range(3)) for j in range(3)]; polys.append((b, b + 1, b + 2))
            orig += [tuple(P[i + j]) for j in range(3)]   # fix keys in the mesh's own frame (wing meshes are offset)
            U_ = sl.get("uvs") or []
            dk_ = job.get("dark")
            seal = bool(dk_) and sl["slot"] == dk_["slot"] and len(U_) > i + 2 and all(
                abs(U_[i + j][0] - dk_["uv"][0]) < 1e-3 and abs(U_[i + j][1] - dk_["uv"][1]) < 1e-3 for j in range(3))
            info.append((m["name"], sl["slot"] if not seal else "__seal__", i // 3))
cls = {}
def kind(slot):
    if slot not in cls:
        cls[slot] = "glass" if slot in job["glass"] else ("cabin" if slot in job["cabin"] else "ext")   # __seal__: our dark seals/copies = ext
    return cls[slot]
bvh = BVHTree.FromPolygons(verts, polys, epsilon=0.0)
fn = []
for p in polys:
    v0, v1, v2 = (Vector(verts[k]) for k in p)
    n = (v1 - v0).cross(v2 - v0)
    fn.append(n.normalized() if n.length > 1e-12 else n)
# MT frame is left-handed (y right): the game culls faces whose OBJ winding is clockwise seen from the camera. Our JSON
# winding + right-handed cross product => "front" when dot(n, d) > 0 in this frame (checked on the 350Z roof, see
# job["sign"]).
sg = job["sign"]
# coincident reversed twins (two-sided faces, dark inner copies): BVH returns only one of two faces at the same spot
TW = {}
for i_, p_ in enumerate(polys):
    TW.setdefault(tuple(sorted(tuple(round(c, 2) for c in verts[k]) for k in p_)), []).append(i_)
cen = Vector(job["centre"]); R = job["dist"]
res_w, res_h = job["res"], int(job["res"] * 0.6); fov = math.radians(job["fov"]); t = math.tan(fov / 2)
A_drop, A_double, B_double = {}, {}, {}
SEALDROP = {}
holes = []
gaps = []
nviews = 0
SAMPLE = {}
def glass_behind(p, d):
    o_ = p + d * 0.01
    for _ in range(6):
        l_, n_, j_, dd = bvh.ray_cast(o_, d)
        if j_ is None or (l_ - p).length > 3.0: return False
        if kind(info[j_][1]) == "glass": return True
        o_ = l_ + d * 0.01
    return False
INS = {}
DARK = {}
_sv, _sp = [], []
for i_, p_ in enumerate(polys):
    if kind(info[i_][1]) in ("ext", "glass"):
        b_ = len(_sv); _sv += [verts[k] for k in p_]; _sp.append((b_, b_ + 1, b_ + 2))
SHELL = BVHTree.FromPolygons(_sv, _sp, epsilon=0.0) if _sp else None
NS = {}
def near_shell(i):
    # cabin face within 4 cm of the body/glass = the part right behind a seam (cowl, roof rail): recolour it black
    if i not in NS:
        c = sum((Vector(verts[k]) for k in polys[i]), Vector()) / 3
        l_, n_, j_, dd = SHELL.find_nearest(c) if SHELL else (None, None, None, 1e9)
        NS[i] = j_ is not None and dd < 4.0
    return NS[i]
def inside(i):
    # shell (body or glass) straight above the face centre or outboard of it (+-y) = the face is inside the car
    if i in INS: return INS[i]
    c = sum((Vector(verts[k]) for k in polys[i]), Vector()) / 3
    # inside = shell above AND shell outboard (a part poking out in front of the windscreen has fenders outboard but
    # nothing above it: it was taken for "inside", darkened and left as black spikes on the 997)
    r_ = True
    for dv in (Vector((0, 0, 1)), Vector((0, 1 if c.y >= 0 else -1, 0))):
        o_ = c + dv * 0.05; hit_ = False
        for _ in range(12):
            l_, n_, j_, _d = bvh.ray_cast(o_, dv)
            if j_ is None: break
            if kind(info[j_][1]) in ("ext", "glass"): hit_ = True; break
            o_ = l_ + dv * 0.01
        r_ = r_ and hit_
    INS[i] = r_; return r_
SAMPLE = {}
VIEWS = []
if job.get("view"):
    VIEWS = [job["view"]]
else:
    for el in job["elev"]:
        for k in range(job["views"]):
            yaw = 2 * math.pi * k / job["views"] + (0.5 * math.pi / job["views"] if el > 30 else 0)
            eye = cen + Vector((math.cos(yaw) * math.cos(math.radians(el)), math.sin(yaw) * math.cos(math.radians(el)), math.sin(math.radians(el)))) * R
            VIEWS.append([list(eye), list(cen)])
PIX = []
for ev in VIEWS:
    if True:
        eye = Vector(ev[0]); f = (Vector(ev[1]) - eye).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
        nviews += 1
        for py in range(res_h):
            for px in range(res_w):
                d = (f + r * ((px + 0.5 - res_w / 2) / (res_w / 2) * t) + u * ((res_h / 2 - py - 0.5) / (res_w / 2) * t)).normalized()
                o = eye.copy(); glass = 0; culled_ext = None; culled_after_glass = None; n_hits = 0; seen = False; pc = 0
                while n_hits < 40:
                    loc, nrm, idx, dist = bvh.ray_cast(o, d)
                    if idx is None or loc.z < -8: break   # ground (the floor lining sits just under z 0)
                    n_hits += 1
                    front = sg * fn[idx].dot(d) > 0
                    if not front:
                        for j_ in TW.get(tuple(sorted(tuple(round(c, 2) for c in verts[k]) for k in polys[idx])), ()):
                            if j_ != idx and sg * fn[j_].dot(d) > 0:
                                idx = j_; front = True; break
                    kd = kind(info[idx][1])
                    if kd == "glass":
                        glass += 1
                    elif front:
                        seen = True; pc = 1 if glass == 0 else 2
                        if glass == 0 and info[idx][1] == "__seal__":
                            # our dark copy seen from outside with body skin right behind it = it sits OUTSIDE the skin (lining
                            # copy past a crease, ribbon over the paint: black streak on the Diablo door shut line) -> drop it
                            l2, n2, j2, dd2 = bvh.ray_cast(loc + d * 0.01, d, 1.5)
                            if j2 is not None and kind(info[j2][1]) == "ext" and info[j2][1] != "__seal__":
                                SEALDROP[idx] = SEALDROP.get(idx, 0) + 1; pc = 5
                        twin_ext = None
                        if kd == "cabin":
                            for j_ in TW.get(tuple(sorted(tuple(round(c, 2) for c in verts[k]) for k in polys[idx])), ()):
                                if kind(info[j_][1]) == "ext": twin_ext = j_; break
                        if kd == "cabin" and glass == 0 and twin_ext is not None:
                            # our dark inner copy of a body face seen from outside: the body face is inverted -> two-sided paint
                            A_double[twin_ext] = A_double.get(twin_ext, 0) + 1; pc = 5
                        elif kd == "cabin" and glass == 0:
                            if culled_ext is not None:
                                A_double[culled_ext] = A_double.get(culled_ext, 0) + 1
                            elif glass_behind(loc, d) or not inside(idx):
                                # in front of the glass (glass right behind it) or outside the shell: it pokes out
                                A_drop[idx] = A_drop.get(idx, 0) + 1; pc = 4
                                if idx not in SAMPLE: SAMPLE[idx] = [list(eye), list(d)]
                            elif inside(idx):
                                # cabin face inside the shell seen through a gap (window seam / body slit): seal the gap,
                                # never drop the cabin part (seats were flagged through roof-rail gaps on the 997)
                                gaps.append([round(c, 1) for c in loc] + [round(c, 3) for c in d]); pc = 6
                                if near_shell(idx): DARK[idx] = DARK.get(idx, 0) + 1
                            else:
                                A_drop[idx] = A_drop.get(idx, 0) + 1; pc = 4
                                if idx not in SAMPLE: SAMPLE[idx] = [list(eye), list(d)]
                        break
                    else:
                        if glass == 0 and culled_ext is None and kd == "ext":
                            culled_ext = idx
                        if glass > 0 and culled_after_glass is None:
                            culled_after_glass = idx
                    o = loc + d * 0.01
                if job.get("view"):
                    pass
                if seen or n_hits >= 40:
                    if job.get("view"): PIX.append(pc)
                    continue
                # left the car without a visible face
                if glass > 0 and culled_after_glass is not None:
                    B_double[culled_after_glass] = B_double.get(culled_after_glass, 0) + 1; pc = 7
                elif glass == 0 and culled_ext is not None and d.dot(Vector((0, 0, 70)) - o) > 0:
                    # into the body through an opening without glass, only back faces behind it (Diablo B-pillar slot)
                    B_double[culled_ext] = B_double.get(culled_ext, 0) + 1; pc = 7
                elif glass == 1 and d.dot(Vector((0, 0, 70)) - o) <= 0:
                    pc = 8   # grazing ray leaving through the glass top edge at the roof silhouette: sky either way, not a hole
                elif glass == 1:
                    holes.append([round(c, 1) for c in o] + [round(c, 3) for c in d] + [round(c, 1) for c in eye] + [n_hits]); pc = 3
                elif glass >= 2:
                    pc = 8
                if job.get("view"): PIX.append(pc)
def key(i):
    p = polys[i]; return [c for v in sorted(tuple(round(c, 3) for c in orig[k]) for k in p) for c in v]
out = {"views": nviews, "A_drop": [[info[i][0], info[i][1], c, key(i), i] for i, c in A_drop.items()],
       "A_double": [[info[i][0], info[i][1], c, key(i)] for i, c in A_double.items()],
       "sealdrop": [[info[i][0], "__seal__", c, key(i)] for i, c in SEALDROP.items()],
       "B_double": [[info[i][0], info[i][1], c, key(i)] for i, c in B_double.items()],
       "darken": [[info[i][0], info[i][1], c, key(i)] for i, c in DARK.items()], "holes": holes[:4000], "gaps": gaps[:20000], "pix": PIX, "wh": [res_w, res_h], "sample": {str(i): SAMPLE[i] for i in A_drop}}
json.dump(out, open(a[1], "w"))
print("EXT views %d A_drop %d A_double %d B_double %d holes %d gap_rays %d sealout %d" % (nviews, len(A_drop), len(A_double), len(B_double), len(holes), len(gaps), len(SEALDROP)))
'''

if __name__ == "__main__":
    args = sys.argv[1:]
    opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
    spec = json.load(open(args[0]))
    od = os.path.expanduser(spec["out_dir"])
    names = [f[:-5] for f in sorted(os.listdir(od)) if f.endswith(".json") and (
        f.startswith(("Body", "Door", "Hood", "Trunk", "SideMirror", "LeftSideMirror", "RightSideMirror"))
        or (f.startswith("Aero_") and ("KIT00" in f or "_STOCK" in f)))]
    wsock = next((x["loc"] for x in spec.get("sockets", {}).get("Body", []) if x["name"] == "RearWing"), [0, 0, 0])
    meshes = [{"name": n, "path": os.path.join(od, n + ".json"), "off": wsock if n.startswith("Aero_RearWing") else [0, 0, 0]} for n in names]
    slots = set()
    for m in meshes:
        for s in json.load(open(m["path"]))["slots"]:
            slots.add(s["slot"])
    glass = sorted(s for s in slots if s in ("Glass", "Window", "Windows", "LampGlass") or "GLASS" in s.upper() and not s.startswith("Tex_AC"))
    cabin = sorted(s for s in slots if CABIN.search(s) and s not in glass)
    for s in spec.get("exterior_check", {}).get("cabin_extra", []):
        cabin.append(s)
    cabin = sorted(set(cabin) - set(spec.get("exterior_check", {}).get("not_cabin", [])))
    print("glass:", glass); print("cabin:", cabin)
    import numpy as np
    sl_ = [s_ for s_ in json.load(open(meshes[0]["path"]))["slots"] if s_["positions"]]
    pt_ = [s_ for s_ in sl_ if s_["slot"] == "Paint"] or [s_ for s_ in sl_ if s_["slot"] not in glass and s_["slot"] not in cabin]   # cop cars: livery skin, no Paint
    B_ = np.concatenate([np.array(s_["positions"], float).reshape(-1, 3, 3) for s_ in pt_])
    top = B_[B_[:, :, 2].mean(1) > B_[:, :, 2].max() - 6]
    cz = np.cross(top[:, 1] - top[:, 0], top[:, 2] - top[:, 0])[:, 2]
    sign = -1.0 if (cz > 0).sum() > (cz < 0).sum() else 1.0   # roof winding outward-up -> front when dot(n, d) < 0
    print("cull sign", sign, "(roof faces up/down %d/%d)" % ((cz > 0).sum(), (cz < 0).sum()))
    res = int(opt("--res", 300)); views = int(opt("--views", 12))
    job = {"meshes": meshes, "glass": glass, "cabin": cabin, "centre": [0, 0, 60], "dist": float(opt("--dist", 420)),
           "fov": 62, "res": res, "views": views, "elev": [8, 25, 50], "sign": float(opt("--sign", sign))}
    job["dark"] = spec.get("exterior_check", {}).get("dark")
    if opt("--view"):
        e_, t_ = opt("--view").split(":")
        job["view"] = [[float(x) for x in e_.split(",")], [float(x) for x in t_.split(",")]]; job["fov"] = float(opt("--fov", 50))
    td = tempfile.mkdtemp(); jp, sp, rp = (os.path.join(td, n) for n in ("job.json", "s.py", "r.json"))
    json.dump(job, open(jp, "w")); open(sp, "w").write(BL)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", sp, "--", jp, rp], capture_output=True, text=True)
    line = [l for l in r.stdout.splitlines() if l.startswith("EXT")]
    print(line[0] if line else r.stdout[-3000:] + r.stderr[-3000:])
    R = json.load(open(rp))
    if opt("--raw"): json.dump(R, open(opt("--raw"), "w"))
    if opt("--png"):
        from PIL import Image
        # 0 sky, 1 body, 2 cabin through glass, 3 PURE HOLE red, 4 poke-out yellow, 5 inverted body orange,
        # 6 cabin through a seam cyan, 7 culled back through glass blue, 8 out through 2 windows (legit) light grey
        pal = [(255, 255, 255), (150, 150, 150), (60, 70, 70), (255, 0, 0), (255, 220, 0), (255, 120, 0), (0, 220, 255), (0, 60, 255), (215, 225, 230)]
        w_, h_ = R["wh"]; im = Image.new("RGB", (w_, h_)); im.putdata([pal[c] for c in R["pix"]]); im.save(opt("--png"))
        from collections import Counter
        print("pixels:", dict(Counter(R["pix"])))
    MIN = int(opt("--min", 2))   # pixel hits before a face counts (single-pixel grazes are noise)
    fix = {}
    if opt("--write") and os.path.exists(opt("--write")):
        fix = json.load(open(opt("--write")))
    def put(mesh, what, k):
        lst = fix.setdefault(mesh, {}).setdefault(what, [])
        if k not in lst: lst.append(k)
    from collections import Counter
    def outward(k):
        v = np.array(k, float).reshape(3, 3); c = v.mean(0); n = np.cross(v[1] - v[0], v[2] - v[0])
        # front side (sign convention as the roof): n*(-sign) points to the viewer
        return float(np.dot(-sign * n, c - np.array([c[0] * 0.5, 0, 55]))) > 0
    summ = Counter()
    for cls_, what in (("A_drop", "drop"), ("A_double", "double"), ("B_double", "double"), ("darken", "darken")):
        for mesh, slot, c, k, *_ in R[cls_]:
            if c >= MIN:
                # body faces seen from INSIDE through the glass get a dark reversed copy (inner skin), not paint
                # inverted body face (culled from outside): original -> dark (cabin side), reversed copy keeps the paint
                w_ = "skin" if cls_ == "B_double" and slot not in cabin else ("flip" if cls_ == "A_double" else what)
                put(mesh, w_, [slot] + list(k)); summ[(cls_ + ("/skin" if w_ == "skin" else ""), slot)] += 1
    dk = spec.get("exterior_check", {}).get("dark") or next(({"slot": s_, "uv": [0.5, 0.5]} for s_ in sorted(slots) if re.match(r"Tex_AC.*_(BLACK|PDARK)$", s_)), None)
    for mesh, slot, c, k in R.get("sealdrop", []):
        if c >= MIN and dk: put(mesh, "drop", [dk["slot"]] + list(k)); summ[("sealdrop", dk["slot"])] += 1
    fix["_dark"] = dk
    if not dk: print("  WARNING: no dark slot for inner-skin copies: set spec exterior_check.dark {slot, uv}")
    print("  gap rays (cabin seen through seams, need sealing): %d" % len(R.get("gaps", [])))
    for (c_, s_), n in sorted(summ.items()):
        print("  %-9s %-28s %d faces" % (c_, s_, n))
    if R["holes"]:
        import numpy as np
        H = np.array(R["holes"]); print("  pure holes (ray through one glass, nothing behind): %d, e.g. %s" % (len(H), H[:: max(1, len(H) // 6)][:6].tolist()))
    if opt("--write"):
        os.makedirs(os.path.dirname(opt("--write")), exist_ok=True)
        json.dump(fix, open(opt("--write"), "w"))
        print("wrote", opt("--write"))
