"""Input/output helpers for JSONL and report files."""
import json
from pathlib import Path
from typing import Iterable, Iterator

def read_jsonl(path: str | Path) -> Iterator[object]:
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                yield {"_malformed_line": line_number, "_parse_error": str(exc)}

def write_reports(
    results: Iterable,
    output_dir: str | Path,
    elapsed_seconds: float,
    input_count: int,
    duplicate_count: int,
) -> dict:
    import csv
    from collections import Counter

    # The reports need two passes over the same results. Materialize one-shot
    # iterables once so the audit and CSV outputs cannot silently diverge.
    results = list(results)

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    severity_counts = Counter()
    rule_counts = Counter()
    processed = invalid = 0
    with (out / "audit.jsonl").open("w", encoding="utf-8") as audit:
        for result in results:
            audit.write(json.dumps(result.to_dict(), ensure_ascii=False) + "\n")
            if result.valid:
                processed += 1
            else:
                invalid += 1
            for finding in result.findings:
                severity_counts[finding.severity] += 1
                rule_counts[finding.rule_id] += 1
    with (out / "findings.csv").open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=["call_id", "rule_id", "severity", "message"])
        writer.writeheader()
        for result in results:
            for finding in result.findings:
                writer.writerow(finding.to_dict())
    summary = {
        "input_records": input_count,
        "unique_valid_calls_evaluated": processed,
        "invalid_or_duplicate_records": invalid,
        "duplicate_records": duplicate_count,
        "finding_count": sum(severity_counts.values()),
        "findings_by_severity": dict(sorted(severity_counts.items())),
        "findings_by_rule": dict(sorted(rule_counts.items())),
        "elapsed_seconds": round(elapsed_seconds, 6),
        "records_per_second": round(input_count / elapsed_seconds, 2) if elapsed_seconds > 0 else None,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
