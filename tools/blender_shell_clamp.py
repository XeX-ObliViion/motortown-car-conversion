"""Fit a swapped-in cabin inside the source shell WITHOUT deleting triangles (deleting left saw-tooth black teeth and
see-through gaps around the windows on every MW car, user 2026-11-26). Blender BVH on the shell (body + glass +
kit parts): every cabin vertex that is outside the shell (no shell above it, or none outboard of it) or closer than
`margin` to it is moved to the nearest shell point, `margin` cm inside (along the shell's inward side).
usage: python blender_shell_clamp.py <cars/spec.json> <out_moves.json> [--margin 0.6] [--prefix Tex_AC]
out: {"<mesh>": [[slot, x, y, z, nx, ny, nz], ...]} -> ps_to_mt option vertex_moves (exact vertex match, 3 dp)"""
import json, os, re, subprocess, sys, tempfile

BLENDER = os.environ.get("BLENDER", r"D:\SSD GANG\tools\blender-4.5.16-windows-x64\blender.exe")
BL = r'''
import json, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
job = json.load(open(a[0]))
V, F = [], []
for t in job["shell"]:
    b = len(V); V += [tuple(p) for p in t]; F.append((b, b + 1, b + 2))
bvh = BVHTree.FromPolygons(V, F, epsilon=0.0)
cen = Vector(job["centre"]); m = job["margin"]
def hits(o, d):
    loc, n, i, dist = bvh.ray_cast(o, d)
    return i is not None
# 1) outward normal of every shell face: front = sgn * winding cross (sgn from the roof); a face whose front ray hits the
#    far side of the car (> 30 cm) is inverted (front faces into the car) -> its outward normal is the reverse
rz = job["roof_z"]
cz = [((Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]]))).z for f in F
      if (V[f[0]][2] + V[f[1]][2] + V[f[2]][2]) / 3 > rz - 6]
sgn = 1.0 if sum(1 for c in cz if c > 0) >= sum(1 for c in cz if c < 0) else -1.0
def inward(c, n):
    # 7 rays in a 35 deg cone around the front normal: inverted only if >= 5 hit the far side (> 30 cm); one ray hit a
    # rear wing above the Viper's rear-glass corner and flipped a correct face
    t = n.orthogonal().normalized(); b = n.cross(t)
    dirs = [n] + [(n + (t * math.cos(k * math.pi / 3) + b * math.sin(k * math.pi / 3)) * 0.7).normalized() for k in range(6)]
    h = 0
    for d in dirs:
        loc, nn, i, dist = bvh.ray_cast(c + n * 0.05, d)
        if i is not None and dist > 30.0: h += 1
    return h >= 5
import math
OUT = []
for f in F:
    v0, v1, v2 = (Vector(V[k]) for k in f); n = (v1 - v0).cross(v2 - v0)
    if n.length < 1e-9: OUT.append(Vector((0, 0, 0))); continue
    n = n.normalized() * sgn; c = (v0 + v1 + v2) / 3
    OUT.append(-n if inward(c, n) else n)
# 2) cabin vertices: signed distance to the nearest shell face along its OUTWARD normal (the two-ray up/side test alone
#    missed a Viper trim face sitting just outside the rear glass under the wing)
out = {}
moved = 0
for mesh, verts in job["cabin"].items():
    res = []
    for slot, p in verts:
        v = Vector(p)
        side = Vector((0, 1 if v.y >= 0 else -1, 0))
        rays_out = not hits(v + Vector((0, 0, 0.05)), Vector((0, 0, 1))) or not hits(v + side * 0.05, side)
        loc, n, i, dist = bvh.find_nearest(v)
        if loc is None: continue
        on = OUT[i]
        if on.length < 0.5: continue
        depth = -(v - loc).dot(on)                         # > 0: inside the shell by that much
        if dist > 4.0: continue   # far from any shell face: inner MW panels (firewall) pulled the 997 footwell 30-40 cm
        if depth < m or (rays_out and depth < 3.0):
            w = loc - on * m
            res.append([slot] + [round(c, 3) for c in p] + [round(c, 4) for c in w]); moved += 1
    out[mesh] = res
# 3) inverted body/door faces for the lining (keys in the mesh frame)
SH = job["shell_faces"]
inv = {}
for mesh, slot, tri in SH:
    v = [Vector(q) for q in tri]; n = (v[1] - v[0]).cross(v[2] - v[0])
    if n.length < 1e-9: continue
    n = n.normalized() * sgn; c = (v[0] + v[1] + v[2]) / 3
    if inward(c, n):
        inv.setdefault(mesh, []).append([slot] + [round(x, 3) for q in tri for x in q])
out["_orient_inverted"] = inv; out["_sgn"] = sgn
json.dump(out, open(a[1], "w"))
print("CLAMP moved %d vertices, %d inverted shell faces" % (moved, sum(len(x) for x in inv.values())))
'''

if __name__ == "__main__":
    args = sys.argv[1:]
    opt = lambda k, d: args[args.index(k) + 1] if k in args else d
    spec = json.load(open(args[0])); dst = args[1]
    od = os.path.expanduser(spec["out_dir"]); prefix = opt("--prefix", "Tex_AC")
    ws = next((x["loc"] for x in spec.get("sockets", {}).get("Body", []) if x["name"] == "RearWing"), [0, 0, 0])
    shell, cabin, shell_faces = [], {}, []
    for f in sorted(os.listdir(od)):
        if not f.endswith(".json"): continue
        n = f[:-5]
        if not (n.startswith(("Body", "Door", "Hood", "Trunk")) or (n.startswith("Aero_") and ("KIT00" in n or "_STOCK" in n))):
            continue
        off = ws if n.startswith("Aero_RearWing") else [0, 0, 0]
        for s in json.load(open(os.path.join(od, f)))["slots"]:
            P = s["positions"]
            if s["slot"].startswith(prefix):
                if n == "Body":
                    seen = set()
                    for p in P:
                        k = (s["slot"],) + tuple(round(c, 3) for c in p)
                        if k not in seen: seen.add(k); cabin.setdefault(n, []).append([s["slot"], p])
            else:
                shell += [[[P[i + j][k] + off[k] for k in range(3)] for j in range(3)] for i in range(0, len(P) - 2, 3)]
                if (n == "Body" or n.startswith("Door")) and s["slot"] not in ("Glass", "Window", "Windows", "Mirror"):
                    shell_faces += [[n, s["slot"], P[i:i + 3]] for i in range(0, len(P) - 2, 3)]
    seal = opt("--seal", None)
    if seal:   # clamp a seal ribbon file (glass_frit --seal --flat) into the shell instead of the cabin: no black teeth
        sd = json.load(open(seal)); seen = set(); cabin = {"__seal": []}
        for p in sd["positions"]:
            k = tuple(round(c, 3) for c in p)
            if k not in seen: seen.add(k); cabin["__seal"].append(["seal", p])
    td = tempfile.mkdtemp(); jp, sp, rp = (os.path.join(td, x) for x in ("j.json", "s.py", "r.json"))
    rz = max(max(p[2] for p in t) for t in shell) if shell else 120
    json.dump({"shell": shell, "cabin": cabin, "margin": float(opt("--margin", 0.6)), "centre": [0, 0, 70],
               "shell_faces": shell_faces, "roof_z": rz}, open(jp, "w"))
    open(sp, "w").write(BL)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", sp, "--", jp, rp], capture_output=True, text=True)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith("CLAMP")) or r.stdout[-2000:] + r.stderr[-2000:])
    os.replace(rp, dst) if os.path.exists(rp) else None
    if seal and os.path.exists(dst):
        mv = {tuple(r[1:4]): r[4:7] for r in json.load(open(dst)).get("__seal", [])}
        P = [mv.get(tuple(round(c, 3) for c in p), p) for p in sd["positions"]]
        N = []
        for i in range(0, len(P), 3):
            a, b, c = P[i:i + 3]; u = [b[k] - a[k] for k in range(3)]; v = [c[k] - a[k] for k in range(3)]
            n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; l = sum(x * x for x in n) ** 0.5 or 1
            N += [[x / l for x in n]] * 3
        json.dump({"positions": P, "normals": N}, open(seal, "w")); print("SEAL clamped %d of %d points" % (len(mv), len(seen)))
