"""Body-paint faces seen from the driver's seat (first hit, facing the eye): an inward-facing paint face shows as a
light floating panel inside the cabin (997 quarter window, user 2026-11-28). They face into the cabin, so from outside
they are culled: recolouring them black changes nothing outside. Writes [slot, centroid] drop entries + the same
faces as an extra_tris file (to re-add in a black slot).
usage: python paint_from_inside.py <spec> <drops_out.json> <tris_out.json> [slot=Paint]"""
import json, os, sys
import numpy as np
s = json.load(open(sys.argv[1])); slot = sys.argv[4] if len(sys.argv) > 4 else "Paint"
B = json.load(open(os.path.join(os.path.expanduser(s["out_dir"]), "Body.json")))
e0 = np.array(s["blueprint"]["cockpit_camera"], float)
T = []; K = []
for sl in B["slots"]:
    if sl["slot"] in ("Glass",) or not sl["positions"]: continue
    A = np.array(sl["positions"], float).reshape(-1, 3, 3); T.append(A); K += [sl["slot"]] * len(A)
T = np.concatenate(T); K = np.array(K); e1 = T[:, 1] - T[:, 0]; e2 = T[:, 2] - T[:, 0]; nr = np.cross(e1, e2)
hit = {}
for eye in [e0, e0 + [0, 8, 0], e0 + [0, -6, 0], e0 + [5, 0, 4], e0 + [-6, 4, -3]]:
    for th in np.radians(np.arange(-180, 180, 1.0)):
        for ph in np.radians(np.arange(-40, 60, 1.0)):
            d = np.array([np.cos(ph) * np.cos(th), np.cos(ph) * np.sin(th), np.sin(ph)])
            h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
            sv = eye - T[:, 0]; u = (sv * h).sum(1) * inv; q = np.cross(sv, e1); v = (q @ d) * inv; t = (e2 * q).sum(1) * inv
            f = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1) & ((nr @ -d) > 0)
            if not f.any(): continue
            i = int(np.argmin(np.where(f, t, 1e9)))
            if K[i] == slot: hit[i] = hit.get(i, 0) + 1
idx = sorted(hit); F = T[idx]
print("%s faces seen from the seat: %d (rays %d)" % (slot, len(idx), sum(hit.values())))
for i in sorted(hit, key=lambda i: -hit[i])[:8]: print("  ", hit[i], T[i].mean(0).round(1).tolist())
json.dump([[slot, T[i].mean(0).round(3).tolist()] for i in idx], open(sys.argv[2], "w"))
N = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
json.dump({"positions": F.reshape(-1, 3).round(4).tolist(), "normals": np.repeat(N, 3, 0).round(4).tolist()}, open(sys.argv[3], "w"))
