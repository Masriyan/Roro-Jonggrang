#!/usr/bin/env python3
"""Search a folder or zip for private terms and common secret formats before publishing.

Usage: leakscan.py PATH [--terms FILE] [--exclude GLOB]...

FILE holds one private term per line ('#' starts a comment). Keep it outside PATH.
Matching ignores case, and treats spaces, '-', '_' and '.' inside a term as the same.
Values and terms are never printed. Exit: 0 clean, 1 hits or unreadable files, 2 usage error.
"""
import argparse
import fnmatch
import io
import os
import re
import sys
import zipfile
from pathlib import Path

NAME = (r"(?:[a-z0-9_]*(?:password|passwd|passphrase|secret|api_?key|access_?key|token)"
        r"|(?:[a-z0-9]+_)*(?:pass|pwd))(?:_[a-z0-9]+)*")
DUMMY = r"(?!your|example|changeme|xxx|\$|<|\{)"
SECRETS = {
    "private key": r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY",
    "AWS access key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}",
    "API key (sk-)": r"\bsk-[A-Za-z0-9_-]{20,}",
    "Telegram bot token": r"\b\d{8,10}:AA[A-Za-z0-9_-]{33}",
    "JSON web token": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "password in URL": r"\b[a-z][a-z0-9+.-]*://[^\s/:@'\"<>]+:[^\s/@'\"<>]{3,}@",
    "home directory path": r"(?:/home/|/Users/|[A-Z]:\\Users\\)(?!(?:you|user|username|example|runner)\b)[A-Za-z0-9._-]+",
    "assigned secret": r"(?i)\b" + NAME + r"['\"]?\s*(?:=>|[:=,])\s*['\"]" + DUMMY + r"[^'\"\s]{8,}['\"]",
    # Unquoted, as in .env and YAML files: one value, containing a digit, up to the end of the line.
    "assigned secret (unquoted)": r"(?im)^[ \t]*(?:export[ \t]+|-[ \t]+)?" + NAME + r"[ \t]*[:=][ \t]*" + DUMMY
                                  + r"(?=\S*\d)[^\s'\"(),;]{8,}[ \t]*\r?$",
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
MAX_ARCHIVE_ENTRY = 50 * 1024 * 1024
MAX_DEPTH = 3


def load_terms(path):
    lines = [ln.split("#", 1)[0].strip() for ln in Path(path).read_text(encoding="utf-8").splitlines()]
    terms = [ln for ln in lines if ln]
    out = []
    for number, term in enumerate(terms, 1):
        words = [re.escape(w) for w in re.split(r"[\s._-]+", term) if w]
        if words:
            out.append((f"private term #{number}", re.compile(r"[\s._-]*".join(words), re.I)))
    return out


class Scan:
    def __init__(self, rules):
        self.rules, self.hits, self.read, self.binary, self.problems = rules, [], 0, [], []

    def check(self, where, value):
        for name, rule in self.rules:
            for match in rule.finditer(value):
                self.hits.append((where, value.count("\n", 0, match.start()) + 1, name))

    def name(self, shown):
        for label, rule in self.rules:
            if rule.search(shown):
                self.hits.append(("(a file name)", 0, label))

    def data(self, where, raw, depth=0):
        if zipfile.is_zipfile(io.BytesIO(raw)) and raw[:2] == b"PK":
            if depth >= MAX_DEPTH:
                self.problems.append(f"{where}: archives nested too deeply")
                return
            try:
                with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                    for info in zf.infolist():
                        if info.is_dir():
                            continue
                        self.name(info.filename)
                        inner = f"{where}!{info.filename}"
                        if info.file_size > MAX_ARCHIVE_ENTRY:
                            self.problems.append(f"{inner}: too large, not read")
                        else:
                            self.data(inner, zf.read(info), depth + 1)
            except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as err:
                self.problems.append(f"{where}: {type(err).__name__}")
            return
        self.read += 1
        if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
            value = raw.decode("utf-16", "replace")
        else:
            if b"\0" in raw[:8192]:
                self.binary.append(where)
            value = raw.decode("utf-8", "replace")
        self.check(where, value)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--terms")
    ap.add_argument("--exclude", action="append", default=[])
    args = ap.parse_args(argv)
    root = Path(args.path)
    if not root.exists():
        ap.error(f"not found: {root}")
    rules = [(name, re.compile(rx)) for name, rx in SECRETS.items()]
    if args.terms:
        terms_file = Path(args.terms).resolve()
        if root.is_dir() and root.resolve() in terms_file.parents:
            ap.error("the terms file is inside the folder to publish; move it out")
        terms = load_terms(terms_file)
        if not terms:
            ap.error("the terms file has no terms")
        rules += terms
    scan = Scan(rules)
    if root.is_file():
        files = [(root.name, root)]
    else:
        files = []
        for folder, dirs, names in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            files += [((Path(folder) / n).relative_to(root).as_posix(), Path(folder) / n) for n in sorted(names)]
    for shown, path in files:
        if any(fnmatch.fnmatch(shown, g) for g in args.exclude):
            continue
        scan.name(shown)
        try:
            scan.data(shown, path.read_bytes())
        except OSError as err:
            scan.problems.append(f"{shown}: {err.strerror}")
    for where, line, name in scan.hits:
        print(f"HIT  {where}:{line}  {name}")
    for problem in scan.problems:
        print(f"NOT READ  {problem}")
    if scan.binary:
        print(f"LOOK BY EYE  {len(scan.binary)} binary file(s): " + ", ".join(scan.binary[:10]))
    if not args.terms:
        print("NOTE  no --terms file: private names were not checked")
    print(f"read {scan.read} file(s), {len(scan.hits)} hit(s), {len(scan.problems)} not read")
    return 1 if scan.hits or scan.problems or not scan.read else 0


if __name__ == "__main__":
    sys.exit(main())
