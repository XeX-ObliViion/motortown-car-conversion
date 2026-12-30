"""Remove vehicle keys of removed cars from every VehicleKeys list in an unpacked PS_Common (DTF slot tables), without
a full make_mt_assets run. Rows that list a vehicle that no longer exists give "invalid vehicle type" errors at load
(2026-12-16: the 6 PS duplicates removed 2026-12-13 stayed in rim/wing rows).

usage: strip_vehicle_keys.py <unpacked pak root> <work dir> KEY [KEY ...]   (exact key match)
Then repack the root with repak pack --version V11."""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_mt_assets as M  # noqa: E402

root, work, *keys = sys.argv[1:]
keys = set(keys)
os.makedirs(work, exist_ok=True)
slots = os.path.join(root, "MotorTown", "Content", "ReservedRegistration", "Slots")
for path in sorted(glob.glob(os.path.join(slots, "*", "*.uasset"))):
    tag = os.path.relpath(path, slots).replace(os.sep, "_")[:-7]
    d = M.tojson(path, os.path.join(work, tag + "_src.json"))
    tables = [e["Table"]["Data"] for e in d["Exports"] if "Table" in e]
    removed = 0
    for data in tables:
        for row in data:
            for p in row["Value"]:
                if p.get("Name") == "VehicleKeys" and isinstance(p.get("Value"), list):
                    before = len(p["Value"])
                    p["Value"] = [k for k in p["Value"] if str(k.get("Value")) not in keys]
                    removed += before - len(p["Value"])
    if removed:
        M.fromjson(d, os.path.join(work, tag + ".json"), path)
        left = json.dumps(M.tojson(path, os.path.join(work, tag + "_check.json"))["Exports"])
        assert not any('"%s"' % k in left for k in keys), tag + ": keys still present after write"
    print("%s: removed %d keys" % (tag, removed))
