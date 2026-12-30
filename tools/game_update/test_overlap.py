"""Offline, synthetic-only tests for the update overlap command line tools."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
FAKE_KEY = "FAKE-TEST-KEY-not-a-real-credential"
FAKE_REPAK = """
import json, pathlib, sys
key, cmd, pak = sys.argv[2:5]
data = json.loads(pathlib.Path(pak).read_text())
if data.get('list_fail') and cmd == 'list':
    print(key, file=sys.stderr)
    print(key)
    sys.exit(17)
if cmd == 'list':
    print('\\n'.join(data['files']))
elif cmd == 'get':
    name = sys.argv[5]
    if name in data.get('forbid_get', []):
        print(key, file=sys.stderr)
        sys.exit(19)
    if name == data.get('get_fail'):
        print(key, file=sys.stderr)
        print(key)
        sys.exit(18)
    sys.stdout.buffer.write(bytes.fromhex(data['files'][name]))
else:
    sys.exit(99)
"""


def invoke(script, *args, code):
    p = subprocess.run([sys.executable, "-B", str(HERE / script), *map(str, args)],
                       capture_output=True, text=True)
    assert FAKE_KEY not in p.stdout + p.stderr, "fake key disclosed"
    assert p.returncode == code, (script, p.returncode, code, p.stdout, p.stderr)
    return p


def put(root, name, value):
    p = root / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(value)


def rows(root, name):
    data = (root / name).read_bytes()
    assert b"\r" not in data
    assert FAKE_KEY.encode() not in data
    return data.decode("utf-8").splitlines()


def pack(path, files, **options):
    path.write_text(json.dumps({"files": {n: b.hex() for n, b in files.items()},
                                **options}), encoding="utf-8")


def main():
    assert sys.version_info[:2] == (3, 13), sys.version
    with TemporaryDirectory(prefix="mt-overlap-test-") as temp:
        root = Path(temp)
        old, new, out = [root / n for n in ("old", "new", "out")]
        old.mkdir()
        new.mkdir()
        mods, names, key = [root / n for n in ("mods.txt", "names.txt", "key.txt")]
        mods.write_text("models\\SAME.BIN\tAlpha.pak\nremoved.bin\tBeta.pak\nAdded.BIN\tAlpha.pak\n"
                        "models/SAME.BIN\tAlpha.pak\nmodels/same.bin\tBeta.pak\n",
                        encoding="utf-8")
        same = b"x" * (1 << 20) + b"A"
        edit = same[:-1] + b"B"
        for d in (old, new):
            put(d, "models/same.bin", same)
            put(d, "empty.bin", b"")
            put(d, "not_overridden.bin", b"a")
        common = ["--old", old, "--new", new, "--mods", mods, "--out", out]
        p = invoke("overlap.py", *common, code=0)
        assert p.stdout.strip() == "added=0 removed=0 changed=0 hits=0"
        assert all(rows(out, n) == [] for n in ("added.txt", "removed.txt", "changed.txt", "hits.txt"))
        print("PASS client identical, zero-byte, exit 0")

        put(new, "models/same.bin", edit)
        put(old, "removed.bin", b"gone")
        put(new, "added.bin", b"new")
        put(new, "extra.dat", b"unmodified by mods")
        put(new, "not_overridden.bin", b"bb")
        names.write_text("models/same.bin\n", encoding="utf-8")
        p = invoke("overlap.py", *common, "--names", names, code=10)
        assert rows(out, "added.txt") == ["added.bin", "extra.dat"]
        assert rows(out, "removed.txt") == ["removed.bin"]
        assert rows(out, "changed.txt") == ["models/same.bin", "not_overridden.bin"]
        assert rows(out, "hits.txt") == ["Alpha.pak\tadded.bin", "Alpha.pak\tmodels/same.bin",
                                         "Beta.pak\tmodels/same.bin", "Beta.pak\tremoved.bin"]
        assert p.stdout.splitlines() == ["added=2 removed=1 changed=2 hits=4", "Alpha.pak\t2", "Beta.pak\t2"]
        print("PASS client equal-size different second block, additions/removals, size difference, case insensitive overrides, names hint, exit 10")

        invoke("overlap.py", *common, "--old", root / "missing", code=2)
        invoke("overlap.py", "--old", old, code=2)
        print("PASS client missing and bad arguments, exit 2")

        fake = root / "fake_repak.py"
        fake.write_text(FAKE_REPAK, encoding="utf-8")
        key.write_text(FAKE_KEY, encoding="utf-8")
        a, b, sout = root / "old.pak", root / "new.pak", root / "server-out"
        payload = {"models/same.bin": same, "not_overridden.bin": b"one"}
        pack(a, payload, forbid_get=["not_overridden.bin"])
        pack(b, payload, forbid_get=["not_overridden.bin"])
        server = ["--old", a, "--new", b, "--mods", mods, "--key", key,
                  "--repak", fake, "--out", sout]
        p = invoke("overlap_server.py", *server, code=0)
        assert p.stdout.strip() == "added=0 removed=0 changed=0 hits=0"
        assert all(rows(sout, n) == [] for n in ("added.txt", "removed.txt", "changed.txt", "hits.txt"))
        print("PASS server identical, non-overridden files never fetched, exit 0")

        pack(a, {**payload, "removed.bin": b"gone"}, forbid_get=["not_overridden.bin"])
        pack(b, {"models/same.bin": edit, "not_overridden.bin": b"changed",
                 "added.bin": b"new", "extra.dat": b"extra"}, forbid_get=["not_overridden.bin"])
        p = invoke("overlap_server.py", *server, code=10)
        assert rows(sout, "added.txt") == ["added.bin", "extra.dat"]
        assert rows(sout, "removed.txt") == ["removed.bin"]
        assert rows(sout, "changed.txt") == ["models/same.bin"]
        assert rows(sout, "hits.txt") == rows(out, "hits.txt")
        assert p.stdout.splitlines() == ["added=2 removed=1 changed=1 hits=4", "Alpha.pak\t2", "Beta.pak\t2"]
        print("PASS server changed/add/remove, case insensitive overrides, exit 10")

        invoke("overlap_server.py", *server, "--old", root / "missing.pak", code=2)
        invoke("overlap_server.py", "--old", a, code=2)
        pack(a, payload, list_fail=True)
        p = invoke("overlap_server.py", *server, code=2)
        assert p.stdout == "" and p.stderr.strip() == f"17\t{a}"
        pack(a, payload, get_fail="models/same.bin")
        p = invoke("overlap_server.py", *server, code=2)
        assert p.stdout == "" and p.stderr.strip() == "18\tmodels/same.bin"
        assert rows(sout, "hits.txt") == rows(out, "hits.txt")  # no partial replacement
        print("PASS server missing/bad arguments and list/get errors, no fake key leakage, exit 2")

        pack(a, {"models/same.bin": b""})
        pack(b, {"models/same.bin": edit})
        p = invoke("overlap_server.py", *server, code=3)
        assert p.stdout == "" and p.stderr.strip() == "3\tmodels/same.bin"
        assert rows(sout, "hits.txt") == rows(out, "hits.txt")
        pack(a, {"models/same.bin": edit})
        pack(b, {"models/same.bin": b""})
        invoke("overlap_server.py", *server, code=3)
        print("PASS server empty listed file on either side, exit 3")
    print("All overlap tests passed.")


if __name__ == "__main__":
    main()
