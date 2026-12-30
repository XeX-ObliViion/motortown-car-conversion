"""Needle pivots vs painted dial centres: each dashboard socket is projected onto the cluster (Gauges) faces, its uv
(texture u, row) compared with the gauge_faces centre drawn for that dial. An off-centre pivot sweeps the needle across
the art (MW Cayman speedo 0.6 cm off, user 2026-11-26). Rows tried both ways (MW: 1 - v, AC: 2 - v).
usage: python check_dial_centres.py cars/<car>.json   -> prints each socket's uv and the nearest painted centre"""
import json, os, sys
import numpy as np


def socket_uvs(spec):
    od = os.path.expanduser(spec["out_dir"])
    b = json.load(open(os.path.join(od, "Body.json")))
    G = [sl for sl in b["slots"] if sl["slot"] == "Gauges"]
    if not G or not spec.get("dashboard", {}).get("sockets"):
        return {}
    P = np.array(G[0]["positions"], float).reshape(-1, 3, 3); U = np.array(G[0]["uvs"], float).reshape(-1, 3, 2)
    C = P.mean(1); out = {}
    for sk in spec["dashboard"]["sockets"]:
        q = np.array(sk["loc"], float)
        if spec["dashboard"].get("parent_socket"):
            continue   # socket-frame locations: not car space
        best = None
        for i in np.argsort(np.linalg.norm(C - q, axis=1))[:40]:
            t = P[i]; n = np.cross(t[1] - t[0], t[2] - t[0]); ln = np.linalg.norm(n)
            if ln < 1e-9: continue
            n /= ln; p = q - np.dot(q - t[0], n) * n
            M = np.c_[t[1] - t[0], t[2] - t[0]]; l = np.linalg.lstsq(M, p - t[0], rcond=None)[0]
            if l.min() >= -1e-3 and l.sum() <= 1 + 1e-3:
                best = U[i][0] + l[0] * (U[i][1] - U[i][0]) + l[1] * (U[i][2] - U[i][0]); break
        if best is not None:
            out[sk["name"]] = best
    return out


def main():
    spec = json.load(open(sys.argv[1]))
    uvs = socket_uvs(spec)
    centres = [g["center"] for faces in spec.get("gauge_faces", {}).values() for g in faces]
    worst = 0.0
    for name, uv in uvs.items():
        cands = [(uv[0], (1 - uv[1]) % 1.0), (uv[0], (2 - uv[1]) % 1.0 if uv[1] > 1 else (1 - uv[1]))]
        d, c, row = min(((np.hypot(c[0] - u_[0], c[1] - u_[1]), c, u_) for c in centres for u_ in cands), default=(None, None, cands[0]),
                        key=lambda x: x[0])
        msg = "%s uv (%.4f, %.4f)" % (name, row[0], row[1])
        if d is not None:
            msg += " | nearest painted centre %s, off %.4f" % (c, d)
            if d < 0.08:
                worst = max(worst, d)
        print(msg)
    print("dial centres %s (worst painted-dial offset %.4f u)" % ("ok" if worst < 0.01 else "OFF", worst))


if __name__ == "__main__":
    main()
