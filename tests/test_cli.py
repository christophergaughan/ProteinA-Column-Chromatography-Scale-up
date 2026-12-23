import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from protein_a_scaleup.__main__ import main


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "illustrative_scaleup.json"


class CliTests(unittest.TestCase):
    def test_example_json_output(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main([str(EXAMPLE)]), 0)
        result = json.loads(output.getvalue())
        self.assertAlmostEqual(result["target_column"]["bed_volume_ml"], 2500)
        self.assertAlmostEqual(result["target_flow_rate_ml_min"], 2500 / 6)

    def test_module_entry_point(self):
        result = subprocess.run(
            [sys.executable, "-m", "protein_a_scaleup", str(EXAMPLE)],
            cwd=ROOT, text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["cycles"], 1)

    def assert_invalid(self, text):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "case.json"
            config.write_text(text, encoding="utf-8")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as error:
                main([str(config)])
            self.assertEqual(error.exception.code, 2)
            self.assertIn("invalid configuration", stderr.getvalue())
            self.assertNotIn("Traceback", stderr.getvalue())

    def test_malformed_json(self):
        self.assert_invalid("{")

    def test_wrong_json_root(self):
        self.assert_invalid("[]")

    def test_missing_reference(self):
        self.assert_invalid("{}")

    def test_wrong_reference_type(self):
        self.assert_invalid('{"reference_column": []}')

    def test_unknown_and_invalid_fields(self):
        example = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        for field, value in (("load_mass_g", -1), ("cycles", 1.5),
                             ("capacity_utilization", 1.2), ("unexpected", 10)):
            with self.subTest(field=field):
                self.assert_invalid(json.dumps({**example, field: value}))

    def test_nonfinite_input(self):
        example = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.assert_invalid(json.dumps({**example, "load_mass_g": float("nan")}))

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as error:
                main([str(Path(directory) / "missing.json")])
            self.assertEqual(error.exception.code, 2)
            self.assertIn("invalid configuration", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
