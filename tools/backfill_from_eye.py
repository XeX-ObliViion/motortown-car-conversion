"""Back sides for single-sided faces turned away from the driver's eye inside a box (|y| symmetric, both sides):
seen from the seat they are culled and the cabin shows a see-through hole (997 mirror sail / A-pillar base, user
2026-11-28; same fix as the C6 mirror cups). Writes flipped copies 0.03 cm toward the eye -> spec extra_tris.
usage: python backfill_from_eye.py <spec> <out.json> 'x0,|y|0,z0,x1,|y|1,z1' [slot,slot,...]"""
import json, os, sys
import numpy as np
from scipy.spatial import cKDTree
s = json.load(open(sys.argv[1])); eye = np.array(s["blueprint"]["cockpit_camera"], float)
B = json.load(open(os.path.join(os.path.expanduser(s["out_dir"]), "Body.json")))
bx = [float(v) for v in sys.argv[3].split(",")]; slots = sys.argv[4].split(",") if len(sys.argv) > 4 else None
T = np.concatenate([np.array(sl["positions"], float).reshape(-1, 3, 3) for sl in B["slots"]
                    if sl["positions"] and sl["slot"] not in ("Glass",) and (slots is None or sl["slot"] in slots)])
A = np.concatenate([np.array(sl["positions"], float).reshape(-1, 3, 3) for sl in B["slots"] if sl["positions"]])
c = T.mean(1); m = (c[:, 0] > bx[0]) & (c[:, 0] < bx[3]) & (np.abs(c[:, 1]) > bx[1]) & (np.abs(c[:, 1]) < bx[4]) & (c[:, 2] > bx[2]) & (c[:, 2] < bx[5])
T = T[m]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
an = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); an /= np.linalg.norm(an, axis=1, keepdims=True) + 1e-12
kd = cKDTree(A.mean(1)); out = []
for t, nn in zip(T, n):
    if (t.mean(0) - eye) @ nn <= 0: continue                                   # already faces the eye
    if any(an[j] @ nn < -0.9 for j in kd.query_ball_point(t.mean(0), 0.15)): continue   # already two-sided
    f = t[[0, 2, 1]] - nn * 0.03; out.append(f)
out = np.array(out); N = np.cross(out[:, 1] - out[:, 0], out[:, 2] - out[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
json.dump({"positions": out.reshape(-1, 3).round(4).tolist(), "normals": np.repeat(N, 3, 0).round(4).tolist()}, open(sys.argv[2], "w"))
print("faces in box %d, back sides written %d" % (len(T), len(out)))
