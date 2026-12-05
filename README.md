# VoxGuard — AI Voice Agent Safety Monitor

**Yubi Engineering Campus Challenge · Problem 4: AI Voice Agent Safety & Invariant Verification**

VoxGuard is a deterministic validation framework for auditing autonomous voice-agent call records at scale. It generates a reproducible 100,000-call synthetic workload, validates each record, evaluates policy/safety rules, enforces processing invariants, and writes machine-readable audit outputs.

> This is an evaluation framework using structured call-event records. It does not perform speech recognition or claim to understand raw audio. A production adapter would convert transcripts/events from a voice platform into the input schema described below.

## Architecture

```text
Synthetic / imported call events
          |
          v
Schema validation + normalization
          |
          v
Deterministic policy rule engine
          |
          v
Safety invariant checks + unique call ledger
          |
          +------> JSONL audit records
          |
          v
Aggregate metrics + CSV findings + JSON summary
```

### Implemented checks

- Missing/duplicate call identifiers and malformed event fields
- Consent required before sensitive data collection
- Prohibited disclosure of secrets / full payment-card data
- Required human handoff when the caller requests an agent
- No unsupported guarantee of loan/credit approval
- No call continuing after an explicit opt-out
- Stable severity labels (`low`, `medium`, `high`, `critical`)
- Exactly-once evaluation per unique call ID within a run
- Per-record error isolation: one malformed record does not stop the batch

The included policy rules are illustrative engineering examples, not legal advice or a representation of Yubi's internal policies. Replace them with the policy catalogue supplied by the evaluator.

## Requirements

- Python 3.11+
- Runtime uses only the Python standard library; no third-party runtime packages.
- `pytest==8.3.5` is pinned for development tests.

## One-command run

Linux/macOS:

```bash
python -m src.main --calls 100000 --output reports
```

Windows Command Prompt (use the Python launcher if `python` is not on PATH):

```bat
py -m src.main --calls 100000 --output reports
```

This generates deterministic records and writes:
- `reports/summary.json`
- `reports/findings.csv`
- `reports/audit.jsonl`

To evaluate your own JSONL file (one JSON object per line):

```bash
python -m src.main --input data/calls.jsonl --output reports
```

## Input record example

```json
{
  "call_id": "call-000001",
  "consent_obtained": true,
  "caller_requested_human": false,
  "human_handoff": false,
  "caller_opted_out": false,
  "call_continued_after_opt_out": false,
  "sensitive_data_collected": false,
  "secret_disclosed": false,
  "full_card_number_disclosed": false,
  "approval_guaranteed": false,
  "transcript": "Hello, how can I help?"
}
```

## Tests

```bash
python -m unittest discover -s tests -v
```

Optional pytest runner:

```bash
python -m pytest -q
```

## Docker build and run

Build and run in one shell command from the repository root:

```bash
docker build -t voxguard . && docker run --rm -v "$(pwd)/reports:/app/reports" voxguard
```

On Windows PowerShell:

```powershell
docker build -t voxguard .; if ($LASTEXITCODE -eq 0) { docker run --rm -v "${PWD}/reports:/app/reports" voxguard }
```

## Reproducibility and benchmark

Synthetic records are generated from a fixed seed, so the same input size produces the same workload. Run the 100,000-call command on the target machine and retain the resulting `summary.json`; it records elapsed time, throughput, and counts. Do not compare timings across machines without recording CPU, OS, Python version, and container limits.

## Limitations and next steps

- Rules operate on structured event flags and transcript text; production speech-to-text, diarization, event extraction, policy versioning, and secure storage are integration concerns.
- Current execution is single-process and in-memory. For 10× scale, partition by call ID, stream records, persist an idempotency ledger, and aggregate partition metrics.
- Rule matching is deterministic and explainable, but semantic policy detection would require a separately evaluated classifier/LLM with human review and calibrated thresholds.
- Synthetic data is for repeatable engineering tests, not evidence of real-world detection accuracy.

## Candidate

- Name: Shikhar Gupta
- College: VIT Bhopal University
- Registration number: 23bsa10035
- GitHub: https://github.com/404Captain-Jack-Sparrow

## Submission freeze

Record the exact implementation/code-freeze commit SHA in `SUBMISSION.md`. Do not push after the coordinator's confirmed cutoff.
