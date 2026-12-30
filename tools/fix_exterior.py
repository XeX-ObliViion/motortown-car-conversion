"""Window-seam + exterior fitment pass for one car (user 2026-11-26: black triangles, see-through cabin and window
seams on the MW cars). Steps, all verified by tools/check_exterior.py:
  1 spec: Body gets fix_tris cars/fix/<car>.json, exterior_check.dark (black texel: cars/fix/dark_slots.json) and a
    glass-seam seal entry in extra_tris (cars/fill/<car>_glass.json, black, two-sided)
  2 ps_to_mt without the seal/fixes -> Blender stitches every glass boundary edge to the nearest body edge (<= gap cm)
  3 ps_to_mt + check_exterior --write, repeated until no new faces are flagged
usage: python fix_exterior.py <car key e.g. mw_997tt> [--gap 4] [--rounds 4] [--keep-fix]"""
import json, os, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
car = sys.argv[1]; args = sys.argv[2:]
opt = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
sp_path = os.path.join(root, "cars", car + ".json")
fix_path = os.path.join("cars", "fix", car + ".json"); fill_path = os.path.join("cars", "fill", car + "_glass.json")
frit_path = os.path.join("cars", "fill", car + "_frit.json")
dark = json.load(open(os.path.join(root, "cars", "fix", "dark_slots.json")))[car.replace("mw_", "")]
PY = sys.executable

def run(cmd):
    r = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-3000:]); sys.exit("FAILED: " + " ".join(cmd))
    return r.stdout

LINE_Z = 70.0
def set_spec(with_fix):
    s = json.load(open(sp_path)); b = s["meshes"]["Body"]
    s.setdefault("exterior_check", {})["dark"] = {"slot": dark["slot"], "uv": dark["uv"]}
    et = b.get("extra_tris"); et = et if isinstance(et, list) else [et] if et else []
    et = [e for e in et if os.path.normpath(e.get("file", "")) not in (os.path.normpath(fill_path), os.path.normpath(frit_path))]
    if with_fix:
        et.append({"file": fill_path.replace(os.sep, "/"), "slot": dark["slot"], "uv": dark["uv"]})
        et.append({"file": frit_path.replace(os.sep, "/"), "slot": dark["slot"], "uv": dark["uv"]})
        s["fix_tris"] = fix_path.replace(os.sep, "/"); b.pop("fix_tris", None)
        s["lining"] = {"slot": dark["slot"], "uv": dark["uv"], "z_min": LINE_Z, "inset": 0.3}
    else:
        b.pop("fix_tris", None); s.pop("fix_tris", None); s.pop("lining", None)
    if et: b["extra_tris"] = et
    else: b.pop("extra_tris", None)
    json.dump(s, open(sp_path, "w"), indent=1)

bk = sp_path.replace(".json", ".before_extfix.json")
if not os.path.exists(bk):
    open(bk, "w").write(open(sp_path).read())
# 1b: cabin fitted inside the shell by moving vertices (no triangle deletion): drop_outside_shell off, clamp in Blender
moves_path = os.path.join("cars", "fix", car + "_moves.json")
set_spec(False)
s_ = json.load(open(sp_path)); b_ = s_["meshes"]["Body"]
if "drop_outside_shell" in b_:
    b_["drop_outside_shell_replaced"] = b_.pop("drop_outside_shell")
# old inner skins (reversed dark copies without orientation check) turned inverted MW faces into black triangles on the
# paint (C6 hatch corner, Viper/Cayman windows): the lining replaces them
for m__ in s_["meshes"].values():
    if "inner_skin" in m__: m__["inner_skin_replaced"] = m__.pop("inner_skin")
    et__ = m__.get("extra_tris"); et__ = et__ if isinstance(et__, list) else [et__] if et__ else []
    old__ = [e for e in et__ if os.path.basename(e.get("file", "")).endswith(("_body.json", "_corner.json"))]
    if old__:
        m__["extra_tris_replaced"] = old__; m__["extra_tris"] = [e for e in et__ if e not in old__]
s_.pop("vertex_moves", None); json.dump(s_, open(sp_path, "w"), indent=1)
run([PY, "tools/ps_to_mt.py", sp_path])
od = os.path.expanduser(json.load(open(sp_path))["out_dir"])
if True:   # always: also writes the shell-face orientation used by the lining (MW-only cars too)
    print(run([PY, "tools/blender_shell_clamp.py", sp_path, os.path.join(root, moves_path), "--margin", str(opt("--margin", 0.6))]).strip())
    s_ = json.load(open(sp_path)); s_["vertex_moves"] = moves_path.replace(os.sep, "/"); json.dump(s_, open(sp_path, "w"), indent=1)
# 2: clamped body -> seam seals + frit; lining from the beltline (lowest glass - 3 cm)
run([PY, "tools/ps_to_mt.py", sp_path])
import numpy as _np
_G = _np.array([p for s__ in json.load(open(os.path.join(od, "Body.json")))["slots"] if s__["slot"] in ("Glass", "Window", "Windows") for p in s__["positions"]], float)
LINE_Z = -50.0   # whole body: door cavities and the floor seen down past the glass edges must be dark too
print("lining from z", LINE_Z)
def seal_(mesh_json, out_):
    # flat ribbon in the glass plane, then every point outside the body shell pulled 0.3 cm inside it (a fixed inward
    # tuck left glass/pillar slits on the 997; a flat ribbon alone poked black teeth out at the Viper's glass corners)
    print(run([PY, "tools/glass_frit.py", mesh_json, out_, str(opt("--seal", 2.5)), "--seal", "--flat"]).strip().splitlines()[-1])
    print(run([PY, "tools/blender_shell_clamp.py", sp_path, out_ + ".moves", "--margin", "0.3", "--seal", out_]).strip())
seal_(os.path.join(od, "Body.json"), os.path.join(root, fill_path))
frit_path = os.path.join("cars", "fill", car + "_frit.json")
bsg_ = json.load(open(sp_path)).get("exterior_check", {}).get("back_side_glass")
bs_ = (["--back-side"] + sum((["--back-x" + k_[2:], str(bsg_[k_])] for k_ in ("x_max", "x_min") if isinstance(bsg_, dict) and k_ in bsg_), [])) if bsg_ else []
print(run([PY, "tools/glass_frit.py", os.path.join(od, "Body.json"), os.path.join(root, frit_path), str(opt("--frit", 8.0))] + bs_).strip().splitlines()[-1])
# door meshes (Zino-type bases keep the door glass there): their own seal ribbons
door_fills = {}
for fn_ in sorted(os.listdir(od)):
    if fn_.startswith("Door") and fn_.endswith(".json"):
        dj = json.load(open(os.path.join(od, fn_)))
        if json.load(open(sp_path))["meshes"].get(fn_[:-5], {}).get("placeholder"): continue   # hidden door (R34)
        if any(x["slot"] in ("Glass", "Window", "Windows") and len(x["positions"]) > 9 for x in dj["slots"]):
            fp_ = os.path.join("cars", "fill", "%s_%s_glass.json" % (car, fn_[:-5]))
            seal_(os.path.join(od, fn_), os.path.join(root, fp_))
            door_fills[fn_[:-5]] = fp_
s_ = json.load(open(sp_path))
for m_, fp_ in door_fills.items():
    md_ = s_["meshes"].get(m_)
    if md_ is None: continue
    et_ = md_.get("extra_tris"); et_ = et_ if isinstance(et_, list) else [et_] if et_ else []
    et_ = [e for e in et_ if os.path.normpath(e.get("file", "")) != os.path.normpath(fp_)]
    et_.append({"file": fp_.replace(os.sep, "/"), "slot": dark["slot"], "uv": dark["uv"]}); md_["extra_tris"] = et_
json.dump(s_, open(sp_path, "w"), indent=1)
# 3: iterate fixes
if "--keep-fix" not in args and os.path.exists(os.path.join(root, fix_path)):
    os.remove(os.path.join(root, fix_path))
set_spec(True)
prev = -1
for k in range(opt("--rounds", 4)):
    run([PY, "tools/ps_to_mt.py", sp_path])
    out = run([PY, "tools/check_exterior.py", sp_path, "--write", fix_path, "--res", "360", "--views", "16", "--min", "1"])
    ext = [l for l in out.splitlines() if l.startswith("EXT")][0]
    n = sum(len(v.get(w, [])) for m, v in json.load(open(os.path.join(root, fix_path))).items() if m != "_dark" for w in ("drop", "double", "skin", "darken", "flip"))
    print("round %d: %s | fix entries %d" % (k + 1, ext, n))
    for l in out.splitlines():
        if l.strip().startswith(("A_", "B_", "pure", "gap rays")): print("   ", l.strip())
    if n == prev:
        break
    prev = n
run([PY, "tools/ps_to_mt.py", sp_path])
print(run([PY, "tools/check_exterior.py", sp_path, "--res", "360", "--views", "16"]).strip().splitlines()[3])
