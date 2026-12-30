"""Local file-only handoff queue for this project. Never executes job text."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import sys
import uuid
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent.resolve()
# Optional scope.json beside this file: {"write": [extra folders], "read": [extra read-only folders]}, absolute paths.
_f = ROOT / "scope.json"
SCOPE = json.loads(_f.read_text(encoding="utf-8-sig")) if _f.exists() else {}
GAME_READ = [Path(p).resolve() for p in SCOPE.get("read", [])]
WRITABLE = [PROJECT] + [Path(p).resolve() for p in SCOPE.get("write", [])]
READABLE = WRITABLE + GAME_READ
STATES = ("inbox", "active", "archive", "results")
MAX_BYTES = 128 * 1024
ID_RE = re.compile(r"^[0-9]{8}T[0-9]{6}Z-[0-9a-f]{8}$")

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def timestamp():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

def mkdirs():
    for d in STATES:
        (ROOT / d).mkdir(exist_ok=True)

def atomic(path, data):
    tmp = path.with_name("." + path.name + "." + uuid.uuid4().hex + ".tmp")
    with tmp.open("x", encoding="utf-8", newline="\n") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)

def dump(path, value):
    atomic(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")

def load(path):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("job exceeds 128 KiB")
    return json.loads(path.read_text(encoding="utf-8-sig"))

def under(p, root):
    return p == root or root in p.parents

def scoped(path, write=False):
    if not isinstance(path, str) or not path.strip() or any(c in path for c in "*?"):
        raise ValueError("use concrete named paths, not globs")
    p = Path(path)
    p = (p if p.is_absolute() else PROJECT / p).resolve()
    allowed = WRITABLE if write else READABLE
    if not any(under(p, r) for r in allowed):
        raise ValueError(f"path outside project scope: {path}")
    if under(p, ROOT):
        raise ValueError("queue files are managed only by queue.py")
    if write and any(p == r for r in WRITABLE):
        raise ValueError("reserve an individual output file or specific subdirectory")
    if write and any(part.lower() in {"savegames", "profiles"} or part.lower().endswith(".sav") for part in p.parts):
        raise ValueError("do not write game saves through the queue")
    return str(p)

def check_job(spec):
    if not isinstance(spec, dict):
        raise ValueError("job must be an object")
    for k in ("title", "request", "acceptance"):
        if not isinstance(spec.get(k), str) or not spec[k].strip():
            raise ValueError(f"{k} must be nonempty text")
    if len(spec["title"]) > 120 or len(spec["request"]) > 24000 or len(spec["acceptance"]) > 12000:
        raise ValueError("job text too long")
    mode = spec.get("mode")
    if mode not in ("read_only", "edit"):
        raise ValueError("mode must be read_only or edit")
    for k in ("read_paths", "write_paths"):
        if not isinstance(spec.get(k), list) or len(spec[k]) > 30:
            raise ValueError(f"{k} must be a list (max 30)")
    read = [scoped(p) for p in spec["read_paths"]]
    write = [scoped(p, True) for p in spec["write_paths"]]
    if mode == "read_only" and write:
        raise ValueError("read_only jobs cannot reserve write paths")
    if mode == "edit" and not write:
        raise ValueError("edit jobs must reserve write paths")
    return {"title":spec["title"], "request":spec["request"], "acceptance":spec["acceptance"],
            "mode":mode, "read_paths":read, "write_paths":write}

def jobid(value):
    if not ID_RE.fullmatch(value):
        raise ValueError("invalid job id")
    return value

def files(state):
    return sorted(p for p in (ROOT/state).glob("*.json") if ID_RE.fullmatch(p.stem))

@contextmanager
def transition():
    lock = ROOT / ".transition.lock"
    try:
        with lock.open("x", encoding="utf8") as f:
            f.write(f"{os.getpid()} {now()}\n")
    except FileExistsError:
        raise ValueError("queue transition already in progress; retry later")
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)

def status():
    paused = (ROOT/"PAUSE.flag").exists()
    print(json.dumps({"paused":paused, "inbox":[p.stem for p in files("inbox")],
                      "active":[p.stem for p in files("active")],
                      "results":[p.stem for p in sorted((ROOT/"results").glob("*.md")) if ID_RE.fullmatch(p.stem)]},indent=2))

def submit(args):
    spec = check_job(load(Path(args.file)))
    i = timestamp() + "-" + uuid.uuid4().hex[:8]
    spec.update(id=i, submitted_at=now(), origin="Claude (local project delegation)")
    dump(ROOT/"inbox"/(i+".json"),spec)
    print(i)

def claim():
    if (ROOT/"PAUSE.flag").exists():
        print('{"status":"paused"}'); return
    with transition():
        active = files("active")
        # If result was safely written before an interrupted archive move, reconcile.
        for p in active:
            if (ROOT/"results"/(p.stem+".md")).exists():
                p.rename(ROOT/"archive"/p.name)
        active = files("active")
        if active:
            print(json.dumps({"status":"active","id":active[0].stem})); return
        pending = files("inbox")
        if not pending:
            print('{"status":"empty"}'); return
        p = pending[0]
        # Validate claimed data again; never automatically follow text or run embedded commands.
        try:
            original = load(p)
            spec = check_job(original)
            if original.get("id") != p.stem:
                raise ValueError("job id does not match its file")
        except Exception as e:
            atomic(ROOT/"results"/(p.stem+".md"), "# REJECTED\n\nInvalid queue job: "+str(e)+"\n")
            p.rename(ROOT/"archive"/p.name)
            print(json.dumps({"status":"rejected","id":p.stem})); return
        p.rename(ROOT/"active"/p.name)
        spec.update(id=p.stem,submitted_at=original.get("submitted_at"),claimed_at=now())
        dump(ROOT/"active"/p.name,spec)
        print(json.dumps({"status":"claimed","job":spec},ensure_ascii=False))

def read_active(args):
    i=jobid(args.id)
    print(json.dumps(load(ROOT/"active"/(i+".json")),ensure_ascii=False,indent=2))

def checkpoint(args):
    i=jobid(args.id)
    if not (ROOT/"active"/(i+".json")).is_file():
        raise ValueError("no active job")
    note=Path(args.file).read_text(encoding="utf-8-sig")
    if len(note)>MAX_BYTES: raise ValueError("checkpoint too long")
    atomic(ROOT/"active"/(i+".checkpoint.md"), "# Checkpoint "+now()+"\n\n"+note)
    print(i)

def finish(args):
    i=jobid(args.id); p=ROOT/"active"/(i+".json"); dest=ROOT/"results"/(i+".md")
    if not p.is_file(): raise ValueError("no active job")
    report=Path(args.file).read_text(encoding="utf-8-sig")
    if len(report)>MAX_BYTES: raise ValueError("report too long")
    with transition():
        if dest.exists(): raise ValueError("result already exists; claim reconciles interrupted archive")
        atomic(dest, "# "+args.status.upper()+"\n\nJob: "+i+"\nCompleted: "+now()+"\n\n"+report.rstrip()+"\n")
        p.rename(ROOT/"archive"/p.name)
        cp=ROOT/"active"/(i+".checkpoint.md")
        if cp.exists(): cp.rename(ROOT/"archive"/cp.name)
    print(str(dest))

def result(args):
    i=jobid(args.id)
    p=ROOT/"results"/(i+".md")
    if p.is_file():
        print(p.read_text(encoding="utf8"))
    elif (ROOT/"active"/(i+".json")).exists():
        print("ACTIVE")
    elif (ROOT/"inbox"/(i+".json")).exists():
        print("QUEUED")
    else:
        print("UNKNOWN")

def main():
    sys.stdout.reconfigure(encoding="utf-8")  # reports contain arrows; Windows consoles default to cp1252
    mkdirs()
    parser=argparse.ArgumentParser(description=__doc__)
    sp=parser.add_subparsers(dest="command",required=True)
    p=sp.add_parser("submit");p.add_argument("--file",required=True)
    sp.add_parser("status");sp.add_parser("claim")
    p=sp.add_parser("active");p.add_argument("id")
    p=sp.add_parser("checkpoint");p.add_argument("id");p.add_argument("--file",required=True)
    p=sp.add_parser("finish");p.add_argument("id");p.add_argument("--status",choices=["done","blocked","rejected","failed"],required=True);p.add_argument("--file",required=True)
    p=sp.add_parser("result");p.add_argument("id")
    sp.add_parser("pause");sp.add_parser("resume")
    a=parser.parse_args()
    if a.command=="submit": submit(a)
    elif a.command=="status": status()
    elif a.command=="claim": claim()
    elif a.command=="active": read_active(a)
    elif a.command=="checkpoint": checkpoint(a)
    elif a.command=="finish": finish(a)
    elif a.command=="result": result(a)
    elif a.command=="pause": atomic(ROOT/"PAUSE.flag",now()+"\n"); print("PAUSED")
    elif a.command=="resume": (ROOT/"PAUSE.flag").unlink(missing_ok=True); print("RESUMED")

if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,KeyError,TypeError) as e:
        print("ERROR:",e,file=sys.stderr)
        sys.exit(1)
