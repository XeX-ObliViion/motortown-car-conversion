"""Fill small holes in a car's paint shell with smooth surface in Blender (user 2026-11-27, C6 roof/pillar corner:
"smooth it out with blender" - colouring the faces behind a hole never hid it).
Loads the given slots of a built Body.json inside a sphere, welds by position, fills every closed boundary loop whose
centre is inside one of the boxes (|y| boxes, both sides) and that has <= max_edges edges, subdivides the fill, relaxes
the new interior vertices (boundary pinned to the existing shell), orients each new face outward (away from the car's
centre line at the face's height) and writes the new faces only -> spec extra_tris {file, slot: Paint}.
usage: python blender_hole_patch.py <Body.json> <out.json> '{"slots": ["Paint"], "boxes": [[x0,|y|0,z0,x1,|y|1,z1]],
       "max_edges": 40, "subdiv": 2, "smooth": 20}'"""
import json, os, subprocess, sys, tempfile

BLENDER = os.environ.get("BLENDER", r"D:\SSD GANG\tools\blender-4.5.16-windows-x64\blender.exe")

BL = r'''
import bpy, bmesh, json, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
src, dst, opts = a[0], a[1], json.loads(a[2])
B = json.load(open(src))
boxes = opts["boxes"]
def in_box(c):
    return any(b[0] <= c[0] <= b[3] and b[1] <= abs(c[1]) <= b[4] and b[2] <= c[2] <= b[5] for b in boxes)
pad = 15.0
lo = [min(b[0] for b in boxes) - pad, min(b[2] for b in boxes) - pad]
hi = [max(b[3] for b in boxes) + pad, max(b[5] for b in boxes) + pad]
verts, faces, vid = [], [], {}
def key(p): return tuple(round(c / 0.02) for c in p)
for sl in B["slots"]:
    if sl["slot"] not in opts["slots"]: continue
    P = sl["positions"]
    for i in range(0, len(P), 3):
        t = P[i:i + 3]; cx = sum(p[0] for p in t) / 3; cz = sum(p[2] for p in t) / 3
        if not (lo[0] <= cx <= hi[0] and lo[1] <= cz <= hi[1]): continue
        f = []
        for p in t:
            k = key(p)
            if k not in vid: vid[k] = len(verts); verts.append(tuple(p))
            f.append(vid[k])
        if len(set(f)) == 3: faces.append(f)
me = bpy.data.meshes.new("shell"); me.from_pydata(verts, [], faces); me.update()
bm = bmesh.new(); bm.from_mesh(me)
bm.edges.ensure_lookup_table()
# boundary loops
bnd = [e for e in bm.edges if e.is_boundary]
seen, loops = set(), []
for e in bnd:
    if e in seen: continue
    loop = [e]; seen.add(e); grow = True
    while grow:
        grow = False
        for v in (loop[-1].verts[0], loop[-1].verts[1], loop[0].verts[0], loop[0].verts[1]):
            for e2 in v.link_edges:
                if e2.is_boundary and e2 not in seen:
                    seen.add(e2); loop.append(e2); grow = True
    loops.append(loop)
old = set(bm.faces)
filled = 0
for L in loops:
    vs = {v for e in L for v in e.verts}
    c = sum((v.co for v in vs), Vector()) / len(vs)
    closed = all(sum(1 for e in v.link_edges if e in L) == 2 for v in vs)
    if closed and len(L) <= opts.get("max_edges", 40) and in_box(c):
        r = bmesh.ops.holes_fill(bm, edges=L, sides=len(L)); filled += 1
new = [f for f in bm.faces if f not in old]
print("HOLES filled", filled, "new faces", len(new))
if new:
    bmesh.ops.triangulate(bm, faces=new)
    new = [f for f in bm.faces if f not in old]
    pinned = {v for f in old for v in f.verts}
    for _ in range(opts.get("subdiv", 2)):
        ed = list({e for f in new for e in f.edges if not all(v in pinned for v in e.verts) or all(fl in new for fl in e.link_faces)})
        bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if f not in old])
        new = [f for f in bm.faces if f not in old]
    free = list({v for f in new for v in f.verts if v not in pinned})
    for _ in range(opts.get("smooth", 20)):
        bmesh.ops.smooth_vert(bm, verts=free, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
out_p, out_n = [], []
for f in new:
    t = [v.co.copy() for v in f.verts]
    n = (t[1] - t[0]).cross(t[2] - t[0])
    if n.length < 1e-9: continue
    n.normalize(); c = (t[0] + t[1] + t[2]) / 3
    outv = Vector((0.0, 1.0 if c.y >= 0 else -1.0, 1.0)).normalized()
    if n.dot(outv) < 0: t = [t[0], t[2], t[1]]; n = -n
    for p in t: out_p.append([round(p.x, 4), round(p.y, 4), round(p.z, 4)]); out_n.append([round(n.x, 4), round(n.y, 4), round(n.z, 4)])
json.dump({"positions": out_p, "normals": out_n}, open(dst, "w"))
print("PATCH faces", len(out_p) // 3)
'''


def main():
    src, dst, opts = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "{}"
    fd, scr = tempfile.mkstemp(suffix=".py"); os.close(fd); open(scr, "w").write(BL)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", scr, "--", src, dst, opts], capture_output=True, text=True)
    os.remove(scr)
    lines = [l for l in r.stdout.splitlines() if l.startswith(("HOLES", "PATCH"))]
    print("\n".join(lines) or r.stdout[-1500:] + r.stderr[-1500:])


if __name__ == "__main__":
    main()
