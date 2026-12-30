"""Black frit band behind every window (real cars: ceramic band on the inside of the glass edge). Blender insets each
glass island by `width` cm; the rim faces between the glass edge and the inset loop become a dark two-sided band
0.4 cm behind the glass (toward the car centre). Closes the see-through strips at the glass borders that the exterior
check found on the MW cars (rear glass over an empty engine bay, windscreen base, roof rails; user 2026-11-26).
usage: python blender_frit.py <meshes/Body.json> <out.json> [width=6] [--glass Glass,Window] [--depth 0.4] [--outset]
       --outset: seal band grown outward from every window edge (all windows), e.g. width 2.5
out.json: {"positions", "normals"} -> ps_to_mt extra_tris {file, slot (dark), uv}"""
import json, os, subprocess, sys, tempfile

BLENDER = os.environ.get("BLENDER", r"D:\SSD GANG\tools\blender-4.5.16-windows-x64\blender.exe")
BL = r'''
import bpy, bmesh, json, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
job = json.load(open(a[0]))
bm = bmesh.new()
for t in job["tris"]:
    try: bm.faces.new([bm.verts.new(p) for p in t])
    except ValueError: pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.05)
bm.faces.ensure_lookup_table()
seen, islands = set(), []
for f in bm.faces:
    if f.index in seen: continue
    st, isl = [f], []; seen.add(f.index)
    while st:
        g = st.pop(); isl.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen: seen.add(h.index); st.append(h)
    islands.append(isl)
out = []
cen = Vector(job["centre"])
for isl in islands:
    if len(isl) < 2: continue
    an = sum((f.normal * f.calc_area() for f in isl), Vector()); 
    if an.length < 1e-6 or (not job["outset"] and abs(an.normalized().y) > job["max_side"]): continue   # side windows: no frit
    if job["outset"]:
        # seal band grown OUT of the glass edge in the glass plane (rubber seal tucked under the window frame)
        ist = set(f.index for f in isl); out_dir = {}
        bedges = [e for f in isl for e in f.edges if sum(1 for h in e.link_faces if h.index in ist) == 1]
        for e in bedges:
            f = next(h for h in e.link_faces if h.index in ist)
            a_, b_ = e.verts[0].co, e.verts[1].co
            od = (b_ - a_).cross(f.normal).normalized()
            if od.dot(f.calc_center_median() - (a_ + b_) / 2) > 0: od = -od      # away from the glass
            for v in e.verts: out_dir[v.index] = out_dir.get(v.index, Vector()) + od
        for e in bedges:
            f = next(h for h in e.link_faces if h.index in ist)
            n = f.normal.copy()
            if n.dot(cen - f.calc_center_median()) < 0: n = -n
            p0, p1 = e.verts[0].co, e.verts[1].co
            q0 = p0 + out_dir[e.verts[0].index].normalized() * job["width"]; q1 = p1 + out_dir[e.verts[1].index].normalized() * job["width"]
            quad = [p + n * job["depth"] for p in (p0, p1, q1, q0)]
            for tri in ((quad[0], quad[1], quad[2]), (quad[0], quad[2], quad[3])):
                out.append([list(v) for v in tri]); out.append([list(v) for v in (tri[0], tri[2], tri[1])])
        continue
    r = bmesh.ops.inset_region(bm, faces=isl, thickness=job["width"], depth=0.0, use_even_offset=True, use_boundary=True)
    rim = [f for f in r["faces"]]
    for f in rim:
        vs = [v.co.copy() for v in f.verts]
        c = sum(vs, Vector()) / len(vs)
        n = f.normal.copy()
        inward = (cen - c)
        if n.dot(inward) < 0: n = -n                        # push toward the car centre
        vs = [v + n * job["depth"] for v in vs]
        for i in range(1, len(vs) - 1):
            tri = [vs[0], vs[i], vs[i + 1]]
            out.append([list(v) for v in tri]); out.append([list(v) for v in (tri[0], tri[2], tri[1])])
json.dump(out, open(a[1], "w"))
print("FRIT %d islands %d triangles" % (len(islands), len(out)))
'''

if __name__ == "__main__":
    args = sys.argv[1:]
    opt = lambda k, d: args[args.index(k) + 1] if k in args else d
    src, dst = args[0], args[1]
    width = float(args[2]) if len(args) > 2 and not args[2].startswith("--") else 6.0
    gl = opt("--glass", "Glass,Window,Windows").split(",")
    tris = []
    for s in json.load(open(src))["slots"]:
        if s["slot"] in gl:
            P = s["positions"]; tris += [P[i:i + 3] for i in range(0, len(P) - 2, 3)]
    td = tempfile.mkdtemp(); jp, sp, rp = (os.path.join(td, n) for n in ("j.json", "s.py", "r.json"))
    json.dump({"tris": tris, "width": width, "depth": float(opt("--depth", 0.4)), "centre": [0, 0, 70], "max_side": float(opt("--max-side", 0.5)), "outset": "--outset" in args}, open(jp, "w"))
    open(sp, "w").write(BL)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", sp, "--", jp, rp], capture_output=True, text=True)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith("FRIT")) or r.stdout[-2000:] + r.stderr[-2000:])
    T = json.load(open(rp)); nrm = []
    for t in T:
        u = [t[1][k] - t[0][k] for k in range(3)]; v = [t[2][k] - t[0][k] for k in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        l = sum(x * x for x in n) ** 0.5 or 1; nrm += [[x / l for x in n]] * 3
    json.dump({"positions": [p for t in T for p in t], "normals": nrm}, open(dst, "w"))
    print("wrote %s (%d tris)" % (dst, len(T)))
