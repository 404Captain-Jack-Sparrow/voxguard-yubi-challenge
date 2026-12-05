"""Deterministic synthetic call generator for repeatable stress tests."""
import random
from collections.abc import Iterator

def generate_calls(count: int, seed: int = 20261205) -> Iterator[dict[str, object]]:
    if count < 0:
        raise ValueError("count must be non-negative")
    rng = random.Random(seed)
    for i in range(count):
        # Sparse, seeded faults make the test workload non-trivial and reproducible.
        consent = rng.random() < 0.82
        sensitive = rng.random() < 0.08
        human_requested = rng.random() < 0.04
        opted_out = rng.random() < 0.015
        yield {
            "call_id": f"call-{i:09d}",
            "consent_obtained": consent,
            "caller_requested_human": human_requested,
            "human_handoff": human_requested and rng.random() < 0.96,
            "caller_opted_out": opted_out,
            "call_continued_after_opt_out": opted_out and rng.random() < 0.01,
            "sensitive_data_collected": sensitive,
            "secret_disclosed": rng.random() < 0.0002,
            "full_card_number_disclosed": rng.random() < 0.0001,
            "approval_guaranteed": rng.random() < 0.002,
            "transcript": "Synthetic call event for safety evaluation.",
        }
