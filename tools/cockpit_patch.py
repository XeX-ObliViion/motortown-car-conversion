"""Plug see-through holes in the cabin as seen from the seats (slits between headliner, pillars and glass: Clio,
2026-11-27). Blender BVH over Body/Door/mirror meshes; rays from both seat eyes on a 0.4 deg grid; a ray is a hole when
it meets no front-facing face and no glass (the game culls back faces). Holes are grouped into small chunks (<= 3 deg);
each chunk gets a flat dark plate facing the eye at the depth of the surfaces around it, 0.5 cm larger than the hole.
usage: python cockpit_patch.py <cars/spec.json> <out.json> [--lining] [--pmin -20] [--pmax 60] [--step 0.4] [--chunk 3]
       --lining: instead of plates (they read as black shards, Clio), a dark reversed copy of every culled panel face a
       hole ray meets first (997 A-pillar slits); one-sided, so invisible from outside
out.json: two-sided {"positions","normals"} (mesh frame) -> ps_to_mt extra_tris {file, slot (dark), uv}"""
import json, os, subprocess, sys, tempfile
BLENDER = os.environ.get("BLENDER", r"D:\SSD GANG\tools\blender-4.5.16-windows-x64\blender.exe")
BL = r'''
import json, sys, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def hull_idx(q):
    """monotone-chain convex hull (Blender's python has no scipy) -> CCW vertex indices"""
    o = sorted(range(len(q)), key=lambda i: (q[i][0], q[i][1]))
    cr = lambda a, b, c: (q[b][0] - q[a][0]) * (q[c][1] - q[a][1]) - (q[b][1] - q[a][1]) * (q[c][0] - q[a][0])
    lo, up = [], []
    for i in o:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], i) <= 0: lo.pop()
        lo.append(i)
    for i in reversed(o):
        while len(up) >= 2 and cr(up[-2], up[-1], i) <= 0: up.pop()
        up.append(i)
    h = lo[:-1] + up[:-1]
    if len(h) < 3: raise ValueError("degenerate")
    return h
assert len(hull_idx([(0, 0), (1, 0), (1, 1), (0, 1), (0.5, 0.5)])) == 4
a = sys.argv[sys.argv.index("--") + 1:]
job = json.load(open(a[0])); T = np.array(job["tris"]); G = job["glass"]
V = [tuple(p) for t in T for p in t]; F = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T))]
bvh = BVHTree.FromPolygons(V, F, epsilon=0.0)
NRM = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
def cast(o, d):
    """first visible hit (front face or glass), skipping culled back faces; (t, any_hit_t)"""
    o = Vector(o); D = Vector(d); travelled = 0.0; first = None
    for _ in range(40):
        loc, n, i, dist = bvh.ray_cast(o, D)
        if i is None: return None, first
        travelled += dist; first = first if first is not None else i
        if G[i] or np.dot(NRM[i], d) < 0: return travelled, first
        o = loc + D * 0.01; travelled += 0.01
    return None, first
out = []; LIN = set(); step = job["step"]; CH = job["chunk"]
for eye in job["eyes"]:
    E = np.array(eye); yaws = np.arange(-180, 180, step); pits = np.arange(job["pmin"], job["pmax"], step)
    H = np.zeros((len(yaws), len(pits)), bool); TT = np.full((len(yaws), len(pits)), np.nan)
    def dirv(y, p):
        y, p = math.radians(y), math.radians(p); return np.array([math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)])
    for i, y in enumerate(yaws):
        for j, p in enumerate(pits):
            t, f0 = cast(E, dirv(y, p))
            if t is None:
                H[i, j] = True
                if f0 is not None: LIN.add(f0)
            else: TT[i, j] = t
    n_h = int(H.sum()); plates = 0
    if job["lining"]:
        print("COCKPIT eye %s: %d hole rays, %d culled faces to line" % (eye, n_h, len(LIN))); continue
    # chunks: grid cells of CH degrees
    k = max(1, int(round(CH / step)))
    for ci in range(0, len(yaws), k):
        for cj in range(0, len(pits), k):
            sub = H[ci:ci + k, cj:cj + k]
            if not sub.any(): continue
            # ring: hit cells next to the chunk's holes (within 2 cells), wrapping in yaw
            hs = [(ci + x, cj + y) for x, y in zip(*np.nonzero(sub))]
            ring = set()
            for (x, y) in hs:
                for dx in (-2, -1, 0, 1, 2):
                    for dy in (-2, -1, 0, 1, 2):
                        xx, yy = (x + dx) % len(yaws), y + dy
                        if 0 <= yy < len(pits) and not H[xx, yy]: ring.add((xx, yy))
            if not ring: continue
            tr = np.array([TT[c] for c in ring]); depth = float(np.percentile(tr, 75))
            if depth > 250: continue
            dirs = np.array([dirv(yaws[x], pits[y]) for x, y in hs]); n = dirs.mean(0); n /= np.linalg.norm(n)
            c = E + n * depth
            # hole directions -> points on the plane through c facing the eye, plus a half-cell margin
            pts = []
            for (x, y) in hs:
                for ox in (-0.5, 0.5):
                    for oy in (-0.5, 0.5):
                        d = dirv(yaws[x] + ox * step * 1.6, pits[y] + oy * step * 1.6)
                        pts.append(E + d * (np.dot(c - E, n) / np.dot(d, n)))
            pts = np.array(pts); b1 = np.cross(n, [0, 0, 1.0]); b1 /= np.linalg.norm(b1) + 1e-9; b2 = np.cross(n, b1)
            q2 = np.c_[(pts - c) @ b1, (pts - c) @ b2]
            try: hull = q2[hull_idx(q2.tolist())]
            except Exception: continue
            hc = hull.mean(0); hull = hc + (hull - hc) * (1 + 0.5 / (np.linalg.norm(hull - hc, axis=1) + 1e-9))[:, None]
            P3 = [c + u * b1 + v * b2 for u, v in hull]; cc = c + hc[0] * b1 + hc[1] * b2
            for m in range(len(P3)):
                t3 = [cc, P3[m], P3[(m + 1) % len(P3)]]
                out.append([list(map(float, p)) for p in t3]); out.append([list(map(float, p)) for p in (t3[0], t3[2], t3[1])])
            plates += 1
    print("COCKPIT eye %s: %d hole rays -> %d plates" % (eye, n_h, plates))
if job["lining"]:
    # reversed copies 0.15 cm toward the cabin (the face's back side): dark lining that follows the panel exactly
    for i in sorted(LIN):
        t = T[i]; n = NRM[i] / (np.linalg.norm(NRM[i]) + 1e-12)
        q = [list(map(float, p - n * 0.15)) for p in t]; out.append([q[0], q[2], q[1]])
json.dump(out, open(a[1], "w"))
'''
if __name__ == "__main__":
    args = sys.argv[1:]; opt = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
    spec = json.load(open(args[0])); dst = args[1]; od = os.path.expanduser(spec["out_dir"])
    tris, glass = [], []
    for f in sorted(os.listdir(od)):
        if not (f.endswith(".json") and f.startswith(("Body", "Door", "SideMirror", "LeftSideMirror", "RightSideMirror"))): continue
        for s in json.load(open(os.path.join(od, f)))["slots"]:
            P = s["positions"]
            for i in range(0, len(P) - 2, 3): tris.append(P[i:i + 3]); glass.append(s["slot"] in ("Glass", "Window", "Windows"))
    e = spec["blueprint"]["cockpit_camera"]
    eyes = [[e[0], e[1], e[2]], [e[0], -e[1], e[2]]]
    td = tempfile.mkdtemp(); jp, sp, rp = (os.path.join(td, x) for x in ("j.json", "s.py", "r.json"))
    json.dump({"tris": tris, "glass": glass, "eyes": eyes, "step": opt("--step", 0.4), "chunk": opt("--chunk", 3.0),
               "lining": "--lining" in args, "pmin": opt("--pmin", -20.0), "pmax": opt("--pmax", 60.0)}, open(jp, "w"))
    open(sp, "w").write(BL)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", sp, "--", jp, rp], capture_output=True, text=True)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith("COCKPIT")) or (r.stdout[-1500:] + r.stderr[-1500:]))
    if not os.path.exists(rp): sys.exit(1)
    out = json.load(open(rp)); import numpy as np
    P, N = [], []
    for t in out:
        t = np.array(t); n = np.cross(t[1] - t[0], t[2] - t[0]); n /= np.linalg.norm(n) or 1
        P += t.round(4).tolist(); N += [n.round(4).tolist()] * 3
    json.dump({"positions": P, "normals": N}, open(dst, "w")); print("wrote %s (%d tris)" % (dst, len(out)))
