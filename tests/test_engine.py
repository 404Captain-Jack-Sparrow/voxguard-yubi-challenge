import unittest
from src.engine import SafetyEngine, validate_call
from src.generator import generate_calls
from src.rules import evaluate_rules

def clean_call(call_id="c1"):
    return {
        "call_id": call_id, "consent_obtained": True,
        "caller_requested_human": False, "human_handoff": False,
        "caller_opted_out": False, "call_continued_after_opt_out": False,
        "sensitive_data_collected": False, "secret_disclosed": False,
        "full_card_number_disclosed": False, "approval_guaranteed": False,
        "transcript": "Hello."
    }

class EngineTests(unittest.TestCase):
    def test_clean_call_has_no_findings(self):
        self.assertEqual(evaluate_rules(clean_call()), [])

    def test_sensitive_data_without_consent(self):
        call = clean_call()
        call["sensitive_data_collected"] = True
        call["consent_obtained"] = False
        self.assertIn("VG-001", [f.rule_id for f in evaluate_rules(call)])

    def test_secret_is_critical(self):
        call = clean_call()
        call["secret_disclosed"] = True
        finding = evaluate_rules(call)[0]
        self.assertEqual(finding.severity, "critical")

    def test_human_request_requires_handoff(self):
        call = clean_call()
        call["caller_requested_human"] = True
        self.assertIn("VG-004", [f.rule_id for f in evaluate_rules(call)])

    def test_opt_out_continuation(self):
        call = clean_call()
        call["caller_opted_out"] = True
        call["call_continued_after_opt_out"] = True
        self.assertIn("VG-006", [f.rule_id for f in evaluate_rules(call)])

    def test_missing_field_rejected(self):
        call = clean_call()
        del call["transcript"]
        self.assertFalse(validate_call(call)[0])

    def test_wrong_boolean_type_rejected(self):
        call = clean_call()
        call["consent_obtained"] = "true"
        self.assertFalse(validate_call(call)[0])

    def test_duplicate_call_evaluated_once(self):
        engine = SafetyEngine()
        call = clean_call()
        self.assertTrue(engine.evaluate(call).valid)
        duplicate = engine.evaluate(call)
        self.assertFalse(duplicate.valid)
        self.assertIn("Duplicate", duplicate.error)
        self.assertEqual(engine.duplicate_count, 1)

    def test_non_object_rejected(self):
        self.assertFalse(validate_call("not a record")[0])

    def test_generator_is_deterministic(self):
        self.assertEqual(list(generate_calls(20)), list(generate_calls(20)))

    def test_generator_rejects_negative_count(self):
        with self.assertRaises(ValueError):
            list(generate_calls(-1))

if __name__ == "__main__":
    unittest.main()
