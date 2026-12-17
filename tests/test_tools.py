"""Tests for the bundled tools. Each guard is tested on a faulty case and a corrected twin."""
import contextlib
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


summary = load("skills/rj-test-integrity/scripts/require_summary.py")
package = load("skills/rj-release-qc/scripts/verify_package.py")
leaks = load("skills/rj-disclosure-hygiene/scripts/leakscan.py")
validator = load("scripts/validate.py")


def run(func, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = func([str(a) for a in args])
    return code, out.getvalue()


class Temp(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.dir = Path(holder.name)

    def write(self, files, base=""):
        for name, text in files.items():
            path = self.dir / base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return self.dir / base


class RequireSummary(unittest.TestCase):
    def gate(self, code, *options):
        return run(summary.main, *options, "--", sys.executable, "-c", code)

    def test_real_summary_passes(self):
        self.assertEqual(self.gate("print('12 passed in 0.1s')")[0], 0)

    def test_silent_exit_zero_fails(self):
        code, out = self.gate("pass")
        self.assertEqual(code, 1)
        self.assertIn("no test summary", out)

    def test_failures_with_exit_zero_fail(self):
        self.assertEqual(self.gate("print('3 failed, 9 passed')")[0], 1)

    def test_nonzero_exit_fails(self):
        self.assertEqual(self.gate("print('9 passed'); raise SystemExit(2)")[0], 1)

    def test_shrunken_suite_fails(self):
        self.assertEqual(self.gate("print('9 passed')", "--min-tests", "10")[0], 1)

    def test_timeout_and_missing_command_fail(self):
        self.assertEqual(self.gate("import time; time.sleep(5)", "--timeout", "0.3")[0], 1)
        self.assertEqual(run(summary.main, "--", "no-such-command-here")[0], 1)

    def test_formats(self):
        cases = {
            "Tests:       2 failed, 8 passed, 10 total": (8, 2),
            "Test Suites: 1 passed, 1 total\nTests:       8 passed, 8 total": (8, 0),
            "Ran 7 tests in 0.1s\n\nOK": (7, 0),
            "Ran 7 tests in 0.1s\n\nFAILED (failures=1, errors=2)": (4, 3),
            "  5 passing (2s)\n  1 failing": (5, 1),
            "OK (14 tests, 30 assertions)": (14, 0),
            "# pass 6\n# fail 1": (6, 1),
            "\x1b[32m4 passed\x1b[0m": (4, 0),
            "all good": None,
            # Several summaries: an early failure must not be hidden by a later success.
            "test result: FAILED. 3 passed; 2 failed;\ntest result: ok. 1 passed; 0 failed;": (4, 2),
            "2 failed, 3 passed in 1s\nTests: 8 passed, 8 total": (8, 2),
            "Ran 3 tests in 1s\n\nFAILED (failures=1)\nRan 5 tests in 1s\n\nOK": (7, 1),
            "Ran 3 tests in 1s\n\nOK\nRan 5 tests in 1s\n": None,
            # Skipped tests did not pass; test files are not tests.
            "Ran 6 tests in 1s\n\nOK (skipped=6)": (0, 0),
            " Test Files  2 passed (2)\n      Tests  10 passed (10)": (10, 0),
        }
        for text, expected in cases.items():
            self.assertEqual(summary.summarise(text), expected, text)
        custom = r"ok=(?P<passed>\d+) bad=(?P<failed>\d+)"
        self.assertEqual(summary.summarise("ok=5 bad=1\nok=2 bad=0", custom), (7, 1))


class VerifyPackage(Temp):
    def setUp(self):
        super().setUp()
        self.base = self.write({"app.txt": "old", "keep.txt": "k", "config.ini": "user"}, "base")
        self.new = self.write({"app.txt": "new", "keep.txt": "k", "added.txt": "a", "config.ini": "dev"}, "new")

    def check(self, entries, *extra):
        archive = self.dir / "r.zip"
        with zipfile.ZipFile(archive, "w") as zf:
            for name, text in entries.items():
                zf.writestr(name, text)
        return run(package.main, archive, "--candidate", self.new, "--base", self.base, "--protect", "config.ini", *extra)

    def test_correct_patch_passes(self):
        code, out = self.check({"app.txt": "new", "added.txt": "a"})
        self.assertEqual(code, 0, out)

    def test_bad_patches_fail_for_the_right_reason(self):
        good = {"app.txt": "new", "added.txt": "a"}
        cases = [
            ({"app.txt": "new"}, "missing after install: added.txt"),
            ({**good, "app.txt": "stale"}, "differs from candidate: app.txt"),
            ({**good, "extra.txt": "x"}, "not in candidate: extra.txt"),
            ({**good, "config.ini": "dev"}, "protected path in archive"),
            ({**good, "../evil.txt": "x"}, "unsafe path"),
            ({**good, "/abs.txt": "x"}, "unsafe path"),
            ({**good, ".env": "x"}, "forbidden file"),
            ({**good, "logs/app.log": "x"}, "forbidden file"),
            ({}, "no files"),
        ]
        for entries, reason in cases:
            code, out = self.check(entries)
            self.assertEqual(code, 1, reason)
            self.assertIn(reason, out)

    def test_removed_file_is_reported(self):
        (self.new / "keep.txt").unlink()
        self.assertIn("not in candidate: keep.txt", self.check({"app.txt": "new", "added.txt": "a"})[1])

    def test_not_a_zip(self):
        bad = self.write({"x.zip": "hello"}) / "x.zip"
        self.assertEqual(run(package.main, bad, "--candidate", self.new)[0], 1)


class LeakScan(Temp):
    # Built from parts so that this file does not trip the scanner.
    KEY = "AKIA" + "ABCDEFGHIJKLMNOP"

    def scan(self, files, *extra, terms="Blue Heron\n"):
        self.write({"terms.txt": terms})
        return run(leaks.main, self.write(files, "pub"), "--terms", self.dir / "terms.txt", *extra)

    def test_clean_folder_passes(self):
        code, out = self.scan({"README.md": "A blue bird. A heron. /home/you/app token = os.environ['TOKEN']"})
        self.assertEqual(code, 0, out)

    def test_terms_found_in_every_spelling_and_never_printed(self):
        for text in ("blueheron", "BLUE-HERON", "x blue_heron y", "blue.heron"):
            code, out = self.scan({"a.md": text})
            self.assertEqual(code, 1, text)
            self.assertNotRegex(out.lower(), r"blue.?heron")

    def test_term_in_file_name(self):
        code, out = self.scan({"blue-heron.md": "x"})
        self.assertEqual(code, 1)
        self.assertIn("(a file name)", out)

    def test_secret_found_and_not_printed(self):
        code, out = self.scan({"a.txt": "line\nkey " + self.KEY})
        self.assertEqual(code, 1)
        self.assertIn("a.txt:2", out)
        self.assertNotIn(self.KEY, out)

    def test_assigned_secrets(self):
        value = "q7Zk2" + "Lm9Xw4"
        for line in (f"API_KEY={value}", f"export DB_PASSWORD={value}", f"define('SMTP_PASS', '{value}');",
                     f'"dbPassword": "{value}"', f"API_KEY_PROD = '{value}'", f"password: {value}"):
            code, out = self.scan({"conf": line})
            self.assertEqual(code, 1, line)
            self.assertNotIn(value, out)
        for line in ("API_KEY=your-key-here", "API_KEY=$FROM_VAULT", "TOKEN=${TOKEN}", "API_KEY=", "SECRET=<secret>",
                     "token = load_token(path)", "The password: choose something long", "bypass = 'something-long'"):
            self.assertEqual(self.scan({"conf": line})[0], 0, line)

    def test_nested_zip_is_read(self):
        inner = io.BytesIO()
        with zipfile.ZipFile(inner, "w") as zf:
            zf.writestr("deep.txt", "blue heron")
        folder = self.write({"ok.md": "x"}, "pub")
        with zipfile.ZipFile(folder / "o.zip", "w") as zf:
            zf.writestr("inner.zip", inner.getvalue())
        self.assertEqual(self.scan({})[0], 1)

    def test_empty_folder_is_not_clean(self):
        (self.dir / "pub").mkdir()
        self.assertEqual(self.scan({})[0], 1)

    def test_terms_inside_published_folder_refused(self):
        folder = self.write({"terms.txt": "x"}, "pub")
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            leaks.main([str(folder), "--terms", str(folder / "terms.txt")])


@unittest.skipIf(os.name == "nt", "needs bash")
class Shell(Temp):
    def sh(self, *args):
        return subprocess.run(["bash", *map(str, args)], capture_output=True, text=True)

    def test_install_keep_force_uninstall(self):
        script, count = ROOT / "install.sh", len(list((ROOT / "skills").glob("rj-*")))
        opts = [script, "--project", self.dir]
        self.assertEqual(self.sh(*opts, "--dry-run").returncode, 0)
        self.assertEqual(list(self.dir.iterdir()), [])
        self.assertEqual(self.sh(*opts).returncode, 0)
        for folder in (".agents", ".claude"):
            self.assertEqual(len(list((self.dir / folder / "skills").glob("*/SKILL.md"))), count)
        mine = self.dir / ".agents/skills/rj-gate/SKILL.md"
        mine.write_text("my edit")
        other = self.write({"SKILL.md": "x"}, ".agents/skills/other")
        self.assertEqual(self.sh(*opts).returncode, 1)
        self.assertEqual(mine.read_text(), "my edit")
        self.assertEqual(self.sh(*opts, "--force").returncode, 0)
        self.assertNotEqual(mine.read_text(), "my edit")
        self.assertEqual(self.sh(*opts, "--uninstall").returncode, 0)
        self.assertEqual(list(self.dir.glob(".*/skills/rj-*")), [])
        self.assertTrue(other.exists())

    def test_offline_blocks_the_network(self):
        script = ROOT / "skills/rj-offline-qa/scripts/offline.sh"
        if self.sh(script, "--", "true").returncode != 0:
            self.skipTest("user namespaces or 'ip' not available")
        probe = "import socket; socket.create_connection(('192.0.2.1', 80), 2)"
        result = self.sh(script, "--", sys.executable, "-c", probe)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unreachable", result.stderr)
        self.assertEqual(self.sh(script, "--", "bash", "-c", "exit 7").returncode, 7)


class Collection(Temp):
    def test_repository_is_valid(self):
        self.assertEqual(validator.validate(ROOT)[0], [])

    def test_validator_notices_faults(self):
        copy = self.dir / "copy"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git"))
        (copy / "plugin.json").write_text('{"name": "roro-jonggrang", "version": "0.0.1"}')
        page = copy / "skills/rj-gate/SKILL.md"
        page.write_text(page.read_text(encoding="utf-8").replace("name: rj-gate", "name: Gate") + "\n[x](gone.md) rj-nothing\n", encoding="utf-8")
        found = "\n".join(validator.validate(copy)[0])
        for reason in ("name must match", "broken link gone.md", "unknown skill rj-nothing", "plugin.json: version"):
            self.assertIn(reason, found)


if __name__ == "__main__":
    unittest.main()
