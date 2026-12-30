"""Dark cap strip from the top edge of the side glass up to the roof edge (the window channel rubber): closes the slit
between a door glass that ends below/outboard of the roof drip and the roof, seen from above as see-through teeth
(MW Supra, 2026-11-27).
usage: python glass_topcap.py <meshes/Body.json> <out.json> x0 x1 [--step 1.5] [--zmin 95] [--paint Paint]
out.json: two-sided {"positions","normals"} (mesh frame) -> ps_to_mt extra_tris {file, slot (dark), uv}"""
import json, sys
import numpy as np
a = sys.argv[1:]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
src, dst, X0, X1 = a[0], a[1], float(a[2]), float(a[3])
STEP, ZMIN, PAINT = opt("--step", 1.5), opt("--zmin", 95.0), opt("--paint", "Paint")
S = json.load(open(src))["slots"]
G = np.array([p for s in S if s["slot"] in ("Glass", "Window", "Windows") for p in s["positions"]], float)
P = np.array([p for s in S if s["slot"] == PAINT for p in s["positions"]], float)
out = []
for sg in (1, -1):
    g = G[(G[:, 1] * sg > 20) & (G[:, 2] > ZMIN)]; p = P[(P[:, 1] * sg > 15) & (P[:, 2] > ZMIN)]
    row = []
    for x in np.arange(X0, X1 + 1e-6, STEP):
        gs = g[np.abs(g[:, 0] - x) < STEP]
        if not len(gs): row.append(None); continue
        top = gs[np.argmax(gs[:, 2])]
        # roof edge: nearest paint point above the glass top and not outboard of it
        ps = p[(np.abs(p[:, 0] - x) < STEP) & (p[:, 2] > top[2] - 0.5) & (p[:, 1] * sg < top[1] * sg + 0.5)]
        if not len(ps): row.append(None); continue
        r = ps[np.argmin(np.hypot(ps[:, 1] - top[1], ps[:, 2] - top[2]))]
        if np.hypot(r[1] - top[1], r[2] - top[2]) > 12: row.append(None); continue
        a_ = np.array([x, top[1], top[2] - 0.8]); b_ = np.array([x, r[1], r[2]]) + np.array([0, -sg * 0.4, -0.4])
        row.append((a_, b_))
    for i in range(len(row) - 1):
        if row[i] is None or row[i + 1] is None: continue
        q = [row[i][0], row[i + 1][0], row[i + 1][1], row[i][1]]
        for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
            out.append(t); out.append((t[0], t[2], t[1]))
Pn, N = [], []
for t in out:
    t = np.array(t); n = np.cross(t[1] - t[0], t[2] - t[0]); n /= np.linalg.norm(n) or 1
    Pn += t.round(4).tolist(); N += [n.round(4).tolist()] * 3
assert out, "no cap built"
json.dump({"positions": Pn, "normals": N}, open(dst, "w")); print("wrote %s (%d tris)" % (dst, len(out)))
