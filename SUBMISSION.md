# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Shikhar Gupta  
**College Name:** VIT Bhopal University  
**Registration Number:** 23bsa10035  
**GitHub Repository Link:** https://github.com/404Captain-Jack-Sparrow/voxguard-yubi-challenge  
**Implementation / code-freeze commit SHA:** 379fceec8217420e38cbcfb8339dd9278357c226

## 1. Problem Definition
The task is to continuously audit autonomous voice-agent activity at a stated scale of 100,000 daily calls and identify policy violations and safety breaches. VoxGuard accepts structured call-event records and evaluates each call against explicit, deterministic safety rules.

## 2. Solution Approach with use case
A batch is ingested from reproducible synthetic data or JSONL. Each record is validated, normalized, evaluated, and written to an audit stream. Findings include the call ID, rule ID, severity, and explanation. Aggregate counts and throughput are emitted as JSON and CSV. The initial version favors deterministic, explainable rules over an opaque model.

## 3. User Interface Design
The submission uses a command-line interface and machine-readable reports. This keeps the evaluation path simple and reproducible. A dashboard can be added as a separate presentation layer without changing the rule engine.

## 4. System Architecture & Technical Approach
The implementation is modular Python 3.11+ and uses only the standard library at runtime. The generator creates seeded synthetic events; the validator checks schema and required fields; the rule engine evaluates policy conditions; the evaluator maintains a per-run call-ID ledger; and the reporter writes JSON, CSV, and JSONL. A set-based ledger provides average O(1) duplicate detection. Rules are isolated functions with stable identifiers so policy changes can be reviewed and tested independently.

## 5. Invariants, Concurrency & Edge Conditions
The intended invariants are: each unique call ID is evaluated at most once per run; malformed records are isolated and counted rather than terminating the batch; each finding has a rule ID and severity; opt-out cannot be followed by continued contact without a finding; sensitive collection requires consent; and a human request requires handoff. The original candidate-run suite contained 12 tests and passed on the candidate's Windows environment. A new regression test was added for one-shot iterators; after the fix, all 13 tests passed in a separate clean verification run using Python 3.13.5 on Linux. The candidate should rerun the updated 13-test suite on their Windows machine before final submission. The tests cover clean calls, duplicate handling, deterministic generation, negative generator counts, human handoff, missing fields, non-object input, opt-out continuation, critical secret detection, sensitive data without consent, incorrect boolean types, report creation/count consistency, and one-shot iterator report consistency. The suite does not include a dedicated malformed-JSON test. The current implementation is single-process; it does not claim distributed exactly-once semantics.

## 6. Empirical Benchmarks & Performance Metrics
The repository contains an earlier benchmark artifact: 100,000 generated calls, 1,887 findings, 0.37026 seconds, and 270080.14 records/second, measured with Python 3.13.5 on Linux-6.18.64-x86_64-with-glibc2.41 (processor not reported by runtime).

**Candidate's fresh local run before the report-writer correction:** 100,000 generated calls; 100000 unique valid calls evaluated; 0 invalid or duplicate records; 1,887 findings (30 critical, 1,700 high, 157 medium); 0.347149 seconds; 288061.08 records/second. Environment: Python 3.11.1 on Windows, version 10.0.26300.9974; processor and hardware details not recorded. Reproduce from the repository root with 'py -m src.main --calls 100000 --output reports'. This run was approximately 6.2% faster than the earlier benchmark, but the environments differ, so this is an observed result rather than a controlled performance comparison. The correction changes report handling for one-shot iterables; the standard CLI passes a list, so the previously measured CLI workload uses the same list-based path. The candidate should rerun the benchmark after pulling the final changes.

The candidate inspected the generated report directory and validated the complete generated files with a local Python consistency check: 100,000 JSONL audit records; 1,887 CSV findings; 1,887 total findings across the audit records; severity counts of 30 critical, 1,700 high, and 157 medium; and rule counts of VG-001: 1,473, VG-002: 15, VG-003: 15, VG-004: 157, VG-005: 219, and VG-006: 8. The report totals and severity/rule distributions match the summary and CLI output. Raw earlier metrics remain in benchmarks/local_100k_summary.json.

## 7. Trade-Off Analysis & Scalability Limits
In-memory processing and a set-based idempotency ledger simplify the 100,000-record batch and provide fast duplicate checks, at the cost of memory proportional to unique call IDs. At 10× scale, use streaming input, partitioned workers keyed by call ID, a durable unique constraint in a database, bounded queues, and incremental metric aggregation. Structured rules are transparent but cannot reliably infer every semantic violation from raw audio or ambiguous language.

## 8. AI Assistance Audit Log
**AI tool used:** ChatGPT only.

**Areas assisted:** Architecture, implementation, tests, code review, defect diagnosis, correction, and documentation.

**AI-assisted defect investigation (report generation):**
- **Flawed assumption:** The initial `write_reports()` implementation iterated over its `results` input once to write `audit.jsonl`, then iterated over it again to write `findings.csv`. This works for a list but fails for a one-shot iterator/generator, which is exhausted after the first pass.
- **Reproduction:** A regression test passed an iterator containing one valid result with one finding. Against the original implementation, the audit JSONL contained the finding but the CSV had zero data rows; the test failed with `0 != 1`.
- **Root cause:** The report writer accepted a general iterable but implicitly assumed it could be traversed repeatedly.
- **Correction:** Materialize the iterable once at the start of `write_reports()` with `results = list(results)`, then use that stable collection for both output passes.
- **Regression coverage:** Added `test_generator_results_write_findings_to_both_reports`, which checks the audit JSONL, CSV row, rule ID, and summary finding count for a one-shot iterator.
- **Verification:** The regression test failed against the original implementation and passed after the correction. The full updated suite passed: 13 tests in 0.005 seconds in a clean verification run using Python 3.13.5 on Linux. The candidate should also rerun the suite locally on Windows.

**Candidate-reported development and verification status before this correction:**
- The candidate cloned the public repository and ran the project locally using Python 3.11.1 on Windows.
- All 12 then-existing automated tests passed in 0.018 seconds.
- The 100,000-call CLI evaluation completed successfully and generated audit.jsonl, findings.csv, and summary.json.
- The candidate validated the complete audit and CSV reports against the summary using a Python consistency check; all record totals, finding totals, severity counts, and rule counts matched.
- The candidate had not made manual code changes; the correction and regression test were made through the AI-assisted GitHub update workflow described above.

**Other development tools:** Git and Command Prompt/PowerShell were used to clone and run the repository. No other AI tool was reported.
