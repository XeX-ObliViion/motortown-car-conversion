"""Swapped-in cabin poking out of the car's shell: from each cabin face (slots starting with the given prefix, e.g.
Tex_ACZ33_) cast a ray straight up; inside the car it must hit the roof, glass or the body. Misses = cabin parts sticking
out through the windscreen / cowl / roof (e.g. a mirror stalk through a lower windscreen after a cabin swap).
usage: check_pokethru.py <cars/spec.json> <cabin slot prefix> [samples=3000]   prints misses (centroids), PASS/FAIL"""
import json, os, sys
import numpy as np

spec = json.load(open(sys.argv[1])); pre = sys.argv[2]; ns = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
B = os.path.dirname(os.path.expanduser(spec["out_dir"]))
cab, shell = [], []
for fn in os.listdir(os.path.join(B, "meshes")):
    if not fn.endswith(".json") or fn.startswith(("Aero_", "Wheel", "Steering", "Dashboard", "Needle", "SmallNeedle", "Popup")):
        continue
    for s in json.load(open(os.path.join(B, "meshes", fn))).get("slots", []):
        P = np.array(s["positions"], float).reshape(-1, 3, 3)
        (cab if s["slot"].startswith(pre) or s["slot"] == "Gauges" else shell).append(P)
cab, shell = np.concatenate(cab), np.concatenate(shell)
rng = np.random.default_rng(1); pts = cab[rng.choice(len(cab), min(ns, len(cab)), replace=False)].mean(1)
# vertical ray: triangle (x, y) containment test
a, b, c = shell[:, 0, :2], shell[:, 1, :2], shell[:, 2, :2]
den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); ok = np.abs(den) > 1e-9
miss = []
for q in pts:
    l0 = ((b[:, 1] - c[:, 1]) * (q[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (q[1] - c[:, 1])) / np.where(ok, den, 1)
    l1 = ((c[:, 1] - a[:, 1]) * (q[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (q[1] - c[:, 1])) / np.where(ok, den, 1)
    l2 = 1 - l0 - l1
    ins = ok & (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
    z = l0 * shell[:, 0, 2] + l1 * shell[:, 1, 2] + l2 * shell[:, 2, 2]
    if not (ins & (z > q[2] + 0.3)).any():
        miss.append(q.round(1).tolist())
print("%s: %d of %d cabin faces with nothing above them" % (spec["car"], len(miss), len(pts)))
for m_ in sorted(miss, key=lambda v: -v[2])[:10]:
    print("  ", m_)
print("PASS" if len(miss) <= len(pts) * 0.002 else "FAIL")
