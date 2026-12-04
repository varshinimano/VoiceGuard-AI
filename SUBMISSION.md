# Submission: Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** M. Varshini  
**Institution & Roll Identifier:** CEG, Anna University | 2022239013  
**GitHub Repository Link:** https://github.com/varshinimano/VoiceGuard-AI
**Target Commit Hash:** 08352ae3b9673de4c04da81c91ec100f2426f79b

## 1. Problem Definition

The task is to establish a repeatable framework for auditing autonomous voice-agent interactions against safety policies at a stated scale of 100,000 daily calls. The prototype accepts conversation transcripts, checks defined policy conditions, records evidence, and produces per-call safety and risk outcomes. It focuses on explainable, deterministic checks rather than claiming full speech or semantic understanding.

## 2. Solution Approach with Use Case

An operator submits a transcript through the dashboard or API. The service validates the call identifier and transcript, evaluates the text against configured policies, calculates a risk score, and stores the result. The operator can review flagged calls, matched phrases, severity, and aggregate statistics.

The initial implementation uses deterministic rules because they are reproducible, fast, and explainable. The trade-off is reduced semantic coverage: phrase rules can miss paraphrases and flag benign context. A future version can combine rules with an independently evaluated language-model classifier and mandatory human review for high-impact decisions.

## 3. User Interface Design

The browser dashboard provides transcript submission, total/flagged/critical call counters, average safety score, and recent audit history. Each result displays policy findings and matched evidence.

## 4. System Architecture & Technical Approach

The system uses a Flask REST API, an audit service, a modular policy engine, and a SQLite repository. Five example checks cover unsubstantiated guarantees, requests for credentials/OTPs, missing AI identity disclosure, selected unsafe instructions, and coercive language.

Each finding has a severity weight (low 10, medium 25, high 50, critical 75). The sum is capped at 100 to produce the risk score; safety score is 100 minus risk score. These are heuristic scores, not probabilities. SQLite WAL mode supports concurrent readers, indexes support history queries, and a unique primary key on `call_id` enforces idempotency.

## 5. Invariants, Concurrency & Edge Conditions

The database guarantees one stored record per call ID. Missing IDs, empty transcripts, and oversized inputs are rejected. Risk scores are bounded from 0 to 100. Tests cover duplicate submissions, concurrent duplicate inserts, empty and long transcripts, disclosure checks, and batch-level partial failures. A batch item failure does not silently discard the outcomes of other items.

## 6. Empirical Benchmarks & Performance Metrics

The benchmark was executed using `scripts/benchmark.py` with synthetic transcripts to measure local in-memory policy-evaluation throughput.

| Records | Elapsed Time | Throughput |
|---:|---:|---:|
| 100 | 0.0013 seconds | 76,225.3 records/sec |
| 1,000 | 0.0123 seconds | 81,005.1 records/sec |
| 5,000 | 0.0658 seconds | 76,006.3 records/sec |

**Benchmark environment:** Windows (`win32`), Python 3.14.8, using a virtual environment. The benchmark uses `time.perf_counter()` and measures policy evaluation on synthetic input data. It does not include network latency, database writes, or end-to-end API processing.

The automated test suite previously completed with 17 passing tests, including API validation, policy checks, duplicate-call prevention, and concurrent duplicate-insert verification. The final test run should be repeated before submission.

These are local prototype measurements, not production capacity guarantees. Hardware-specific and production-load testing would be required for reliable capacity estimates.

## 7. Trade-Off Analysis & Scalability Limits

SQLite simplifies local reproducibility but is not the intended multi-node production store. At 10× workload, database write contention and synchronous request processing are likely bottlenecks. A production design should introduce a durable queue, horizontally scaled stateless workers, a managed relational store, object storage for encrypted transcripts, backpressure, retry/dead-letter handling, and observability. Peak-load and latency tests are required before asserting 100,000-call capacity.

## 8. AI Assistance Audit Log
ChatGPT was used to assist with project scaffolding, code drafting, test planning, and documentation. During development, an initial design risk was identified: repeated submissions of the same call could inflate aggregate counts if deduplication existed only in application logic. The implementation was corrected by enforcing a database-level unique primary key on `call_id`, translating duplicate insert failures into explicit API/batch outcomes, and adding a concurrent duplicate-insert invariant test. All generated code and policy rules must be reviewed and validated by the candidate before submission.