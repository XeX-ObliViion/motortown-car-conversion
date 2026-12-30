"""Gaps in a cabin: rays from the driver's eye that leave the car below the window line without hitting a front face
(only back faces / nothing, judged where the ray reaches the body side = you see outside through a hole: e.g. a missing inner sill after a cabin swap).
usage: check_seethru.py <cars/spec.json> [max_z (default: 55 cm)]   prints the exit points of leaking rays, PASS/FAIL"""
import json, math, os, sys
import numpy as np

spec = json.load(open(sys.argv[1])); zmax = float(sys.argv[2]) if len(sys.argv) > 2 else 55.0
B = os.path.dirname(os.path.expanduser(spec["out_dir"]))
eye = np.array(spec["blueprint"]["cockpit_camera"], float)
T = []
for fn in os.listdir(os.path.join(B, "meshes")):
    if not fn.endswith(".json") or fn.startswith(("Aero_", "Wheel", "SideMirror", "RightSideMirror", "LeftSideMirror", "Popup", "Steering", "Dashboard", "Needle", "SmallNeedle")):
        continue
    for s in json.load(open(os.path.join(B, "meshes", fn))).get("slots", []):
        if s["slot"] in ("Glass", "Window", "Windows"):
            continue
        T.append(np.array(s["positions"], float).reshape(-1, 3, 3))
T = np.concatenate(T)
P_ = T.reshape(-1, 3); HW = np.percentile(np.abs(P_[:, 1]), 99.5) - 6   # body side, just inside the skin
XF, XR = np.percentile(P_[:, 0], 99.5), np.percentile(P_[:, 0], 0.5)
e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; nrm = np.cross(e1, e2)
leaks = []
for yaw in range(0, 360, 6):
    for pitch in range(-80, -4, 5):
        cy, sy, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        d = np.array([cp * cy, cp * sy, sp])
        pv = np.cross(d, e2); det = (e1 * pv).sum(1); ok = np.abs(det) > 1e-9
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0); tv = eye - T[:, 0]
        u = (tv * pv).sum(1) * inv; q = np.cross(tv, e1); v = (q @ d) * inv; t = (q * e2).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.5)
        front = hit & (nrm @ d < 0)
        if front.any():
            continue                       # something solid seen
        ts = (np.sign(d[1]) * HW - eye[1]) / d[1] if abs(d[1]) > 1e-6 else 1e9   # where the ray reaches the body side
        tb = min(ts, t[hit].min() if hit.any() else 1e9)
        tx = ((XF if d[0] > 0 else XR) - eye[0]) / d[0] if abs(d[0]) > 1e-6 else 1e9
        if tb > 1e8 or tx < tb:
            continue                       # out through the windscreen / rear glass over the bonnet or deck
        p = eye + tb * d
        if p[2] < zmax:
            leaks.append((yaw, pitch, p.round(1).tolist()))
print("%s: %d leaking rays below z %.0f" % (spec["car"], len(leaks), zmax))
for l in leaks[:12]:
    print("  yaw %3d pitch %3d exits at %s" % l)
print("PASS" if not leaks else "FAIL")
