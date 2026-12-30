"""Patch a hole in a car's paint shell with a smooth surface fitted to the panels around it (C6 roof/pillar corner
triangle, user 2026-11-27: "smooth it out" - recolouring what shows through a hole never hides it).
Around a centre point: local frame from the mean paint normal, quadratic height field fitted to the paint vertices
within `fit_r` cm, a grid of `step` cm over +-`half` cm; grid cells where a ray along the normal finds no paint face
within `tol` cm of the fitted surface are holes; those cells (dilated by `dilate` cells) become patch triangles on the
fitted surface `sink` cm below it (no z-fight with the real panels where they overlap). Mirrored to the other side.
usage: python surface_patch.py <Body.json> <out.json> '{"center": [x,y,z], "half": 7, "step": 0.5, "fit_r": 14,
       "tol": 1.2, "dilate": 1, "sink": 0.08, "slots": ["Paint"], "hit_slots": ["Paint", "Glass"]}'"""
import json, sys
import numpy as np


def patch(B, o):
    P = np.concatenate([np.array(s["positions"], float).reshape(-1, 3, 3) for s in B["slots"] if s["slot"] in o.get("slots", ["Paint"])])
    C = np.array(o["center"], float)
    near = P[np.linalg.norm(P.mean(1) - C, axis=1) < o.get("fit_r", 14)]
    fn = np.cross(near[:, 1] - near[:, 0], near[:, 2] - near[:, 0])
    out = np.array([0.0, np.sign(C[1]), 1.0]); out /= np.linalg.norm(out)
    fn[(fn @ out) < 0] *= -1
    n = fn.sum(0); n /= np.linalg.norm(n)
    u = np.cross(n, [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(n, u)
    V = near.reshape(-1, 3) - C; pu, pv, ph = V @ u, V @ v, V @ n
    A = np.c_[np.ones_like(pu), pu, pv, pu * pu, pu * pv, pv * pv]
    k = np.linalg.lstsq(A, ph, rcond=None)[0]
    h = lambda a, b: k[0] + k[1] * a + k[2] * b + k[3] * a * a + k[4] * a * b + k[5] * b * b
    half, st, tol = o.get("half", 7.0), o.get("step", 0.5), o.get("tol", 1.2)
    g = np.arange(-half, half + 1e-6, st); G = len(g)
    # ray along -n from above each grid point: any paint face within tol of the fitted surface?
    H = np.concatenate([np.array(s["positions"], float).reshape(-1, 3, 3) for s in B["slots"]
                        if s["slot"] in o.get("hit_slots", o.get("slots", ["Paint"])) and s["positions"]])   # glass covers too
    sel = np.linalg.norm(H.mean(1) - C, axis=1) < half * 2 + 5
    P_ = H[sel]; e1_ = P_[:, 1] - P_[:, 0]; e2_ = P_[:, 2] - P_[:, 0]
    hole = np.zeros((G, G), bool)
    d = -n
    for i, a in enumerate(g):
        for j, b in enumerate(g):
            s0 = C + a * u + b * v + (h(a, b) + 6.0) * n
            hv = np.cross(d, e2_); det = (e1_ * hv).sum(1); ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
            sv = s0 - P_[:, 0]; uu = (sv * hv).sum(1) * inv; q = np.cross(sv, e1_); vv = (q @ d) * inv; t = (e2_ * q).sum(1) * inv
            hit = ok & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (np.abs(t - 6.0) < tol)
            hole[i, j] = not hit.any()
    # the hole must be enclosed: keep hole cells not connected to the grid border (open sky / glass beyond the panel)
    from collections import deque
    lab = np.zeros_like(hole, int); out_cells = np.zeros_like(hole)
    dq = deque([(i, j) for i in range(G) for j in range(G) if hole[i, j] and (i in (0, G - 1) or j in (0, G - 1))])
    for c in dq: out_cells[c] = True
    while dq:
        i, j = dq.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < G and 0 <= b < G and hole[a, b] and not out_cells[a, b]:
                out_cells[a, b] = True; dq.append((a, b))
    fill = hole & ~out_cells
    for _ in range(o.get("dilate", 1)):
        f2 = fill.copy(); f2[1:] |= fill[:-1]; f2[:-1] |= fill[1:]; f2[:, 1:] |= fill[:, :-1]; f2[:, :-1] |= fill[:, 1:]; fill = f2
    sink = o.get("sink", 0.08)
    pt = lambda a, b: C + a * u + b * v + (h(a, b) - sink) * n
    tris = []
    for i in range(G - 1):
        for j in range(G - 1):
            if fill[i, j] or fill[i + 1, j] or fill[i, j + 1] or fill[i + 1, j + 1]:
                if not (fill[i, j] and fill[i + 1, j + 1]): continue
                p00, p10, p01, p11 = pt(g[i], g[j]), pt(g[i + 1], g[j]), pt(g[i], g[j + 1]), pt(g[i + 1], g[j + 1])
                for t in ((p00, p10, p11), (p00, p11, p01)):
                    t = np.array(t); fnv = np.cross(t[1] - t[0], t[2] - t[0])
                    if fnv @ n < 0: t = t[[0, 2, 1]]
                    tris.append(t)
    return np.array(tris), int(hole.sum()), int(fill.sum())


def main():
    B = json.load(open(sys.argv[1])); o = json.loads(sys.argv[3])
    T, nh, nf = patch(B, o)
    o2 = dict(o, center=[o["center"][0], -o["center"][1], o["center"][2]])
    T2, nh2, nf2 = patch(B, o2)
    T = np.concatenate([x for x in (T, T2) if len(x)]) if len(T) or len(T2) else np.zeros((0, 3, 3))
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    json.dump({"positions": T.reshape(-1, 3).round(4).tolist(), "normals": np.repeat(N, 3, axis=0).round(4).tolist()}, open(sys.argv[2], "w"))
    print("hole cells %d/%d, filled cells %d/%d, patch tris %d" % (nh, nh2, nf, nf2, len(T)))


if __name__ == "__main__":
    main()
