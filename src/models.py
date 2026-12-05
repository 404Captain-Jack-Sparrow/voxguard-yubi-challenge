"""Typed domain models for VoxGuard."""
from dataclasses import dataclass, asdict
from typing import Any

@dataclass(frozen=True)
class Finding:
    call_id: str
    rule_id: str
    severity: str
    message: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class EvaluationResult:
    call_id: str
    valid: bool
    findings: list[Finding]
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "call_id": self.call_id,
            "valid": self.valid,
            "findings": [f.to_dict() for f in self.findings],
            "error": self.error,
        }
