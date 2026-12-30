"""Smooth a converted mesh JSON in Blender: weld by position, Catmull-Clark subdivision (UVs kept), smooth-by-angle
normals, triangulate, write back. For low-poly source parts the user sees close up (MW Diablo AC wheel looked polygonal,
Viper/C6/Cayman wheel + shifter shards; user 2026-11-26).
usage: python smooth_mesh.py <mesh.json> '{"subdiv": 1, "angle": 50, "slots": [..optional..]}'
       spec key smooth_meshes {"SteeringWheel": {...}} runs it from ps_to_mt after the extract step."""
import json, os, subprocess, sys, tempfile

BLENDER = os.environ.get("BLENDER", r"D:\SSD GANG\tools\blender-4.5.16-windows-x64\blender.exe")

BL_SCRIPT = r'''
import bpy, bmesh, json, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
src, opts = a[0], json.loads(a[1])
d = json.load(open(src))
out = []
for sl in d["slots"]:
    P, U, N = sl["positions"], sl["uvs"], sl["normals"]
    if (opts.get("slots") and sl["slot"] not in opts["slots"]) or len(P) < 9:
        out.append(sl); continue
    # winding convention of the source data vs its stored normals (Blender's normals follow the right-hand rule)
    agree = 0
    for i in range(0, min(len(P), 3000), 3):
        e1 = Vector(P[i + 1]) - Vector(P[i]); e2 = Vector(P[i + 2]) - Vector(P[i])
        agree += 1 if e1.cross(e2).dot(Vector(N[i]) + Vector(N[i + 1]) + Vector(N[i + 2])) >= 0 else -1
    sign = 1.0 if agree >= 0 else -1.0
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    vid = {}
    def V(p):
        k = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
        if k not in vid:
            vid[k] = bm.verts.new(p)
        return vid[k]
    for i in range(0, len(P), 3):
        vs = [V(P[i + j]) for j in range(3)]
        if len(set(vs)) < 3:
            continue
        try:
            f = bm.faces.new(vs)
        except ValueError:      # duplicate face (layered decals): keep the first
            continue
        for lp, j in zip(f.loops, range(3)):
            lp[uvl].uv = (U[i + j][0], U[i + j][1])
    me = bpy.data.meshes.new(sl["slot"]); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(sl["slot"], me); bpy.context.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    if opts.get("subdiv", 1) > 0:
        m = ob.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = int(opts.get("subdiv", 1))
        m.uv_smooth = "PRESERVE_BOUNDARIES"; m.boundary_smooth = "PRESERVE_CORNERS"
    dg = bpy.context.evaluated_depsgraph_get()
    em = ob.evaluated_get(dg).to_mesh()
    bm = bmesh.new(); bm.from_mesh(em); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me2 = bpy.data.meshes.new(sl["slot"] + "_t"); bm.to_mesh(me2); bm.free()
    ob2 = bpy.data.objects.new(sl["slot"] + "_t", me2); bpy.context.collection.objects.link(ob2)
    ang = math.radians(opts.get("angle", 50))
    for p in me2.polygons:
        p.use_smooth = True
    # sharp edges above the angle keep crisp creases (spoke edges), the rest shades smooth
    bm = bmesh.new(); bm.from_mesh(me2)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.link_faces[0].normal.angle(e.link_faces[1].normal, 0) > ang:
            e.smooth = False
    bm.to_mesh(me2); bm.free()
    cn = me2.corner_normals
    uvd = me2.uv_layers[0].data if me2.uv_layers else None
    pos, nor, uvs = [], [], []
    for poly in me2.polygons:
        for li in poly.loop_indices:
            vi = me2.loops[li].vertex_index
            pos.append(list(me2.vertices[vi].co)); nor.append([c * sign for c in cn[li].vector])
            uvs.append(list(uvd[li].uv) if uvd else [0.0, 0.0])
    out.append({"slot": sl["slot"], "positions": pos, "normals": nor, "uvs": uvs})
    print("SMOOTH %s: %d -> %d tris" % (sl["slot"], len(P) // 3, len(pos) // 3))
d["slots"] = out
json.dump(d, open(src, "w"))
'''


def smooth(path, opts):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(BL_SCRIPT)
    try:
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", f.name, "--", path, json.dumps(opts)],
                           capture_output=True, text=True)
    finally:
        os.unlink(f.name)
    lines = [l for l in r.stdout.splitlines() if l.startswith("SMOOTH")]
    if r.returncode or not lines:
        raise SystemExit("blender smooth failed on %s:\n%s\n%s" % (path, r.stdout[-1500:], r.stderr[-1500:]))
    for l in lines:
        print(" ", os.path.basename(path), l)


if __name__ == "__main__":
    smooth(sys.argv[1], json.loads(sys.argv[2]) if len(sys.argv) > 2 else {})
