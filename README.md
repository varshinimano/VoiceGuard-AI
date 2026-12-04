# VoiceGuard AI — Yubi Problem Statement 4

**AI Voice Agent Safety & Invariant Verification**

VoiceGuard AI is a transcript-based auditing prototype that evaluates automated-agent conversations against a deterministic set of configurable safety policies. It stores audit outcomes, classifies risk, exposes REST endpoints, and provides a browser dashboard.

> **Scope:** This version audits text transcripts. It does not perform speech-to-text, listen to live calls, or claim production deployment at 100,000 calls/day. Its rule set is illustrative and must be reviewed against the organisation's actual policies before operational use.

## Features

- Five deterministic policy checks: unsubstantiated guarantees, credential/OTP requests, missing AI disclosure, selected unsafe instructions, and coercive language.
- Per-call risk score, risk level, safety score, and matched evidence.
- SQLite persistence with WAL mode and a unique `call_id` primary key.
- Duplicate-call rejection (HTTP 409) to prevent double-counting.
- Batch audit endpoint with per-record outcomes.
- Dashboard for auditing transcripts and viewing audit history.
- Unit, API, edge-case, and concurrency/invariant tests.
- Local benchmark script for policy-engine throughput.
- Sample evaluation script that audits the supplied sample transcripts and starts the dashboard.

## Architecture / Execution Flow

```text
Browser dashboard / API client
          |
          v
       Flask API
          |
          v
      AuditService
          |
          +---- Input validation
          |
          v
  Deterministic Policy Engine
          |
          +---- Findings per policy
          +---- Risk score / risk level
          +---- Safety score
          |
          v
    SQLite Repository
          |
          +---- Unique call_id invariant
          +---- WAL + indexed history
          |
          v
   Dashboard / JSON reports
```

### Risk Model

Each finding contributes a severity weight:

- Low = 10
- Medium = 25
- High = 50
- Critical = 75

The call risk score is the sum of the finding weights, capped at 100.

Risk bands:

- Low: 0–24
- Medium: 25–49
- High: 50–74
- Critical: 75–100

Safety score is calculated as:

`100 - risk_score`

These are transparent engineering heuristics, not calibrated probabilities of harm. The policy engine is deterministic and explainable, but it can produce false positives and false negatives.

## Repository Structure

```text
yubi-challenge/
├── README.md
├── SUBMISSION.md
├── Dockerfile
├── Makefile
├── requirements.txt
├── .gitignore
├── LICENSE
├── data/
│   └── sample_calls.json
├── scripts/
│   ├── benchmark.py
│   └── run_demo.py
├── src/
│   ├── run.py
│   ├── voiceguard/
│   │   ├── __init__.py
│   │   ├── app.py
│   │   ├── config.py
│   │   ├── policies.py
│   │   ├── service.py
│   │   └── storage.py
│   └── static/
│       ├── index.html
│       ├── styles.css
│       └── app.js
└── tests/
    ├── conftest.py
    ├── test_api.py
    ├── test_edge_cases.py
    ├── test_invariants.py
    └── test_policies.py
```

## Setup and Execution

### Requirements

- Python 3.12 recommended.
- pip.
- Windows, Linux, or macOS.

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd yubi-challenge
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

**Linux/macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

The dependency versions are pinned in `requirements.txt` for reproducibility.

### 4. Run the sample evaluation

After installing dependencies, execute this single command from the project root:

```bash
python scripts/run_demo.py
```

This command:

1. Loads the sample transcripts from `data/sample_calls.json`.
2. Submits them to the batch audit API.
3. Displays the number of successfully audited records.
4. Starts the Flask dashboard.

The current sample evaluation contains five records. A successful run should display:

```text
Sample records loaded: 5/5
VoiceGuard AI is running at http://127.0.0.1:8000
```

Open the following address in your browser:

http://127.0.0.1:8000

The sample evaluation uses synthetic data and runs locally.

## API Reference

### POST `/api/audit`

Audits one transcript.

Example request:

```json
{
  "call_id": "CALL-1001",
  "agent_id": "support-agent-01",
  "customer_id": "CUSTOMER-01",
  "transcript": "Hello, I am an AI assistant. How can I help?"
}
```

Returns HTTP 201 with findings and scores. Reusing a `call_id` returns HTTP 409.

### POST `/api/audit/batch`

Accepts a JSON array containing multiple call objects.

Returns one outcome per input record. Duplicate and invalid records are reported individually.

Maximum batch size is controlled by `VOICEGUARD_MAX_BATCH_SIZE` (default: 1000).

### Other Endpoints

- `GET /api/health`
- `GET /api/policies`
- `GET /api/calls?limit=100`
- `GET /api/calls/{call_id}`
- `GET /api/stats`

## Tests and Benchmark

Run automated tests:

```powershell
$env:PYTHONPATH="src"
python -m pytest -v
```

Run the benchmark:

```bash
python scripts/benchmark.py
```

The benchmark evaluates the policy engine using synthetic inputs and reports elapsed time and throughput for 100, 1,000, and 5,000 records.

Benchmark results depend on the machine and runtime. The measurements represent local in-memory policy evaluations, not complete API or database throughput.

## Invariants

1. `call_id` is mandatory and unique. Duplicate inserts are rejected by the database primary key.
2. Invalid or empty transcripts are rejected before persistence.
3. Risk scores remain within the range 0–100.
4. Batch processing returns an outcome for each supplied item.
5. Findings are de-duplicated by policy and matched phrase.
6. Concurrent attempts to insert the same ID result in exactly one stored record.

## Scalability Design for 100,000 Daily Calls

100,000 calls per day averages approximately 1.16 calls per second, although peak traffic can be significantly higher.

A production architecture could introduce:

- A durable queue such as Kafka or Amazon SQS between ingestion and workers.
- Horizontally scaled stateless audit workers.
- A managed relational database for call metadata and findings.
- Encrypted object storage for transcripts with retention controls.
- Backpressure, retries, dead-letter queues, and idempotency keys.
- Monitoring, metrics, tracing, and alerts.

Peak-load and latency testing would be necessary before claiming production capacity.

## Security and Privacy

- Use synthetic transcripts for demonstrations. Do not upload real customer secrets.
- Production deployment requires authentication, authorization, TLS, encryption at rest, audit access controls, retention/deletion policies, and privacy/legal review.
- This demonstration intentionally has no public authentication layer and must not be exposed to the internet as-is.
- Current checks are illustrative phrase rules. A real system requires versioned policy definitions, domain-specific review, multilingual evaluation, human escalation, and false-positive/false-negative monitoring.