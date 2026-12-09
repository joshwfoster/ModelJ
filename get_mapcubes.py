#!/usr/bin/env python3
"""Download the Model J intensity cubes from the Zenodo record into mapcubes/, where the XML files expect them.

    python get_mapcubes.py                  all 30 cubes
    python get_mapcubes.py ic_ring5 hi_hvc  only these components
    python get_mapcubes.py --list           show the record's files and sizes

Resumable: a cube already present with the right size and md5 is skipped; a partial download is restarted. Needs only
the Python standard library.
"""
import argparse
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

RECORD = 24981653          # https://doi.org/10.5281/zenodo.24981653
API = "https://zenodo.org/api/records/{}"


def md5_of(path, chunk=1 << 24):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def fetch(url, dest, size):
    tmp = dest.with_suffix(dest.suffix + ".part")
    t0 = time.time(); done = 0
    with urllib.request.urlopen(url) as r, open(tmp, "wb") as out:
        for block in iter(lambda: r.read(1 << 22), b""):
            out.write(block); done += len(block)
            if size:
                sys.stdout.write(f"\r  {dest.name}: {done / 1e6:8.0f} / {size / 1e6:.0f} MB  {done / 1e6 / max(time.time() - t0, 1e-3):6.1f} MB/s")
                sys.stdout.flush()
    sys.stdout.write("\n")
    tmp.replace(dest)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("components", nargs="*", help="component names (default: every cube in the record)")
    ap.add_argument("--record", type=int, default=RECORD, help="Zenodo record id")
    ap.add_argument("--dest", type=Path, default=Path(__file__).resolve().parent / "mapcubes", help="output directory")
    ap.add_argument("--list", action="store_true", help="list the record's files and exit")
    args = ap.parse_args()
    with urllib.request.urlopen(API.format(args.record)) as r:
        rec = json.load(r)
    files = {f["key"]: f for f in rec["files"]}
    if args.list:
        for k, f in sorted(files.items()):
            print(f"{f['size'] / 1e9:7.3f} GB  {k}")
        print(f"{sum(f['size'] for f in files.values()) / 1e9:.1f} GB in {len(files)} files; {rec.get('doi', '')}")
        return
    wanted = [c if c in files else f"{c}.fits" for c in args.components] or sorted(k for k in files if k.endswith(".fits"))
    missing = [w for w in wanted if w not in files]
    if missing:
        sys.exit(f"not in record {args.record}: {', '.join(missing)}")
    args.dest.mkdir(parents=True, exist_ok=True)
    for name in wanted:
        f = files[name]; dest = args.dest / name; md5 = f["checksum"].split(":")[-1]
        if dest.exists() and dest.stat().st_size == f["size"] and md5_of(dest) == md5:
            print(f"  {name}: present, md5 verified"); continue
        for attempt in range(3):
            try:
                fetch(f["links"]["self"], dest, f["size"])
            except Exception as e:                                    # network errors: start the file again
                print(f"  {name}: {e}; retrying"); time.sleep(30); continue
            if md5_of(dest) == md5:
                print(f"  {name}: md5 verified"); break
            print(f"  {name}: checksum mismatch; retrying"); dest.unlink()
        else:
            sys.exit(f"{name}: failed after 3 attempts")
    print(f"done: {len(wanted)} cubes in {args.dest}")


if __name__ == "__main__":
    main()
