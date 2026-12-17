#!/usr/bin/env python3
"""Check that a release zip, applied over a base, gives exactly the candidate.

Usage: verify_package.py RELEASE.zip --candidate DIR [--base DIR] [--protect PATH]... [--ignore PATH]...

--candidate  tree the release should produce
--base       tree to apply the zip over (omit for a full release)
--protect    path that the zip must not contain (configuration, data)
--ignore     path left out of the comparison (for example tests)
"""
import argparse
import fnmatch
import hashlib
import os
import shutil
import stat
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

FORBIDDEN = [".env", ".env.*", "*.sqlite", "*.sqlite3", "*.db", "*.log", "*.pem", "*.key", "*.p12", "*.pfx",
             "*.bak", "*.swp", "id_rsa", "id_ed25519", ".git", ".DS_Store", "node_modules", "__pycache__"]
ALLOWED = [".env.example", ".env.sample"]


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def under(name, roots):
    return any(name == r or name.startswith(r + "/") for r in roots)


def tree(root, skip):
    root, out = Path(root), {}
    for folder, dirs, files in os.walk(root):
        rel = Path(folder).relative_to(root)
        dirs[:] = [d for d in dirs if d != ".git" and not under((rel / d).as_posix(), skip)]
        for name in files:
            key = (rel / name).as_posix()
            if not under(key, skip):
                path = Path(folder) / name
                out[key] = "link:" + os.readlink(path) if path.is_symlink() else digest(path)
    return out


def entry_problems(zf, protect):
    problems, seen = [], set()
    for info in zf.infolist():
        name = info.filename
        parts = PurePosixPath(name).parts
        if name.startswith("/") or "\\" in name or ".." in parts or (parts and ":" in parts[0]):
            problems.append(f"unsafe path: {name!r}")
        if stat.S_ISLNK(info.external_attr >> 16):
            problems.append(f"symbolic link: {name}")
        clean = name.rstrip("/")
        if clean.lower() in seen:
            problems.append(f"duplicate entry: {name}")
        seen.add(clean.lower())
        if under(clean, protect):
            problems.append(f"protected path in archive: {name}")
        for part in parts:
            if any(fnmatch.fnmatch(part, p) for p in FORBIDDEN) and part not in ALLOWED:
                problems.append(f"forbidden file: {name}")
                break
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archive")
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--base")
    ap.add_argument("--protect", action="append", default=[])
    ap.add_argument("--ignore", action="append", default=[])
    args = ap.parse_args(argv)
    for folder in filter(None, (args.candidate, args.base)):
        if not Path(folder).is_dir():
            ap.error(f"not a directory: {folder}")
    protect = [p.strip("/") for p in args.protect]
    skip = protect + [p.strip("/") for p in args.ignore]

    print(f"sha256 {digest(args.archive)}  {Path(args.archive).name}")
    try:
        zf = zipfile.ZipFile(args.archive)
    except zipfile.BadZipFile as err:
        print(f"PACKAGE FAIL\n  {err}")
        return 1
    with zf:
        problems = entry_problems(zf, protect)
        count = sum(not i.is_dir() for i in zf.infolist())
        if not count:
            problems.append("archive contains no files")
        bad = zf.testzip()
        if bad:
            problems.append(f"damaged entry: {bad}")
        if not problems:  # only unpack an archive whose paths are safe
            with tempfile.TemporaryDirectory() as tmp:
                result = Path(tmp) / "result"
                if args.base:
                    shutil.copytree(args.base, result, symlinks=True, ignore=shutil.ignore_patterns(".git"))
                else:
                    result.mkdir()
                before = tree(result, [])
                zf.extractall(result)
                after = tree(result, [])
                problems += [f"protected file changed: {k}" for k in before if under(k, protect) and before[k] != after.get(k)]
                got, want = tree(result, skip), tree(args.candidate, skip)
                problems += [f"missing after install: {k}" for k in sorted(want.keys() - got.keys())]
                problems += [f"not in candidate: {k}" for k in sorted(got.keys() - want.keys())]
                problems += [f"differs from candidate: {k}" for k in sorted(want.keys() & got.keys()) if want[k] != got[k]]
    print(f"files in archive: {count}")
    if problems:
        print(f"PACKAGE FAIL: {len(problems)} problem(s)")
        for p in problems[:50]:
            print("  " + p)
        return 1
    print("PACKAGE PASS: result equals the candidate, protected paths untouched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
