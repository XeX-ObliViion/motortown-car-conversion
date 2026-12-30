"""Put rows of removed cars back into an unpacked PS_Common, from an older PS_Common that still had them, so an old
save that owns those cars can load them and sell/scrap them (2026-12-16; the cars stay off every dealer).

usage: restore_removed_rows.py <old unpacked root> <current unpacked root> <work dir> KEY [KEY ...]
Copies rows whose name starts with a KEY and that the current table lacks, in Slot25 DT_Vehicles, Slot25 and Slot26
DT_VehicleParts, and appends the old NameMap entries the current file lacks."""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_mt_assets as M  # noqa: E402

TAKE_FROM_CURRENT = {"TrailerHitch", "CargoBed", "Taxi", "CargoSpaceOccupancy"}


def unversion(o):
    """the old rows come from a server (versioned) build; client tables are unversioned: no PropertyTypeName tags"""
    if isinstance(o, dict):
        return {k: (None if k == "PropertyTypeName" else unversion(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [unversion(x) for x in o]
    return o


old_root, cur_root, work, *keys = sys.argv[1:]
keys = tuple(keys)
VERSIONED = os.environ.get("RESTORE_VERSIONED") == "1"   # 1 = target is a server (WindowsServer) PS_Common
os.makedirs(work, exist_ok=True)
for rel in ("Slot25/DT_Vehicles", "Slot25/DT_VehicleParts", "Slot26/DT_VehicleParts"):
    sub = "MotorTown/Content/ReservedRegistration/Slots/%s.uasset" % rel
    tag = rel.replace("/", "_")
    o = M.tojson(os.path.join(old_root, sub), os.path.join(work, "old_%s.json" % tag))
    c = M.tojson(os.path.join(cur_root, sub), os.path.join(work, "cur_%s.json" % tag))
    od = next(e["Table"]["Data"] for e in o["Exports"] if "Table" in e)
    cd = next(e["Table"]["Data"] for e in c["Exports"] if "Table" in e)
    have = {r["Name"] for r in cd}
    add = [r for r in od if r["Name"].startswith(keys) and r["Name"] not in have]
    for r in add:
        if VERSIONED:   # server target: same (versioned) format as the old rows, copy as-is
            cd.append(r)
            continue
        r = unversion(r)
        for p in r["Value"]:   # top-level enums only: unversioned ones store a byte and a bare value
            if p["$type"].startswith("UAssetAPI.PropertyTypes.Objects.EnumPropertyData"):
                p["InnerType"] = "ByteProperty"
                if isinstance(p.get("Value"), str) and "::" in p["Value"]:
                    p["Value"] = p["Value"].split("::", 1)[1]
        # sub-structs whose server-build form won't convert; car parts leave them at defaults -> take a current row's
        shape = [p["Name"] for p in r["Value"]]
        tmpl = next(x for x in cd if [p["Name"] for p in x["Value"]] == shape)
        for i, p in enumerate(r["Value"]):
            if p["Name"] in TAKE_FROM_CURRENT:
                r["Value"][i] = copy.deepcopy(tmpl["Value"][i])
        cd.append(r)
    names = set(c["NameMap"])
    c["NameMap"] += [n for n in o["NameMap"] if n not in names]
    M.fromjson(c, os.path.join(work, "new_%s.json" % tag), os.path.join(cur_root, sub))
    back = M.tojson(os.path.join(cur_root, sub), os.path.join(work, "check_%s.json" % tag))
    n = len(next(e["Table"]["Data"] for e in back["Exports"] if "Table" in e))
    assert n == len(cd), "%s: wrote %d rows, read back %d" % (rel, len(cd), n)   # UAssetGUI can drop data silently
    print("%s: +%d rows -> %d" % (rel, len(add), n))
