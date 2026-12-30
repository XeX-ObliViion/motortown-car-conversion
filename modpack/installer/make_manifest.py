"""manifest.json for the pack's own installer (install.ps1): every pak + every F8-menu file with size and SHA-256.
usage: make_manifest.py <staged "NFS Car Pack" dir> <out manifest.json>"""
import datetime, hashlib, json, os, sys

stage, out = sys.argv[1], sys.argv[2]
F8 = "F8 Menu (copy into Win64)"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


files = []
for n in sorted(os.listdir(stage)):
    if n.endswith(".pak"):
        files.append((n, "Paks/" + n))
for root, _, fs in os.walk(os.path.join(stage, F8)):
    for n in sorted(fs):
        rel = os.path.relpath(os.path.join(root, n), os.path.join(stage, F8)).replace(os.sep, "/")
        files.append((F8 + "/" + rel, "Win64/" + rel))
man = {"version": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
       "files": [{"src": s, "dest": d, "size": os.path.getsize(os.path.join(stage, s)), "sha256": sha(os.path.join(stage, s))}
                 for s, d in files]}
json.dump(man, open(out, "w"), indent=1)
assert json.load(open(out))["files"], "empty manifest"
print("manifest: %d files (%s)" % (len(man["files"]), man["version"]))
