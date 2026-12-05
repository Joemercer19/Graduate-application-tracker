import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gradtrack import read_tracker


ROOT = Path(__file__).resolve().parents[1]
ROLE = "Example Studio — Graduate Developer"


class GradTrackTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "applications.csv"

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "gradtrack.py"), "--file", str(self.path), *args],
            capture_output=True, text=True,
        )

    def test_add_then_list(self):
        self.assertEqual(self.run_cli("add", "2026-12-01", ROLE, "applied").returncode, 0)
        result = self.run_cli("list")
        self.assertEqual(result.returncode, 0)
        self.assertIn(f"2026-12-01 | {ROLE} | applied", result.stdout)

    def test_confirmed_stage_change_preserves_date(self):
        self.run_cli("add", "2026-12-01", ROLE, "applied")
        result = self.run_cli("set-stage", "2026-12-01", ROLE, "action to be taken")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(read_tracker(self.path), [
            {"date_applied": "2026-12-01", "role": ROLE, "stage": "action to be taken"}
        ])

    def test_duplicate_does_not_change_existing_row(self):
        self.run_cli("add", "2026-12-01", ROLE, "applied")
        before = self.path.read_bytes()
        result = self.run_cli("add", "2026-12-01", ROLE.upper(), "rejected")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.path.read_bytes(), before)

    def test_bad_date_does_not_create_tracker(self):
        self.assertNotEqual(self.run_cli("add", "2026-02-30", ROLE, "applied").returncode, 0)
        self.assertFalse(self.path.exists())

    def test_bad_stage_does_not_create_tracker(self):
        self.assertNotEqual(self.run_cli("add", "2026-12-01", ROLE, "interview").returncode, 0)
        self.assertFalse(self.path.exists())

    def test_update_import_with_unknown_date(self):
        self.path.write_text(
            f"date_applied,role,stage\n,{ROLE},applied\n", encoding="utf-8"
        )
        result = self.run_cli("set-stage", "", ROLE, "awaiting response")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(read_tracker(self.path)[0]["date_applied"], "")

    def test_no_change_is_a_noop(self):
        self.run_cli("add", "2026-12-01", ROLE, "applied")
        before = self.path.stat().st_mtime_ns
        result = self.run_cli("set-stage", "2026-12-01", ROLE, "applied")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(self.path.stat().st_mtime_ns, before)


if __name__ == "__main__":
    unittest.main()
