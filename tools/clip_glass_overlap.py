"""Clip an extra_tris glass file so it does not overlap the car's own window glass (C6 2026-11-27: the door-glass
extension lay 0.3 cm over the original pane along the top and rear edge -> double tint, choppy band seen from outside).
Projection along Y (side windows); only ext tris within `near` cm (along Y) of the original pane and steep enough (|ny|>0.3)
are clipped; the clipped pieces are lifted back onto each tri's own plane.
usage: python clip_glass_overlap.py <Body.json> <ext.json> <out.json> [near_cm]"""
import json, sys
import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree


def main():
    B = json.load(open(sys.argv[1])); E = json.load(open(sys.argv[2])); near = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
    X = np.array(E["positions"], float).reshape(-1, 3, 3)
    G = np.concatenate([np.array(s["positions"], float).reshape(-1, 3, 3) for s in B["slots"] if s["slot"] == "Glass"])
    G = G[cKDTree(X.mean(1)).query(G.mean(1))[0] > 0.01]                       # the car's own glass, ext removed
    gn = np.cross(G[:, 1] - G[:, 0], G[:, 2] - G[:, 0]); gn /= np.linalg.norm(gn, axis=1, keepdims=True) + 1e-12
    out = []; n_clip = n_drop = 0
    for side in (-1, 1):
        O = G[(np.sign(G.mean(1)[:, 1]) == side) & (np.abs(gn[:, 1]) > 0.6)]       # side-window panes
        U = unary_union([Polygon(t[:, [0, 2]]).buffer(0) for t in O if Polygon(t[:, [0, 2]]).area > 1e-6])
        e1, e2 = O[:, 1] - O[:, 0], O[:, 2] - O[:, 0]; d = np.array([0, 1.0, 0]); hh = np.cross(d, e2); det = (e1 * hh).sum(1)
        okd = np.abs(det) > 1e-9; inv = np.where(okd, 1 / np.where(okd, det, 1), 0)

        def gap(p):   # |y| distance from p to the pane along Y (inf if the pane is not there)
            s = p - O[:, 0]; u = (s * hh).sum(1) * inv; q = np.cross(s, e1); v = (q @ d) * inv; tt = (e2 * q).sum(1) * inv
            h_ = okd & (u >= 0) & (v >= 0) & (u + v <= 1)
            return np.abs(tt[h_]).min() if h_.any() else np.inf
        for t in X[np.sign(X.mean(1)[:, 1]) == side]:
            n = np.cross(t[1] - t[0], t[2] - t[0]); n /= np.linalg.norm(n) + 1e-12
            P = Polygon(t[:, [0, 2]])
            if abs(n[1]) < 0.3 or min(gap(p) for p in list(t) + [t.mean(0)]) > near or not P.intersects(U):
                out.append(t); continue
            R = P.difference(U)
            if R.is_empty or R.area < 1e-4:
                n_drop += 1; continue
            n_clip += 1
            for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(R)):
                q = np.array(tri.exterior.coords)[:3]
                y = (n @ t[0] - n[0] * q[:, 0] - n[2] * q[:, 1]) / n[1]
                p = np.c_[q[:, 0], y, q[:, 1]]
                pn = np.cross(p[1] - p[0], p[2] - p[0])
                if np.linalg.norm(pn) < 1e-8: continue
                out.append(p if pn @ n > 0 else p[[0, 2, 1]])
    T = np.array(out); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    json.dump({"positions": T.reshape(-1, 3).round(4).tolist(), "normals": np.repeat(N, 3, 0).round(4).tolist()}, open(sys.argv[3], "w"))
    print("ext %d -> %d tris (%d clipped, %d dropped wholly under the pane)" % (len(X), len(T), n_clip, n_drop))
    assert len(T) > 0


if __name__ == "__main__":
    main()
