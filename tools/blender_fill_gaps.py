"""Close see-through slits in a built mesh with Blender: inside each box, the open (boundary) edges of one surface are
stitched to the nearest open edge of a DIFFERENT surface (e.g. door glass edge -> pillar trim) across a gap of at most
max_gap cm. Each stitch is a thin two-sided strip lying in the slit, so it reads as a seal from inside and outside
(axis-aligned plug boxes showed as black teeth along the C6 A-pillar, user 2026-11-26).
usage: python blender_fill_gaps.py <meshes/Body.json> <out.json> "x0,y0,z0,x1,y1,z1[,gap[,paint]];..." [max_gap=2.5] [--mirror-y]
       [--glass Glass,Window --ext "Paint,Bottom,..."|"*"]  glass mode: only glass edges -> body edges (window seams; no
       cabin faces involved, no hole fill: cabin stitches made shards, 2026-11-26)
out.json: {"positions": [...], "normals": [...]} triangles in the mesh frame; ps_to_mt mesh option
`extra_tris {file, slot, slot_out?, uv}` appends them (slot_out: the outward-facing copies)."""
import json, os, subprocess, sys, tempfile

BLENDER = os.environ.get("BLENDER", r"D:\SSD GANG\tools\blender-4.5.16-windows-x64\blender.exe")

BL = r'''
import bpy, bmesh, json, sys
from mathutils import Vector
from mathutils.geometry import intersect_point_line
a = sys.argv[sys.argv.index("--") + 1:]
job = json.load(open(a[0]))
boxes, gap = job["boxes"], job["max_gap"]
inb = lambda p, b: all(b[k] - 3 <= p[k] <= b[k + 3] + 3 for k in range(3))
bm = bmesh.new()
cl = bm.faces.layers.int.new("cls")
for ti, t in enumerate(job["tris"]):
    vs = [bm.verts.new(p) for p in t]
    try: f_ = bm.faces.new(vs); f_[cl] = job.get("cls", [0] * len(job["tris"]))[ti]
    except ValueError: pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.05)
bm.faces.ensure_lookup_table()
# surfaces = face islands
isl, n = {}, 0
for f in bm.faces:
    if f.index in isl: continue
    st = [f]; isl[f.index] = n
    while st:
        g = st.pop()
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in isl: isl[h.index] = n; st.append(h)
    n += 1
bnd = [e for e in bm.edges if len(e.link_faces) == 1]
out = []
for b in boxes:
    eb = [e for e in bnd if inb((e.verts[0].co + e.verts[1].co) / 2, b)]
    GM = job.get("glass_mode")
    for e in eb:
        if GM and e.link_faces[0][cl] != 1: continue          # glass mode: start from glass edges only
        me = isl[e.link_faces[0].index]
        p0, p1 = e.verts[0].co, e.verts[1].co
        best = None
        for o in eb:
            if isl[o.link_faces[0].index] == me: continue
            if GM and o.link_faces[0][cl] != 2: continue      # ...and stitch to body (exterior) edges only
            q0, q1 = o.verts[0].co, o.verts[1].co
            c0 = intersect_point_line(p0, q0, q1); c1 = intersect_point_line(p1, q0, q1)
            pr = []
            for p, (c, f) in ((p0, c0), (p1, c1)):
                f = min(1.0, max(0.0, f)); c = q0.lerp(q1, f); pr.append(c)
            d = max((p0 - pr[0]).length, (p1 - pr[1]).length)
            if d < (b[6] if len(b) > 6 else gap) and (best is None or d < best[0]): best = (d, pr)
        if best and best[0] > 0.02:
            A, B, C, D = p0, p1, best[1][1], best[1][0]
            for tri in ((A, B, C), (A, C, D)):
                nrm = (tri[1] - tri[0]).cross(tri[2] - tri[0])
                if nrm.length < 1e-6: continue
                out.append([list(v) for v in tri]); out.append([list(v) for v in (tri[0], tri[2], tri[1])])
# holes inside ONE surface (closed boundary loops in a box) -> Blender's hole fill
eb = [e for e in bnd if any(inb((e.verts[0].co + e.verts[1].co) / 2, b) for b in boxes)]
res = {"faces": []} if job.get("glass_mode") else bmesh.ops.holes_fill(bm, edges=eb, sides=60)
for f in res["faces"]:
    vs = [v.co.copy() for v in f.verts]
    for i in range(1, len(vs) - 1):
        tri = (vs[0], vs[i], vs[i + 1])
        out.append([list(v) for v in tri]); out.append([list(v) for v in (tri[0], tri[2], tri[1])])
json.dump(out, open(a[1], "w"))
print("FILL %d triangles" % len(out))
'''

if __name__ == "__main__":
    src, dst, bx = sys.argv[1], sys.argv[2], sys.argv[3]
    gap = float(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else 2.5
    boxes = [[float(v) for v in s.split(",")] for s in bx.split(";")]
    if "--mirror-y" in sys.argv:
        boxes += [[b[0], -b[4], b[2], b[3], -b[1], b[5]] + b[6:] for b in boxes]   # keeps gap/paint
    opt_ = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    gl_ = opt_("--glass"); ex_ = opt_("--ext")
    tris = []; cls = []
    for s in json.load(open(src))["slots"]:
        P = s["positions"]
        c_ = (1 if s["slot"] in gl_.split(",") else 2 if (s["slot"] in ex_.split(",") or ex_ == "*" and not s["slot"].startswith("Tex_AC")) else 0) if gl_ else 0
        for i in range(0, len(P), 3):
            c = [sum(P[i + j][k] for j in range(3)) / 3 for k in range(3)]
            if any(all(b[k] - 6 <= c[k] <= b[k + 3] + 6 for k in range(3)) for b in boxes):
                tris.append(P[i:i + 3]); cls.append(c_)
    td = tempfile.mkdtemp()
    job, scr, raw = os.path.join(td, "job.json"), os.path.join(td, "fill.py"), os.path.join(td, "out.json")
    json.dump({"tris": tris, "boxes": boxes, "max_gap": gap, "cls": cls, "glass_mode": bool(gl_)}, open(job, "w")); open(scr, "w").write(BL)
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", scr, "--", job, raw], capture_output=True, text=True)
    print("\n".join(l for l in r.stdout.splitlines() if l.startswith("FILL")) or r.stdout[-2000:] + r.stderr[-2000:])
    T = json.load(open(raw))
    nrm = []
    for t in T:
        u = [t[1][k] - t[0][k] for k in range(3)]; v = [t[2][k] - t[0][k] for k in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        l = sum(x * x for x in n) ** 0.5 or 1; nrm += [[x / l for x in n]] * 3
    # outward = the copy whose normal points away from the car's centreline (seen from outside: body colour)
    # and only in boxes flagged paint (8th value 1: a body-coloured pillar; A-pillar trims inside the glass stay dark)
    pb = [b for b in boxes if len(b) > 7 and b[7]]
    inb_ = lambda c: any(all(b[k] - 3 <= c[k] <= b[k + 3] + 3 for k in range(3)) for b in pb)
    sgn = lambda t: 1.0 if sum(p[1] for p in t) > 0 else -1.0
    out_ = [(nrm[3 * i][1] * sgn(t) + 0.5 * nrm[3 * i][2]) > 0      # facing outboard/up = the copy seen from outside
            and inb_([sum(t[j][k] for j in range(3)) / 3 for k in range(3)]) for i, t in enumerate(T)]
    json.dump({"positions": [p for t in T for p in t], "normals": nrm, "outward": out_}, open(dst, "w"))
    print("wrote %s (%d tris)" % (dst, len(T)))
