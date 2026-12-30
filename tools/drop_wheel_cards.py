"""Drop the MW tyre's flat shadow card (big black square behind the wheel) from a built Wheel_*.obj without
reconverting the car (works after wheel_mats.py rewrote the obj). ps_to_mt drops it on convert as well.
usage: python tools/drop_wheel_cards.py <build dir> ..."""
import os, sys
import numpy as np

for bd in sys.argv[1:]:
    for w in ("Wheel_L", "Wheel_R"):
        op = os.path.join(bd, "meshes", w + ".obj")
        if not os.path.exists(op):
            continue
        lines = open(op).read().split("\n")
        V = np.array([[float(x) for x in ln.split()[1:4]] for ln in lines if ln.startswith("v ")])
        axle = np.argmin(np.ptp(V, axis=0))          # the wheel's thinnest axis
        out, n = [], 0
        for ln in lines:
            if ln.startswith("f "):
                P = V[[int(c.split("/")[0]) - 1 for c in ln.split()[1:4]]]
                area = np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) / 2
                if area > 800 and np.ptp(P[:, axle]) < 0.5:   # squares 2800-7700 cm2; real wheel tris < 450
                    n += 1; continue
            out.append(ln)
        if n:
            open(op, "w").write("\n".join(out))
        print(bd, w, "dropped", n)
