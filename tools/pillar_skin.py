"""Smooth body-colour B-pillar skin: one continuous surface fitted over the outermost existing pillar faces
(cubic y(x,z) least-squares fit of the upper envelope, so no plates/kinks), bounded by straight front/rear edge lines and a z range,
pushed --lift cm outboard, analytic smooth normals. Mirrored to both sides (built on +y, MT frame).
usage: python pillar_skin.py <meshes/Body.json> <out.json> --front x0,z0,x1,z1 --rear x0,z0,x1,z1 --z z0,z1
       [--slots Paint,Bottom] [--lift 0.12] [--nx 12] [--nz 30] [--exclude-paint-file old_skin.json]
  front/rear: the edge line through two (x,z) points (front = door side, larger x)
out: {"positions","normals"} -> ps_to_mt extra_tris (slot Paint)"""
import json, sys
import numpy as np

a = sys.argv[1:]
opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
line = lambda s: (lambda v: (lambda z: v[0] + (z - v[1]) * (v[2] - v[0]) / (v[3] - v[1])))([float(t) for t in s.split(",")])
XF, XR = line(opt("--front")), line(opt("--rear"))
Z0, Z1 = map(float, opt("--z").split(","))
LIFT, NX, NZ = float(opt("--lift", 0.12)), int(opt("--nx", 12)), int(opt("--nz", 30))
SLOTS = opt("--slots", "Paint,Bottom").split(",")   # exterior skin slots only (cabin faces would drag the fit inward)
excl = set()
if opt("--exclude-paint-file"):
    E = np.array(json.load(open(opt("--exclude-paint-file")))["positions"]).reshape(-1, 3, 3).mean(1)
    excl = {tuple(np.round(c, 1)) for c in E}

T = []
for s in json.load(open(a[0]))["slots"]:
    if s["slot"] not in SLOTS:
        continue
    P = np.array(s["positions"], float).reshape(-1, 3, 3)
    T.append(P)
T = np.concatenate(T)
T = T[[tuple(np.round(c, 1)) not in excl and tuple(np.round(c * [1, -1, 1], 1)) not in excl for c in T.mean(1)]]
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12

def surface(sy):
    """outermost outward-facing samples inside the region -> quadratic fit y(x,z)"""
    S = T * [1, sy, 1]; ns = n * [1, sy, 1]
    c = S.mean(1)
    m = (ns[:, 1] > 0.5) & (c[:, 2] > Z0 - 2) & (c[:, 2] < Z1 + 2) & (c[:, 1] > 40)
    m &= (c[:, 0] < XF(c[:, 2]) + 1.5) & (c[:, 0] > XR(c[:, 2]) - 1.5)
    # dense samples over each face (~1 cm), not just its vertices: the MW pillar is a few big triangles
    W = np.array([(i / 12, j / 12) for i in range(13) for j in range(13 - i)])
    pts = np.concatenate([t[0] + W[:, :1] * (t[1] - t[0]) + W[:, 1:] * (t[2] - t[0]) for t in S[m]])
    pts = pts[(pts[:, 2] >= Z0 - 1) & (pts[:, 2] <= Z1 + 1) & (pts[:, 0] <= XF(pts[:, 2]) + 1) & (pts[:, 0] >= XR(pts[:, 2]) - 1)]
    # keep only the outermost sample per 1 cm (x,z) cell: the skin must cover everything below it
    cell = {}
    for p in pts:
        k = (round(p[0]), round(p[2]))
        if k not in cell or p[1] > cell[k][1]:
            cell[k] = p
    Q = np.array(list(cell.values()))
    A = lambda x, z: np.c_[np.ones_like(x), x, z, x * x, x * z, z * z, x ** 3, x * x * z, x * z * z, z ** 3]
    keep = np.ones(len(Q), bool)
    for _ in range(6):   # upper envelope: drop samples well below the fit (inner panels), refit
        coef = np.linalg.lstsq(A(Q[keep, 0], Q[keep, 2]), Q[keep, 1], rcond=None)[0]
        res = Q[:, 1] - A(Q[:, 0], Q[:, 2]) @ coef
        keep = res > -1.0
    Q = Q[keep]; res = res[keep]
    o = np.argsort(-res)[:5]; print("  highest above fit:", [(Q[i].round(1).tolist(), round(res[i], 2)) for i in o])
    inner = (Q[:, 0] < XF(Q[:, 2]) - 1.0) & (Q[:, 0] > XR(Q[:, 2]) + 1.0) & (Q[:, 2] > Z0 + 1.0)
    off = max(0.0, res[inner].max())   # no interior sample pokes through; edge lips (frame/sill) may stand proud and hide the skin edge
    print("side %+d: %d samples, fit rms %.2f cm, max above %.2f cm -> offset %.2f" % (sy, len(Q), res.std(), res.max(), off))
    return lambda x, z: A(np.atleast_1d(x), np.atleast_1d(z)) @ coef + off + LIFT, coef

P_, N_ = [], []
for sy in (1, -1):
    f, c = surface(sy)
    zs = np.linspace(Z0, Z1, NZ + 1)
    G = np.zeros((NZ + 1, NX + 1, 3))
    for i, z in enumerate(zs):
        xs = np.linspace(XR(z), XF(z), NX + 1)
        G[i, :, 0], G[i, :, 2] = xs, z
        G[i, :, 1] = f(xs, np.full_like(xs, z))
    # normal of y = f(x,z): (-df/dx, 1, -df/dz), central differences
    e = 0.01
    fx = lambda X, Z: f(X.ravel(), Z.ravel()).reshape(X.shape)
    dx = (fx(G[..., 0] + e, G[..., 2]) - fx(G[..., 0] - e, G[..., 2])) / (2 * e)
    dz = (fx(G[..., 0], G[..., 2] + e) - fx(G[..., 0], G[..., 2] - e)) / (2 * e)
    N = np.stack([-dx, np.ones_like(dx), -dz], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    G[..., 1] *= sy; N[..., 1] *= sy
    for i in range(NZ):
        for j in range(NX):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                p = [G[k] for k in t]; nn = [N[k] for k in t]
                if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), nn[0]) < 0:   # wind to face outward
                    p, nn = [p[0], p[2], p[1]], [nn[0], nn[2], nn[1]]
                P_ += [list(np.round(v, 4)) for v in p]; N_ += [list(np.round(v, 4)) for v in nn]
json.dump({"positions": P_, "normals": N_}, open(a[1], "w"))
print("wrote %s (%d tris)" % (a[1], len(P_) // 3))
