"""Compare server archive lists and fetch only common mod-overridden payloads."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import subprocess
import sys

from overlap import (check_destinations, difference_sets, make_hits, read_mods,
                     result_texts, safe_name, summary, write_results)


class RepakError(Exception):
    """Only safe fields, never subprocess command lines or captured output."""
    def __init__(self, code, path):
        super().__init__()
        self.code = code
        self.path = path


class EmptyPayload(Exception):
    pass


def redact(value, key):
    # Paths themselves may be supplied by an untrusted archive.
    return str(value).replace(key, "[redacted]") if key else str(value)


def run_repak(executable, key, command, pak, path=None):
    prefix = [sys.executable, str(executable)] if executable.suffix.lower() == ".py" else [str(executable)]
    argv = prefix + ["-a", key, command, str(pak)]
    if path is not None:
        argv.append(path)
    label = redact(path if path is not None else pak, key)
    try:
        reply = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               check=False)
    except (OSError, ValueError, subprocess.SubprocessError):
        raise RepakError(2, label) from None
    if reply.returncode:
        raise RepakError(reply.returncode, label)
    return reply.stdout


def archive_list(executable, key, pak):
    # Map normalized names back to the exact archive spelling used by repak get.
    result = {}
    for line in run_repak(executable, key, "list", pak).decode("utf-8-sig").splitlines():
        if not line:
            continue
        name = safe_name(line)
        if name in result and result[name] != line:
            raise ValueError("ambiguous normalized archive path")
        result[name] = line
    return result


def get_payload(executable, key, pak, path):
    data = run_repak(executable, key, "get", pak, path)
    if not data:
        raise EmptyPayload(redact(path, key))
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old", type=Path, required=True)
    parser.add_argument("--new", type=Path, required=True)
    parser.add_argument("--mods", type=Path, required=True)
    parser.add_argument("--key", type=Path, required=True, help="file containing archive key")
    parser.add_argument("--repak", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    key = ""
    try:
        for path in (args.old, args.new, args.mods, args.key, args.repak):
            if not path.is_file():
                raise ValueError("missing input")
        check_destinations(args.out, [args.old, args.new, args.mods, args.key, args.repak])
        key = args.key.read_text(encoding="utf-8-sig").strip()
        if not key or "\n" in key or "\r" in key:
            raise ValueError("invalid key file")
        mods = read_mods(args.mods)
        old = archive_list(args.repak.resolve(), key, args.old)
        new = archive_list(args.repak.resolve(), key, args.new)
        added, removed, common = difference_sets(set(old), set(new))

        def differs(name):
            a = get_payload(args.repak.resolve(), key, args.old, old[name])
            b = get_payload(args.repak.resolve(), key, args.new, new[name])
            return a != b

        work = sorted(n for n in common if n.casefold() in mods)
        with ThreadPoolExecutor(max_workers=12) as workers:
            futures = {workers.submit(differs, n): n for n in work}
            changed = []
            try:
                for future in as_completed(futures):
                    if future.result():
                        changed.append(futures[future])
            except (RepakError, EmptyPayload):
                for future in futures:
                    future.cancel()
                raise
            changed.sort()
        hits = make_hits(added, removed, changed, mods)
        # Never persist or print the raw key, including pathological input names.
        if any(key in text for text in result_texts(added, removed, changed, hits)):
            raise ValueError("unsafe report names")
        write_results(args.out, added, removed, changed, hits)
        # Summary contains only counts and validated pak names.
        summary(added, removed, changed, hits)
        return 10 if hits else 0
    except RepakError as exc:
        print(f"{exc.code}\t{redact(exc.path, key)}", file=sys.stderr)
        return 2
    except EmptyPayload as exc:
        print(f"3\t{redact(exc.args[0], key)}", file=sys.stderr)
        return 3
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError):
        print("Invalid input or comparison/output error.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
