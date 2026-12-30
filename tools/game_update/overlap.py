"""Compare unpacked game directories without relying on a particular game build."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

BLOCK_SIZE = 1 << 20
OUTPUTS = ("added.txt", "removed.txt", "changed.txt", "hits.txt")


def normalized(value):
    """Normalize separators while preserving the spelling of archive paths."""
    return value.replace("\\", "/")


def safe_name(value):
    value = normalized(value)
    if (not value or "\t" in value or "\r" in value or "\n" in value
            or value.startswith("/") or ":" in value
            or any(p in ("", ".", "..") for p in value.split("/"))):
        raise ValueError("invalid relative path")
    return value


def read_mods(path):
    mods = defaultdict(set)
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) != 2 or not parts[1]:
            raise ValueError("mods rows must be path<TAB>pak")
        mods[safe_name(parts[0]).casefold()].add(parts[1])
    return mods


def read_names(path):
    return {safe_name(line) for line in
            path.read_text(encoding="utf-8-sig").splitlines() if line}


def inventory(root):
    if not root.is_dir():
        raise ValueError("missing directory")
    return {safe_name(p.relative_to(root).as_posix()) for p in root.rglob("*")
            if p.is_file()}


def content_diff(old, new):
    if old.stat().st_size != new.stat().st_size:
        return True
    with old.open("rb") as a, new.open("rb") as b:
        while True:
            left, right = a.read(BLOCK_SIZE), b.read(BLOCK_SIZE)
            if left != right:
                return True
            if not left:
                return False


def difference_sets(old, new):
    return sorted(new - old), sorted(old - new), old & new


def make_hits(added, removed, changed, mods):
    return sorted((pak, path) for path in set(added) | set(removed) | set(changed)
                  for pak in mods.get(path.casefold(), ()))


def result_texts(added, removed, changed, hits):
    rows = [sorted(added), sorted(removed), sorted(changed),
            [f"{pak}\t{path}" for pak, path in hits]]
    return tuple("".join(line + "\n" for line in row) for row in rows)


def write_results(out, added, removed, changed, hits):
    out.mkdir(parents=True, exist_ok=True)
    for filename, content in zip(OUTPUTS, result_texts(added, removed, changed, hits),
                                 strict=True):
        (out / filename).write_text(content, encoding="utf-8", newline="\n")


def summary(added, removed, changed, hits):
    print(f"added={len(added)} removed={len(removed)} changed={len(changed)} hits={len(hits)}")
    counts = Counter(pak for pak, _ in hits)
    for pak in sorted(counts):
        print(f"{pak}\t{counts[pak]}")


def check_destinations(out, inputs):
    """Don't overwrite an explicitly named input with one of the four reports."""
    reserved = {p.resolve() for p in inputs}
    if any((out / filename).resolve() in reserved for filename in OUTPUTS):
        raise ValueError("output report would overwrite an input")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old", type=Path, required=True)
    parser.add_argument("--new", type=Path, required=True)
    parser.add_argument("--mods", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--names", type=Path, help="optional relative path list; listed common files compared first")
    args = parser.parse_args(argv)
    try:
        old, new, out = args.old.resolve(), args.new.resolve(), args.out.resolve()
        if out.is_relative_to(old) or out.is_relative_to(new):
            raise ValueError("output directory must be outside both inputs")
        check_destinations(out, [args.mods] + ([args.names] if args.names else []))
        mods = read_mods(args.mods)
        names = read_names(args.names) if args.names else set()
        added, removed, common = difference_sets(inventory(old), inventory(new))
        # A list can prioritize work; it never hides unlisted common files.
        work = sorted(common & names) + sorted(common - names)
        with ThreadPoolExecutor(max_workers=24) as workers:
            changed = sorted(name for name, differs in zip(
                work, workers.map(lambda n: content_diff(old / n, new / n), work),
                strict=True) if differs)
        hits = make_hits(added, removed, changed, mods)
        write_results(out, added, removed, changed, hits)
        summary(added, removed, changed, hits)
        return 10 if hits else 0
    except (OSError, ValueError, UnicodeError):
        print("Invalid input or comparison/output error.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
