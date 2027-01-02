import contextlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "decision_log.py"
SPEC = importlib.util.spec_from_file_location("decision_log", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
HEADER = "\t".join(MODULE.HEADER)
ROW = "2026-01-01T00:00:00+08:00\tbuild\tchose option A\tfewer moving parts\tcommit abc123\ttests green"


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = MODULE.main(argv)
    return code, out.getvalue(), err.getvalue()


class DecisionLogTests(unittest.TestCase):
    def write(self, folder, name, lines):
        path = Path(folder) / name
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return str(path)

    def test_clean_log_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, "log.tsv", [HEADER, ROW])
            self.assertEqual(run([path])[0], 0)

    def test_header_only_passes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, "log.tsv", [HEADER])
            self.assertEqual(run([path])[0], 0)

    def test_wrong_header_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, "log.tsv", ["time\tphase", ROW])
            self.assertEqual(run([path])[0], 1)

    def test_missing_evidence_fails(self):
        bad = ROW.replace("commit abc123", "")
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, "log.tsv", [HEADER, bad])
            code, out, _ = run([path])
            self.assertEqual(code, 1)
            self.assertIn("evidence is empty", out)

    def test_formula_prefix_fails(self):
        bad = ROW.replace("chose option A", "=HYPERLINK(1)")
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, "log.tsv", [HEADER, bad])
            self.assertEqual(run([path])[0], 1)

    def test_bad_timestamp_fails(self):
        bad = ROW.replace("2026-01-01T00:00:00+08:00", "yesterday")
        with tempfile.TemporaryDirectory() as folder:
            path = self.write(folder, "log.tsv", [HEADER, bad])
            self.assertEqual(run([path])[0], 1)

    def test_append_only_passes_when_rows_added(self):
        with tempfile.TemporaryDirectory() as folder:
            old = self.write(folder, "old.tsv", [HEADER, ROW])
            new = self.write(folder, "new.tsv", [HEADER, ROW, ROW.replace("build", "verify")])
            self.assertEqual(run([new, "--previous", old])[0], 0)

    def test_rewritten_history_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            old = self.write(folder, "old.tsv", [HEADER, ROW])
            new = self.write(folder, "new.tsv", [HEADER, ROW.replace("tests green", "reverted")])
            code, out, _ = run([new, "--previous", old])
            self.assertEqual(code, 1)
            self.assertIn("append-only", out)

    def test_format_row_sanitizes(self):
        code, out, _ = run(["--format-row", "build", "=SUM(A1)", "two\nlines", "a\tb", "ok"])
        self.assertEqual(code, 0)
        cells = out.rstrip("\n").split("\t")
        self.assertEqual(len(cells), 6)
        self.assertTrue(cells[2].startswith("'="))
        self.assertEqual(cells[3], "two lines")
        self.assertEqual(cells[4], "a b")

    def test_sanitized_row_passes_validation(self):
        row = MODULE.format_row("build", "-1 option", "why", "file:1", "ok", ts="2026-01-01T00:00:00Z")
        self.assertEqual(MODULE.validate_lines([HEADER, row]), [])

    def test_usage_error_returns_2(self):
        self.assertEqual(run([])[0], 2)

    def test_missing_file_returns_2(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(run([str(Path(folder) / "absent.tsv")])[0], 2)


if __name__ == "__main__":
    unittest.main()
