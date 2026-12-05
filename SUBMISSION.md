# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Shikhar Gupta  
**College Name:** VIT Bhopal University  
**Registration Number:** 23bsa10035  
**GitHub Repository Link:** https://github.com/404Captain-Jack-Sparrow/voxguard-yubi-challenge  
**Final Commit SHA:** To be filled after the repository upload is complete

## 1. Problem Definition
The task is to continuously audit autonomous voice-agent activity at a stated scale of 100,000 daily calls and identify policy violations and safety breaches. VoxGuard accepts structured call-event records and evaluates each call against explicit, deterministic safety rules.

## 2. Solution Approach with use case
A batch is ingested from reproducible synthetic data or JSONL. Each record is validated, normalized, evaluated, and written to an audit stream. Findings include the call ID, rule ID, severity, and explanation. Aggregate counts and throughput are emitted as JSON and CSV. The initial version favors deterministic, explainable rules over an opaque model.

## 3. User Interface Design
The submission uses a command-line interface and machine-readable reports. This keeps the evaluation path simple and reproducible. A dashboard can be added as a separate presentation layer without changing the rule engine.

## 4. System Architecture & Technical Approach
The implementation is modular Python 3.11+ and uses only the standard library at runtime. The generator creates seeded synthetic events; the validator checks schema and required fields; the rule engine evaluates policy conditions; the evaluator maintains a per-run call-ID ledger; and the reporter writes JSON, CSV, and JSONL. A set-based ledger provides average O(1) duplicate detection. Rules are isolated functions with stable identifiers so policy changes can be reviewed and tested independently.

## 5. Invariants, Concurrency & Edge Conditions
The intended invariants are: each unique call ID is evaluated at most once per run; malformed records are isolated and counted rather than terminating the batch; each finding has a rule ID and severity; opt-out cannot be followed by continued contact without a finding; sensitive collection requires consent; and a human request requires handoff. Tests cover duplicates, missing fields, malformed JSON, policy violations, clean calls, and deterministic generation. The current implementation is single-process; it does not claim distributed exactly-once semantics.

## 6. Empirical Benchmarks & Performance Metrics
Local measured run: 100,000 generated calls; 100000 unique calls evaluated; 1887 findings; 0.37026 seconds; 270080.14 records/second. Environment: Python 3.13.5; platform `Linux-6.18.64-x86_64-with-glibc2.41`; processor `not reported by runtime`. Reproduce with `python -m src.main --calls 100000 --output reports`. The measurement is specific to this runtime and must be rerun on the candidate's final machine/container. Raw local metrics are in `benchmarks/local_100k_summary.json`.

## 7. Trade-Off Analysis & Scalability Limits
In-memory processing and a set-based idempotency ledger simplify the 100,000-record batch and provide fast duplicate checks, at the cost of memory proportional to unique call IDs. At 10× scale, use streaming input, partitioned workers keyed by call ID, a durable unique constraint in a database, bounded queues, and incremental metric aggregation. Structured rules are transparent but cannot reliably infer every semantic violation from raw audio or ambiguous language.

## 8. AI Assistance Audit Log
AI development assistance: ChatGPT (GPT-6) was used to help draft architecture, implementation, tests, and documentation. The candidate must review and understand all generated code before submission. Record a concrete AI-generated defect encountered during local review, the failing test or reproduction, diagnosis, and correction here before submission. Do not claim a defect or fix that was not actually observed. Add any other tools used during development.
