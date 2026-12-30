"""Black frit band on the inside of the windscreen / rear glass with a SMOOTH inner border (real cars: ceramic band
on the glass edge). The glass is subdivided to <= `step` cm triangles, every vertex gets its distance to the glass
island's open edge, and each small triangle is clipped to the region d < width (linear iso-line) -> a clean band
instead of the spiky Blender inset (black spikes at the 997 windscreen base, user 2026-11-26).
usage: python glass_frit.py <meshes/Body.json> <out.json> [width=8] [--side-max 0.5] [--step 2.5] [--depth 0.5] [--back-side]
       --back-side: side glass islands in this mesh (quarter windows; door glass lives in the door meshes) get a full
       dark backing (spec exterior_check.back_side_glass, MW 350Z)
       --seal: instead of the frit, a smooth black ribbon `width` cm wide grown out of every glass edge in the glass plane
out.json: {"positions", "normals"} two-sided -> ps_to_mt extra_tris {file, slot (dark), uv}"""
import json, sys
import numpy as np
from scipy.spatial import cKDTree

args = sys.argv[1:]
opt = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
src, dst = args[0], args[1]
W = float(args[2]) if len(args) > 2 and not args[2].startswith("--") else 8.0
STEP, DEPTH, SIDE = opt("--step", 2.5), opt("--depth", 0.5), opt("--side-max", 0.5)
XMAX = opt("--back-xmax", 1e9); XMIN = opt("--back-xmin", -1e9)
GL = opt("--glass", "Glass,Window,Windows").split(",")

T = np.array([p for s in json.load(open(src))["slots"] if s["slot"] in GL for p in s["positions"]], float).reshape(-1, 3, 3)
# weld + islands + open edges
key = lambda p: tuple(np.round(p / 0.05).astype(int))
vid, V = {}, []
F = np.zeros((len(T), 3), int)
for i, t in enumerate(T):
    for j in range(3):
        k = key(t[j])
        if k not in vid: vid[k] = len(V); V.append(t[j])
        F[i, j] = vid[k]
V = np.array(V)
from collections import defaultdict
ecount = defaultdict(list)
for i, f in enumerate(F):
    for a, b in ((0, 1), (1, 2), (2, 0)):
        ecount[tuple(sorted((f[a], f[b])))].append(i)
parent = list(range(len(F)))
def find(x):
    while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
    return x
for e, fs in ecount.items():
    for g in fs[1:]: parent[find(g)] = find(fs[0])
isl = defaultdict(list)
for i in range(len(F)): isl[find(i)].append(i)
cen = np.array([0, 0, 70.0])
out = []
SEAL = "--seal" in args
def loops_of(bed):
    adj = defaultdict(list)
    for a, b in bed: adj[a].append(b); adj[b].append(a)
    seen, loops = set(), []
    for a, b in bed:
        if (a, b) in seen or (b, a) in seen: continue
        loop = [a, b]; seen.add((a, b))
        while True:
            nx = [c for c in adj[loop[-1]] if (loop[-1], c) not in seen and (c, loop[-1]) not in seen]
            if not nx: break
            seen.add((loop[-1], nx[0])); loop.append(nx[0])
            if nx[0] == loop[0]: break
        loops.append(loop)
    return loops
def seal_island(tri, bed):
    # smooth ribbon grown OUT of the glass edge in the glass plane: the black rubber surround (closes glass/frame seams);
    # resampled every 1 cm with smoothed outward directions = no spikes at irregular glass corners
    cent = tri.reshape(-1, 3); tn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); tc = tri.mean(1)
    kd_t = cKDTree(tc)
    for loop in loops_of(bed):
        P = V[loop]
        if len(P) < 3: continue
        closed = loop[0] == loop[-1]
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)])
        if L[-1] < 2: continue
        sm = np.linspace(0, L[-1], max(4, int(L[-1] / 1.0)))
        Q = np.array([np.interp(sm, L, P[:, k]) for k in range(3)]).T
        T_ = np.gradient(Q, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9
        N_ = tn[kd_t.query(Q)[1]]; N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-9
        O = np.cross(T_, N_); O /= np.linalg.norm(O, axis=1)[:, None] + 1e-9
        # away from the glass: the side whose test point is farther from the glass triangle centres
        dp = kd_t.query(Q + O * 1.0)[0]; dm = kd_t.query(Q - O * 1.0)[0]
        O = np.where((dp >= dm)[:, None], O, -O)
        for _ in range(4):   # smooth the directions along the loop
            O = (np.roll(O, 1, 0) + 2 * O + np.roll(O, -1, 0)) if closed else np.concatenate([O[:1], (O[:-2] + 2 * O[1:-1] + O[2:]), O[-1:]])
            O /= np.linalg.norm(O, axis=1)[:, None] + 1e-9
        # from 1 cm inside the glass edge (overlaps the frit: no slit between them) to W outside, 0.25 cm behind the glass
        Nin = N_ * np.where((np.einsum("ij,ij->i", N_, cen - Q) >= 0), 1.0, -1.0)[:, None]
        # outer edge angled ~40 deg inward: tucks under the frame instead of poking out where the body curves away from
        # the glass plane (black tooth at the Viper rear-glass corner)
        # flush in the glass plane for the first FL cm (closes the glass/body slit, 997 rear glass), then tucked inward
        FL = W if "--flat" in args else min(1.2, W)   # --flat: whole ribbon in the glass plane (fix_exterior clamps it into the shell)
        Q0 = Q - O * 1.0 + Nin * 0.25; M_ = Q + O * FL + Nin * 0.25; R_ = M_ + O * (W - FL) + Nin * (0.85 * (W - FL))
        for A_, B_ in (((Q0, M_), (M_, R_)) if FL < W else ((Q0, M_),)):
            for i in range(len(Q) - 1):
                q = [A_[i], A_[i + 1], B_[i + 1], B_[i]]
                for t3 in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    out.append(list(t3)); out.append([t3[0], t3[2], t3[1]])
if "--back-side" in args:
    # per triangle (the Z33 quarter glass is welded to the hatch glass island): every side-facing glass triangle
    sel, VN = [], np.zeros_like(V)
    for f in F:
        t = V[f]; nrm = np.cross(t[1] - t[0], t[2] - t[0]); ln = np.linalg.norm(nrm)
        if ln < 1e-9 or (abs(nrm[1]) / ln <= SIDE and XMAX > 1e8): continue   # with --back-xmax: the whole curved quarter glass
        if not XMIN <= t.mean(0)[0] <= XMAX: continue   # --back-xmax: only glass behind the doors (Diablo quarter windows: door glass shares the Body)
        nrm /= ln
        if np.dot(nrm, cen - t.mean(0)) < 0: nrm = -nrm
        sel.append(f); VN[f] += nrm
    VN /= np.linalg.norm(VN, axis=1)[:, None] + 1e-9   # shared vertex normals: per-triangle offsets cracked on the curved Diablo quarter glass
    for f in sel:
        q = [V[k] + VN[k] * DEPTH for k in f]; out.append(q); out.append([q[0], q[2], q[1]])
def cabin_glass(tri):
    """small glass inboard of the windows = AC dial / clock covers: no seal or frit (the dark ribbon covered the dials,
    2026-11-27: Supra/997/Cayman/M3/993/FC/cops black dials). Window glass is >= 40 cm across or sits at |y| >= 50; < 25 cm across up to |y| 60 (993 outer fuel dial at y -51.8)."""
    p = tri.reshape(-1, 3); dg, ay = np.linalg.norm(p.max(0) - p.min(0)), abs(p.mean(0)[1])
    return (dg < 40 and ay < 50) or (dg < 25 and ay < 60)
assert cabin_glass(np.array([[[40, -30, 70], [40, -10, 70], [40, -20, 80]]], float))
assert cabin_glass(np.array([[[44, -55, 70], [44, -48, 70], [44, -51, 76]]], float))
assert not cabin_glass(np.array([[[-20, 70, 90], [-20, 71, 110], [10, 71, 100]]], float))
for fs in isl.values():
    tri = V[F[fs]]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area_n = n.sum(0)
    if np.linalg.norm(area_n) < 1e-6 or cabin_glass(tri): continue
    if SEAL:
        bed_ = [e for e, g in ecount.items() if len(g) == 1 and find(g[0]) == find(fs[0])]
        if bed_: seal_island(tri, bed_)
        continue
    if abs(area_n[1]) / np.linalg.norm(area_n) > SIDE:
        continue   # side islands: no frit (backing, if wanted, is done per triangle above)
    bed = [e for e, g in ecount.items() if len(g) == 1 and find(g[0]) == find(fs[0])]
    if not bed: continue
    # boundary sampled every 0.5 cm
    pts = []
    for a, b in bed:
        L = np.linalg.norm(V[b] - V[a]); k = max(1, int(L / 0.5))
        pts += [V[a] + (V[b] - V[a]) * (s / k) for s in range(k + 1)]
    kd = cKDTree(np.array(pts))
    # subdivide
    work = list(tri)
    fine = []
    while work:
        t = work.pop()
        L = max(np.linalg.norm(t[0] - t[1]), np.linalg.norm(t[1] - t[2]), np.linalg.norm(t[2] - t[0]))
        if L <= STEP: fine.append(t); continue
        m01, m12, m20 = (t[0] + t[1]) / 2, (t[1] + t[2]) / 2, (t[2] + t[0]) / 2
        work += [np.array([t[0], m01, m20]), np.array([m01, t[1], m12]), np.array([m20, m12, t[2]]), np.array([m01, m12, m20])]
    fine = np.array(fine)
    d = kd.query(fine.reshape(-1, 3))[0].reshape(-1, 3)
    for t, dv in zip(fine, d):
        if dv.min() >= W: continue
        # clip polygon to d < W
        poly = []
        for j in range(3):
            a, b, da, db = t[j], t[(j + 1) % 3], dv[j], dv[(j + 1) % 3]
            if da < W: poly.append(a)
            if (da < W) != (db < W):
                s = (W - da) / (db - da); poly.append(a + (b - a) * s)
        if len(poly) < 3: continue
        nrm = np.cross(t[1] - t[0], t[2] - t[0]); ln = np.linalg.norm(nrm)
        if ln < 1e-9: continue
        nrm /= ln
        if np.dot(nrm, cen - t.mean(0)) < 0: nrm = -nrm       # behind the glass = toward the car centre
        poly = [p + nrm * DEPTH for p in poly]
        for i in range(1, len(poly) - 1):
            q = [poly[0], poly[i], poly[i + 1]]
            out.append(q); out.append([q[0], q[2], q[1]])
P, N = [], []
for q in out:
    q = np.array(q); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= (np.linalg.norm(n) or 1)
    P += q.round(4).tolist(); N += [n.round(4).tolist()] * 3
json.dump({"positions": P, "normals": N}, open(dst, "w"))
print("wrote %s (%d tris, band %.1f cm)" % (dst, len(out), W))
