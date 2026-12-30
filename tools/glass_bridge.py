"""Black pillar panel lofted between two glass islands' facing edges (MW Diablo B-pillar: open slot between door glass and
quarter glass looked through the car to the ground; real Diablo SV: black B-pillar). Mirrored to both sides.
usage: python glass_bridge.py <meshes/Body.json> <out.json> <front_edge_x> <rear_edge_x> [--tol 3] [--inset 0.3]
  front_edge_x: x of the rear edge of the front island (door glass), rear_edge_x: x of the front edge of the rear island
out: {"positions", "normals"} two-sided -> ps_to_mt extra_tris (dark slot)"""
import json, sys
import numpy as np
from collections import Counter
a = sys.argv[1:]; opt = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
XF, XR, TOL, INS = float(a[2]), float(a[3]), opt("--tol", 3.0), opt("--inset", 0.3)
ZTOP = "--to-top" in a   # up to the taller glass top (350Z: the quarter glass front edge is short, the pillar runs to the roof)
T = np.array([p for s in json.load(open(a[0]))["slots"] if s["slot"] in ("Glass", "Window", "Windows") for p in s["positions"]], float).reshape(-1, 3, 3)
k = lambda p: tuple(np.round(p / 0.05).astype(int))
ec = Counter(tuple(sorted((k(t[i]), k(t[(i + 1) % 3])))) for t in T for i in range(3))
B = np.array(sorted({e for (x, y), n in ec.items() if n == 1 for e in (x, y)}), float) * 0.05
out = []
for sy in (1, -1):
    P = B[B[:, 1] * sy > 20]
    fe = P[np.abs(P[:, 0] - XF) < TOL]; re_ = P[np.abs(P[:, 0] - XR) < TOL]
    z0, z1 = min(fe[:, 2].min(), re_[:, 2].min()), (max if ZTOP else min)(fe[:, 2].max(), re_[:, 2].max())   # down to the lower glass edge (beltline; the body hides the rest)
    zs = np.linspace(z0, z1, 12)
    f_ = lambda Q: np.array([np.interp(zs, *zip(*sorted(zip(Q[:, 2], Q[:, c])))) for c in (0, 1)]).T
    F, R = f_(fe), f_(re_)
    F = np.c_[F, zs]; R = np.c_[R, zs]
    F[:, 1] -= sy * INS; R[:, 1] -= sy * INS   # just inside the glass skin
    for i in range(len(zs) - 1):
        q = [F[i], F[i + 1], R[i + 1], R[i]]
        for t3 in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            out.append([list(p) for p in t3]); out.append([list(t3[0]), list(t3[2]), list(t3[1])])
    print("side %+d: z %.1f..%.1f" % (sy, z0, z1))
P_, N_ = [], []
for q in out:
    q = np.array(q); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= (np.linalg.norm(n) or 1)
    P_ += q.round(4).tolist(); N_ += [n.round(4).tolist()] * 3
json.dump({"positions": P_, "normals": N_}, open(a[1], "w")); print("wrote %s (%d tris)" % (a[1], len(out)))
