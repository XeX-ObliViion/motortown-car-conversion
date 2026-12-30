"""Add one custom gearbox to an already-shipped PS_Common_P.pak without a full make_mt_assets run (no car build
folders needed). The new gearbox asset is cloned from an existing gearbox asset in the pak (same gear count), its row
from that gearbox's row in the Slot25 parts table (Wheels_ProStreet).

usage: patch_common_gearbox.py <unpacked pak root> <spec.json> <new row> <template row> [<template asset>]
  template asset: a gearbox in the pak with the same gear count when the row template has another (e.g. AC_F40_5MT)
  e.g. patch_common_gearbox.py ~/mt-work/patch_race6/pak cars/bng_gt500d.json BNG_S550_6MT_RACE BNG_S550_6MT_GT
Then repack the root with repak (pack_common's mount point) and compare the entry counts."""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_mt_assets as M  # noqa: E402

root, spec_path, new_row, tmpl_row = sys.argv[1:5]
tmpl_asset = sys.argv[5] if len(sys.argv) > 5 else tmpl_row
content = os.path.join(os.path.expanduser(root), "MotorTown", "Content")
work = os.path.join(os.path.dirname(os.path.abspath(os.path.expanduser(root))), "_work")   # beside the pak root, never inside it
os.makedirs(work, exist_ok=True)
spec = json.load(open(spec_path))
part = next(t for t in spec["custom_parts"]["transmissions"] if t["row"] == new_row)

# 1. gearbox asset: clone the template's asset inside the pak, set the ratios
src_rel = "Cars/Parts/Transmission/" + tmpl_asset
dst_rel = "Cars/Parts/Transmission/" + part["asset"]
d = M.tojson(os.path.join(content, src_rel + ".uasset"), os.path.join(work, tmpl_asset + "_src.json"))
pairs = {"/Game/" + src_rel: "/Game/" + dst_rel, tmpl_asset: part["asset"]}
d["NameMap"] = [pairs.get(n, n) for n in d["NameMap"]]
for imp in d["Imports"]:
    imp["ObjectName"] = pairs.get(imp["ObjectName"], imp["ObjectName"])
for e in d["Exports"]:
    e["ObjectName"] = pairs.get(e["ObjectName"], e["ObjectName"])
prop = M.find_prop(d["Exports"][0], "TransmissionProperty")
gears = next(q for q in prop["Value"] if q["Name"] == "Gears")
seen = set()
for g in gears["Value"]:
    f = {q["Name"]: q for q in g["Value"]}
    nm = str(f["Name"]["Value"])
    if nm in part["ratios"]:
        f["GearRatio"]["Value"] = float(part["ratios"][nm])
        seen.add(nm)
missing = set(part["ratios"]) - seen
if missing:
    raise SystemExit("template %s lacks gears %s" % (tmpl_asset, sorted(missing)))
extra = {str(next(q["Value"] for q in g["Value"] if q["Name"] == "Name")) for g in gears["Value"]} - seen - {"N"}
if extra:
    raise SystemExit("template %s has gears %s the new gearbox lacks: pick a template with the same gear count" % (tmpl_asset, sorted(extra)))
M.fromjson(d, os.path.join(work, part["asset"] + ".json"), os.path.join(content, dst_rel + ".uasset"))

# 2. row: copy the template row in the Slot25 parts table
tbl = os.path.join(content, "ReservedRegistration/Slots/Slot25/DT_VehicleParts.uasset")
t = M.tojson(tbl, os.path.join(work, "Slot25_src.json"))
data = t["Exports"][0]["Table"]["Data"]
n_before = len(data)
data[:] = [r for r in data if r["Name"] != new_row]
base = next(r for r in data if r["Name"] == tmpl_row)
row = copy.deepcopy(base)
row["Name"] = new_row
pkg, obj = "/Game/" + dst_rel, part["asset"]
for p in row["Value"]:
    if p["Name"] == "Name":
        M.text_literal(p, new_row + "_Name", part["display_name"])
    elif p["Name"] == "TransmissionAsset":
        p["Value"]["AssetPath"]["PackageName"] = pkg
        p["Value"]["AssetPath"]["AssetName"] = obj
    elif p["Name"] == "MassKg":
        p["Value"] = float(part["mass"])
    elif p["Name"] == "Cost":
        p["Value"] = int(part["cost"])
data.insert(data.index(base) + 1, row)
for n in (new_row, pkg, obj):
    if n not in t["NameMap"]:
        t["NameMap"].append(n)
M.fromjson(t, os.path.join(work, "Slot25.json"), tbl)
print("gearbox %s: ratios %s; Slot25 rows %d -> %d" % (new_row, part["ratios"], n_before, len(data)))
