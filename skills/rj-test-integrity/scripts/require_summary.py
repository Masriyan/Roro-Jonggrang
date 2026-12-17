#!/usr/bin/env python3
"""Run a test command and refuse a false green.

Fails when the command exits non-zero, prints no recognisable summary,
reports failures, or ran fewer tests than --min-tests.

Usage: require_summary.py [--min-tests N] [--pattern REGEX] [--timeout SEC] -- CMD...
"""
import argparse
import re
import subprocess
import sys

ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
# Each entry: (pattern for passed counts, pattern for failed counts). Specific formats first.
KNOWN = [
    (r"(?m)^\s*Tests:? .*?(\d+) passed", r"(?m)^\s*Tests:? .*?(\d+) failed"),  # Jest, Vitest
    (r"(?m)^test result: .*?(\d+) passed", r"(?m)^test result: .*?(\d+) failed"),  # cargo
    (r"(?m)^#? ?ℹ? ?pass (\d+)", r"(?m)^#? ?ℹ? ?fail (\d+)"),                  # node --test
    (r"(?m)^OK \((\d+) tests?,", r"(?m)^Tests: \d+, .*?(?:Failures|Errors): (\d+)"),  # PHPUnit
    (r"(\d+) passed", r"(\d+) (?:failed|errors?)\b"),                          # pytest and many others
    (r"(\d+) passing", r"(\d+) failing"),                                      # Mocha
]


def total(counts):
    return sum(int(n) for n in counts)


def summarise(text, pattern=None):
    """Return (passed, failed), or None when no complete summary is present.

    Counts of repeated summaries are added up, so a later success cannot hide an
    earlier failure. Failures count in any known format.
    """
    text = ANSI.sub("", text)
    if pattern:
        found = [m.groupdict() for m in re.finditer(pattern, text, re.M)]
        return (total(g["passed"] for g in found), total(g.get("failed") or 0 for g in found)) if found else None
    seen, passed, failed = False, 0, 0
    for ok, bad in KNOWN:
        good, wrong = re.findall(ok, text), re.findall(bad, text)
        seen = seen or bool(good or wrong)
        passed = passed or total(good)
        failed = max(failed, total(wrong))
    ran = re.findall(r"(?m)^Ran (\d+) tests? in ", text)                       # unittest
    if ran:
        ends = re.findall(r"(?m)^(?:OK|FAILED)\b.*$", text)
        if len(ends) < len(ran):
            return None  # one of the runs died before its result line
        notes = "\n".join(ends)
        wrong = total(re.findall(r"(?:failures|errors|unexpected successes)=(\d+)", notes))
        skipped = total(re.findall(r"skipped=(\d+)", notes))
        return passed + max(0, total(ran) - wrong - skipped), max(failed, wrong)
    return (passed, failed) if seen else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min-tests", type=int, default=1)
    ap.add_argument("--pattern", help="regex with named groups 'passed' and optionally 'failed'")
    ap.add_argument("--timeout", type=float)
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    args = ap.parse_args(argv)
    cmd = args.cmd[1:] if args.cmd[:1] == ["--"] else args.cmd
    if not cmd:
        ap.error("no command given")
    if args.pattern and "passed" not in re.compile(args.pattern).groupindex:
        ap.error("--pattern needs a named group 'passed'")
    try:
        run = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=args.timeout)
    except subprocess.TimeoutExpired:
        print("GATE FAIL: timed out")
        return 1
    except OSError as err:
        print(f"GATE FAIL: could not start: {err}")
        return 1
    text = run.stdout.decode("utf-8", "replace")
    sys.stdout.write(text)
    result = summarise(text, args.pattern)
    problems = []
    if run.returncode != 0:
        problems.append(f"exit code {run.returncode}")
    if result is None:
        problems.append("no test summary found (crashed, or unknown format: use --pattern)")
    else:
        passed, failed = result
        if failed:
            problems.append(f"{failed} failed")
        if passed < args.min_tests:
            problems.append(f"only {passed} passed, expected at least {args.min_tests}")
    print("\nGATE " + ("FAIL: " + "; ".join(problems) if problems else f"PASS: {result[0]} passed, 0 failed"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
