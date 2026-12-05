import csv
import json
import tempfile
import unittest
from pathlib import Path
from src.engine import SafetyEngine
from src.generator import generate_calls
from src.io_utils import write_reports
from src.models import EvaluationResult, Finding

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

    def test_generator_results_write_findings_to_both_reports(self):
        # A one-shot iterator must produce the same findings in JSONL and CSV.
        result = EvaluationResult(
            call_id="call-generator",
            valid=True,
            findings=[Finding("call-generator", "VG-001", "high", "Consent missing.")],
        )
        with tempfile.TemporaryDirectory() as tmp:
            summary = write_reports(iter([result]), tmp, 0.01, 1, 0)

            audit_lines = (Path(tmp) / "audit.jsonl").read_text(encoding="utf-8").splitlines()
            with (Path(tmp) / "findings.csv").open(newline="", encoding="utf-8") as handle:
                csv_rows = list(csv.DictReader(handle))

            self.assertEqual(len(audit_lines), 1)
            self.assertEqual(len(json.loads(audit_lines[0])["findings"]), 1)
            self.assertEqual(len(csv_rows), 1)
            self.assertEqual(csv_rows[0]["rule_id"], "VG-001")
            self.assertEqual(summary["finding_count"], 1)

if __name__ == "__main__":
    unittest.main()
