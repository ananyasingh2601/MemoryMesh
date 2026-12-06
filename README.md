# MemoryMesh

MemoryMesh resolves conflicting memories against context and two independent clocks. The fictional Meridian Institute workbench shows which placement rule applies, cites the original notice, and abstains when official sources disagree. Built for SNH’26, AI track, challenge SNH-AI-03.

![Workbench showing a sourced answer and memory graph](output/playwright/reference-workbench-1366.png)

## Run locally

Use Python 3.11+ and uv. The lock was tested on Windows with Python 3.11.9.

```powershell
uv venv --python 3.11
uv pip sync requirements.lock.txt
.venv/Scripts/python -m uvicorn app.main:app --host 127.0.0.1 --port 8765
```

Open http://127.0.0.1:8765. The app initializes SQLite and seeds fictional notices on startup. Seed writes are idempotent. To start a fresh session, set `$env:MEMORYMESH_DB = 'var/new-demo.sqlite3'` before launching. The app reads these settings from the process environment.

### Try the workbench

The root page opens the warm-toned Overview, with a live role-sensitive policy example and the current local ledger count. Use **Open workbench** or go directly to `/#workbench`. The interface takes visual inspiration from [Nixtio’s banking dashboard](https://dribbble.com/shots/27627802-Banking-Dashboard-UI-Design); the reference and adaptation are documented in [DESIGN.md](DESIGN.md).

- Start with **Analyst · 4 Dec** (7 CGPA, Notice B). Select **Cloud Ops · 4 Dec**, then **Compare edited context** (7.5 CGPA, Notice A). Resolve **Analyst · 2 Dec** to replay the older policy.
- Resolve **Delayed notice**, move **Known by** from 4 to 5 December, then compare. The effective date stays at 4 December and the answer changes from 7.8 to 7.2.
- Resolve **Official conflict** to see competing quotes and **Cohort exception** to inspect a prerequisite.
- In **Ingest**, change the sample's reference and value, preview the verified span and commit. Open the ledger and query the affected role and date.
- Use **Evaluation** for exact predictions, baseline differences and measured projection times.

### Optional local extraction

Start Ollama on `127.0.0.1:11434` with local `qwen2.5:3b` and choose **Local model (Ollama)**. Load the prose example for supported sentence forms. Metadata supplies a fictional issuer, issue date and observation date. The resolver makes zero model calls for queries.

Offline input uses the sample's 13 fields, one per line. Use comma-separated roles, branches or cohorts, or explicit `ALL`. Use an explicit effective date and `Until: OPEN` for open-ended validity. Available actions are `assert`, `correct`, `exception` and `revoke`. Corrections, exceptions and revocations require a named `Target`. Only exceptions use a named `Requires`. Revocations use `Value: NONE`. CGPA uses decimal comparison. Application mode can be `portal` or `campus_desk`.

## Verification and results

The [requirement-by-requirement audit](docs/challenge-alignment.md) maps the implementation to SNH-AI-03. The placement workbench is the public domain adapter. A separate [server-version example](scripts/server_memory_example.py) exercises the same normalized storage/resolver path with Python 3.10/3.12 history, scoped updates and conflict abstention. It is an authored unscored adapter, not a server-prose ingestion feature.

```powershell
.venv/Scripts/python -m pytest -q
.venv/Scripts/python -m scripts.verify_frozen
.venv/Scripts/python -m scripts.server_memory_example
.venv/Scripts/python -m scripts.evaluate
.venv/Scripts/python -m scripts.probe_extraction
```

The benchmark verifies the frozen input and gold hashes. It scored the full resolver **33/33 exact** versus **15/33 lexical**, **23/33 latest matching** and **25/33 latest trusted**. MemoryMesh cited valid evidence in 21/21 resolved responses and abstained on all 12 gold abstentions. These are developer-designed synthetic cases. The separate model probe validated two unseen supported notices and identified one ambiguous date.

`verify_frozen` checks predictions without replacing saved timing artifacts. `evaluate` reruns and replaces the measured benchmark report, so archive it first if preserving a historical run. `probe_extraction` requires a running local model and replaces its extraction report. The submitted model measurements are dated 4 December; the 6 December audit verified offline operation while Ollama was unavailable. The current full test suite contains 23 passing tests. See [submission readiness](submission/READINESS.md) for deliverables and remaining administrative steps.

[Architecture](docs/architecture.md) covers the evidence model, clocks and dependencies. [Evaluation notes](results/eval_notes.md), [metrics](results/metrics.json) and [model probe](results/extraction.json) contain reproducible results. [Disclosures](docs/disclosures.md) records AI assistance, dependency licenses and limits.

The separate [notice-correction smoke test](docs/notice-corrections-smoke.md) fictionalizes a user-supplied real-world example, verifies two different employers' corrections both numbered `014`, and checks before/after CGPA results. Run `.venv/Scripts/python -m pytest -q tests/test_notice_corrections_smoke.py`. It uses temporary databases, requires no archive or model access, and is excluded from the scored benchmark. Numeric notice references and branch `EEE` are supported. Strict `> 8` is explicitly normalized on the supported three-decimal grid; revised deadlines are retained only as source context.

[Form draft](submission/form-draft.md), [presentation content](submission/presentation.md) and [demo script](submission/demo-script.md) follow the organizer's requirements. The prototype supports two policy dimensions, bounded prose, simulated issuer permissions and one local SQLite ledger. [AI challenge](https://snh.hiringspectov.com/tracks/ai/) · [Official rules](https://snh.hiringspectov.com/rules/)
