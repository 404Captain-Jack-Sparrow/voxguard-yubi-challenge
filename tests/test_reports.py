import json
import tempfile
import unittest
from pathlib import Path
from src.engine import SafetyEngine
from src.generator import generate_calls
from src.io_utils import write_reports

class ReportTests(unittest.TestCase):
    def test_reports_created_and_counts_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = SafetyEngine()
            results = engine.evaluate_many(generate_calls(100))
            summary = write_reports(results, tmp, 0.01, len(results), engine.duplicate_count)
            self.assertEqual(summary["input_records"], 100)
            self.assertEqual(summary["unique_valid_calls_evaluated"], 100)
            self.assertTrue((Path(tmp) / "audit.jsonl").exists())
            self.assertTrue((Path(tmp) / "findings.csv").exists())
            loaded = json.loads((Path(tmp) / "summary.json").read_text())
            self.assertEqual(loaded["finding_count"], summary["finding_count"])

if __name__ == "__main__":
    unittest.main()
