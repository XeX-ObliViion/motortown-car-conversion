"""Driving position audit: eye height over the driver's seat cushion, head room under the headliner, the eye centred on
the steering wheel, and how much of the cluster the wheel rim hides. Calibration (AC Supra / RX-7, MODLOG 2026-11-13):
eye = cushion top + 66, seat = cushion - 17. The game mounts the steering wheel relative to the DRIVER SEAT, so fix
the view with cockpit_camera only (350Z 2026-11-26).
usage: python check_seating.py cars/<a>.json [cars/<b>.json ...]"""
import json, math, os, sys
import numpy as np


def load(od, name):
    p = os.path.join(od, name + ".json")
    if not os.path.exists(p):
        return np.zeros((0, 3, 3))
    d = json.load(open(p))
    a = [np.array(s["positions"], float).reshape(-1, 3, 3) for s in d["slots"]
         if s["positions"] and s["slot"] not in ("Glass", "Window", "Windows", "Mirror")]
    return np.concatenate(a) if a else np.zeros((0, 3, 3))


def ray_hit(T, o, d):
    e1 = T[:, 1] - T[:, 0]; e2 = T[:, 2] - T[:, 0]; h = np.cross(d, e2); det = (e1 * h).sum(1)
    ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - T[:, 0]; u = (s * h).sum(1) * inv; q = np.cross(s, e1); v = (q @ d) * inv; t = (e2 * q).sum(1) * inv
    m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.1)
    return t[m].min() if m.any() else None


def audit(path):
    spec = json.load(open(path)); od = os.path.expanduser(spec["out_dir"])
    eye = np.array(spec["blueprint"].get("cockpit_camera") or [0, 0, 0], float)
    seat = spec["blueprint"].get("seats", {}).get("DriverSeat_GEN_VARIABLE")
    B = np.concatenate([load(od, n) for n in ("Body", "Door_L", "Door_R", "Door_Left", "Door_Right")])
    if not len(B):
        return None
    up = ray_hit(B, eye, np.array([0, 0, 1.0]))
    # cushion: first surface straight down from 12 cm ahead of the eye (the hip sits behind the eye's foot point)
    # median of a 5x3 grid of downward rays over the cushion (x +5..+25 ahead of the eye, y +-6): single rays hit
    # bolsters, the knee area or the floor through the seam between cushion and back
    hits = []
    for dx in (5, 10, 15, 20, 25):
        for dy in (-6, 0, 6):
            h = ray_hit(B, eye + np.array([dx, dy, 0]), np.array([0, 0, -1.0]))
            if h is not None and 30 < h < 90:
                hits.append(eye[2] - h)
    cush = float(np.median(hits)) if len(hits) >= 5 else None
    sw = next((x for x in spec.get("sockets", {}).get("Body", []) if x["name"] == "SteeringWheel"), None)
    swr = None; lat = None; hide = None
    if sw:
        W = load(od, "SteeringWheel")
        if len(W):
            swr = float(np.hypot(W[:, :, 1], W[:, :, 2]).max())
        c = np.array(sw["loc"], float); lat = eye[1] - c[1]
        # cluster: dashboard sockets; fraction of eye->needle rays the wheel mesh blocks
        socks = [np.array(s["loc"], float) for s in spec.get("dashboard", {}).get("sockets", [])]
        if len(W) and socks and not spec.get("dashboard", {}).get("parent_socket"):
            p_ = -math.radians(sw["rot"][0])   # undo the extract's alignment (socket pitch = -tilt)
            R = np.array([[math.cos(p_), 0, math.sin(p_)], [0, 1, 0], [-math.sin(p_), 0, math.cos(p_)]])
            Wc = W @ R.T + c
            blk = 0
            for s in socks:
                d = s - eye; L = np.linalg.norm(d); t = ray_hit(Wc, eye, d / L)
                blk += t is not None and t < L
            hide = "%d/%d" % (blk, len(socks))
    return dict(car=spec["car"], eye=[round(float(v), 1) for v in eye], seat=seat, cushion=None if cush is None else round(cush, 1),
                eye_over_cushion=None if cush is None else round(eye[2] - cush, 1),
                head_room=None if up is None else round(up, 1), wheel_lat=None if lat is None else round(lat, 1),
                needles_behind_rim=hide)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        try:
            r = audit(p)
        except Exception as e:
            print(p, "ERR", e); continue
        if not r:
            continue
        flags = []
        if r["eye_over_cushion"] is not None and not 60 <= r["eye_over_cushion"] <= 72: flags.append("EYE-HEIGHT")
        if r["head_room"] is not None and r["head_room"] < 9: flags.append("HEAD-ROOM")
        if r["wheel_lat"] is not None and abs(r["wheel_lat"]) > 3: flags.append("OFF-WHEEL")
        if r["needles_behind_rim"] and not r["needles_behind_rim"].startswith("0/"): flags.append("RIM-HIDES-NEEDLES")
        print("%-16s eye %-22s cushion %-6s eye-cushion %-6s headroom %-6s eye-wheel y %-5s rim hides %-5s %s" % (
            r["car"], r["eye"], r["cushion"], r["eye_over_cushion"], r["head_room"], r["wheel_lat"], r["needles_behind_rim"],
            " ".join(flags) or "ok"))
