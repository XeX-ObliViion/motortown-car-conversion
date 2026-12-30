"""Textured driver's-eye render of a converted car in Blender (Workbench, back faces culled like the game, masked decals
alpha-clipped): checks cabin fixes before a game build. Uses the mesh JSONs + car.json textures of the build dir.
usage: python blender_view.py <cars/spec.json> <out.png> [yaw] [pitch] [fov] [--eye x,y,z] [--res 1600x900]
       yaw: + = to the right (MT frame), pitch: + = up, fov: horizontal degrees. Several views: yaw,pitch,fov;... as one arg"""
import json, os, subprocess, sys, tempfile

BLENDER = os.environ.get("BLENDER", r"D:\SSD GANG\tools\blender-4.5.16-windows-x64\blender.exe")

BL = r'''
import bpy, bmesh, json, sys, math, os
from mathutils import Vector, Euler, Matrix
a = sys.argv[sys.argv.index("--") + 1:]
job = json.load(open(a[0]))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = os.environ.get("BV_LIGHT", "FLAT"); sh.color_type = "TEXTURE"; sh.show_backface_culling = True
sc.display.shading.background_type = "VIEWPORT" if hasattr(sh, "background_type") else None
sc.render.resolution_x, sc.render.resolution_y = job["res"]
sc.render.film_transparent = False
world = bpy.data.worlds.new("w"); world.color = (1.0, 0.0, 1.0) if os.environ.get("BV_BG") else (0.58, 0.74, 0.9); sc.world = world
mats = {}
def mat(slot):
    if slot in mats: return mats[slot]
    m = bpy.data.materials.new(slot); m.use_nodes = True; m.use_backface_culling = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    tex = job["tex"].get(slot)
    col = job["flat"].get(slot)
    hl = [h for h in os.environ.get("BV_HILITE", "").split(",") if h]   # BV_HILITE=Signal_,ReverseLamp: paint those slots solid green (lamp mapping checks)
    if any(slot.startswith(h) for h in hl):
        tex, col = None, (0, 255, 0)
    if tex and os.path.exists(tex):
        im = bpy.data.images.load(tex, check_existing=True)
        if slot not in job["masked"]:
            im.alpha_mode = "NONE"   # the game ignores alpha on opaque slots (AC Supra INT_AO is RGBA 0,0,0,0 = black)
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = im
        nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
        if slot in job["masked"]:
            nt.links.new(tn.outputs["Alpha"], bsdf.inputs["Alpha"])
            m.blend_method = "CLIP" if hasattr(m, "blend_method") else None
    elif slot in ("Glass", "Window", "Windows") and os.environ.get("BV_GLASS"):
        bsdf.inputs["Base Color"].default_value = (0.25, 0.42, 0.4, 0.35)    # tinted see-through glass like the game
        m.blend_method = "BLEND"; m.use_backface_culling = False
        m.diffuse_color = (0.25, 0.42, 0.4, 0.35); mats[slot] = m; return m
    elif col:
        bsdf.inputs["Base Color"].default_value = (col[0] / 255, col[1] / 255, col[2] / 255, 1)
    else:
        bsdf.inputs["Base Color"].default_value = (0.45, 0.45, 0.45, 1)   # no texture found: neutral grey (magenta hid as sky)
    m.diffuse_color = bsdf.inputs["Base Color"].default_value
    mats[slot] = m; return m
for mesh in job["meshes"]:
    d = json.load(open(mesh["path"]))
    M = Matrix.Identity(4)
    if mesh.get("loc"):
        M = Matrix.Translation(Vector(mesh["loc"])) @ Euler([math.radians(v) for v in mesh["rot_xyz"]], "XYZ").to_matrix().to_4x4()
    for sl in d["slots"]:
        if sl["slot"] in job["skip"] or not sl["positions"]: continue
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        P, U = sl["positions"], sl["uvs"]
        NRM = sl.get("normals") if os.environ.get("BV_NORMALS") else None; lnor = []   # BV_NORMALS=1: shade with the file's normals (as in game)
        for i in range(0, len(P), 3):
            # MT (left-handed, y right) -> Blender: y negated; reversed winding keeps the facing
            vs = [bm.verts.new(M @ Vector((P[i + j][0], P[i + j][1], P[i + j][2]))) for j in (0, 2, 1)]
            try: f = bm.faces.new(vs)
            except ValueError: continue
            for lp, j in zip(f.loops, (0, 2, 1)):
                lp[uvl].uv = (U[i + j][0], U[i + j][1])
                if NRM: lnor.append((NRM[i + j][0], -NRM[i + j][1], NRM[i + j][2]))
        for v in bm.verts: v.co.y = -v.co.y
        bm.normal_update()
        me = bpy.data.meshes.new(sl["slot"]); bm.to_mesh(me); bm.free()
        if NRM and len(lnor) == len(me.loops):
            for pg in me.polygons: pg.use_smooth = True
            me.normals_split_custom_set(lnor)
        me.materials.append(mat(sl["slot"]))
        ob = bpy.data.objects.new(mesh["name"] + ":" + sl["slot"], me); sc.collection.objects.link(ob)
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
cam.clip_start = 1; cam.clip_end = 5000; cam.sensor_fit = "HORIZONTAL"
e = job["eye"]
for k, (yaw, pitch, fov, out) in enumerate(job["views"]):
    cam.angle = math.radians(fov)
    co.location = (e[0], -e[1], e[2])
    # Blender camera looks down -Z; aim it forward (+X) then yaw (MT + = right = Blender -Z rotation) and pitch
    co.rotation_euler = Euler((math.radians(90 + pitch), 0, math.radians(-90 - yaw)), "XYZ")
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("VIEW", out)
'''


def main():
    args = [x for x in sys.argv[1:]]
    spec = json.load(open(args[0])); out = args[1]
    opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
    od = os.path.expanduser(spec["out_dir"]); build = os.path.dirname(od)
    car = json.load(open(os.path.join(build, "car.json")))
    tex = dict(car.get("textures", {}))
    for k, v in list(tex.items()):            # slots are referenced with and without the Tex_ prefix
        tex.setdefault(k[4:] if k.startswith("Tex_") else "Tex_" + k, v)
    gl = [k for k in tex if k.endswith(("LOD0", "DIALS", "GAUGE", "GAUGES")) and "GLOW" not in k]
    es_ = spec.get("emissive_slots", {}).get("Gauges", {})
    if es_.get("texture_slot") in tex:                    # the cluster slot draws its source texture
        tex["Gauges"] = tex[es_["texture_slot"]]
    elif gl:
        tex.setdefault("Gauges", tex[gl[0]])
    for k in list(tex):
        pass
    d_sw = {}
    for m_ in ("Body", "SteeringWheel"):
        p_ = os.path.join(od, m_ + ".json")
        for sl in (json.load(open(p_))["slots"] if os.path.exists(p_) else []):
            if sl["slot"] not in tex and "_SW_" in sl["slot"]:   # wheel slots reuse the cabin texture of that material
                base = sl["slot"].replace("_SW_", "_")
                if base in tex:
                    tex[sl["slot"]] = tex[base]
    eye = [float(v) for v in opt("--eye").split(",")] if opt("--eye") else spec["blueprint"]["cockpit_camera"]
    meshes = []
    for n in ["Body", "Door_L", "Door_R", "Door_Left", "Door_Right", "SideMirror_L", "SideMirror_R"] + [m for m in spec["meshes"] if m.startswith(("Door", "Hood"))] + [f[:-5] for f in sorted(os.listdir(od)) if f.startswith("Aero_") and ("KIT00" in f or "_STOCK" in f) and f.endswith(".json")]:   # stock kit parts: exterior views
        p = os.path.join(od, n + ".json")
        if os.path.exists(p) and not any(m["name"] == n for m in meshes):
            ws_ = next((x["loc"] for x in spec.get("sockets", {}).get("Body", []) if x["name"] == "RearWing"), None)
            meshes.append({"name": n, "path": p, **({"loc": ws_, "rot_xyz": [0, 0, 0]} if ws_ and n.startswith("Aero_RearWing") else {})})
    for i_, xf_ in enumerate(os.environ.get("BV_EXTRA", "").split(";") if os.environ.get("BV_EXTRA") else []):   # extra car-space mesh json files (placed mirror glass)
        meshes.append({"name": "Extra%d" % i_, "path": xf_})
    sw = os.path.join(od, "SteeringWheel.json")
    if os.path.exists(sw):
        sock = next((x for x in spec.get("sockets", {}).get("Body", []) if x["name"] == "SteeringWheel"), None)
        if sock:   # socket rot [pitch, yaw, roll] (UE): pitch about Y; the y flip in Blender negates it
            meshes.append({"name": "SW", "path": sw, "loc": sock["loc"], "rot_xyz": [float(os.environ.get("BV_STEER", 0)), sock["rot"][0], 0]})
    views = []
    rest = [a for a in args[2:] if not a.startswith("--")]
    rest = [a for i, a in enumerate(args[2:]) if not a.startswith("--") and not (i > 0 and args[2:][i - 1].startswith("--"))]
    if rest and ";" in rest[0] or (rest and "," in rest[0]):
        for i, v in enumerate(rest[0].split(";")):
            y, p_, f = [float(x) for x in v.split(",")]
            views.append([y, p_, f, out.replace(".png", "_%d.png" % i)])
    else:
        y = float(rest[0]) if len(rest) > 0 else 0; p_ = float(rest[1]) if len(rest) > 1 else -12
        f = float(rest[2]) if len(rest) > 2 else 80
        views.append([y, p_, f, out])
    res = [int(v) for v in opt("--res", "1600x900").split("x")]
    flat = {"Paint": (200, 90, 30), "Bottom": (30, 30, 32), "Trim": (160, 160, 165), "Mirror": (120, 200, 255),
            "NeedleGlow": (220, 30, 20)}
    job = {"meshes": meshes, "tex": tex, "flat": flat, "masked": spec.get("masked_texture_slots", []),
           "skip": [] if os.environ.get("BV_GLASS") else ["Glass", "Window", "Windows", "Mirror", "LampGlass"], "eye": eye, "views": views, "res": res}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(job, f)
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as g:
        g.write(BL)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", g.name, "--", f.name], capture_output=True, text=True)
    os.unlink(f.name); os.unlink(g.name)
    done = [l for l in r.stdout.splitlines() if l.startswith("VIEW")]
    if not done:
        raise SystemExit("blender_view failed:\n" + r.stdout[-2500:] + r.stderr[-2500:])
    for l in done:
        print(l)


if __name__ == "__main__":
    main()
