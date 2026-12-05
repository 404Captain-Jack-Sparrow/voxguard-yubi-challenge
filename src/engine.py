"""Validation and exactly-once-per-run evaluation."""
from collections.abc import Mapping, Iterable
from .models import EvaluationResult
from .rules import evaluate_rules

REQUIRED_FIELDS = {
    "call_id": str,
    "consent_obtained": bool,
    "caller_requested_human": bool,
    "human_handoff": bool,
    "caller_opted_out": bool,
    "call_continued_after_opt_out": bool,
    "sensitive_data_collected": bool,
    "secret_disclosed": bool,
    "full_card_number_disclosed": bool,
    "approval_guaranteed": bool,
    "transcript": str,
}

def validate_call(call: object) -> tuple[bool, str | None]:
    if not isinstance(call, Mapping):
        return False, "Record must be a JSON object."
    for field, expected in REQUIRED_FIELDS.items():
        if field not in call:
            return False, f"Missing required field: {field}"
        # bool is a subclass of int, but exact bool is required here.
        if expected is bool:
            if type(call[field]) is not bool:
                return False, f"Field '{field}' must be boolean."
        elif not isinstance(call[field], expected):
            return False, f"Field '{field}' must be {expected.__name__}."
    if not call["call_id"].strip():
        return False, "Field 'call_id' must not be empty."
    return True, None

class SafetyEngine:
    """Evaluates each call ID once within one engine instance."""
    def __init__(self) -> None:
        self._seen: set[str] = set()
        self.duplicate_count = 0

    def evaluate(self, call: object) -> EvaluationResult:
        valid, error = validate_call(call)
        if not valid:
            raw_id = call.get("call_id", "<invalid>") if isinstance(call, Mapping) else "<invalid>"
            return EvaluationResult(str(raw_id), False, [], error)

        call_id = str(call["call_id"])
        if call_id in self._seen:
            self.duplicate_count += 1
            return EvaluationResult(call_id, False, [], "Duplicate call_id; record not evaluated twice.")
        self._seen.add(call_id)
        return EvaluationResult(call_id, True, evaluate_rules(call))

    def evaluate_many(self, records: Iterable[object]) -> list[EvaluationResult]:
        return [self.evaluate(record) for record in records]
