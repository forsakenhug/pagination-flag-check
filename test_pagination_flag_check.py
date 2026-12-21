import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("pagination_flag_check.py")


class FlagTests(unittest.TestCase):
    def run_check(self, payload, more=True, capped=False, *options):
        with tempfile.TemporaryDirectory() as tmp:
            response = Path(tmp) / "capture.json"
            response.write_text(json.dumps(payload))
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(response), "--has-more", str(more).lower(),
                 "--capped", str(capped).lower(), *options], capture_output=True, text=True)

    def test_all_four_independent_states(self):
        for more in (False, True):
            for capped in (False, True):
                with self.subTest(more=more, capped=capped):
                    p = {"pagination": {"hasMore": more, "truncated": capped}}
                    self.assertEqual(self.run_check(p, more, capped).returncode, 0)

    def test_normal_next_page_is_not_a_scan_cap(self):
        result = self.run_check({"pagination": {"hasMore": True, "truncated": True}})
        self.assertEqual(result.returncode, 1)
        self.assertIn("/pagination/truncated: expected false, got true", result.stderr)

    def test_a_real_cap_still_requires_true(self):
        result = self.run_check({"pagination": {"hasMore": False, "truncated": False}}, False, True)
        self.assertEqual(result.returncode, 1)

    def test_wrong_type_does_not_pass(self):
        result = self.run_check({"pagination": {"hasMore": 1, "truncated": False}})
        self.assertEqual(result.returncode, 2)

    def test_missing_flag_does_not_pass(self):
        self.assertEqual(self.run_check({"pagination": {"hasMore": True}}).returncode, 2)

    def test_alternate_object_paths(self):
        p = {"meta": {"has/next": True, "hit~cap": False}}
        self.assertEqual(self.run_check(p, True, False,
                         "--more-field", "/meta/has~1next", "--capped-field", "/meta/hit~0cap").returncode, 0)


if __name__ == "__main__":
    unittest.main()
