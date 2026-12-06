# Evaluation notes

Run from the repository root with `.venv/Scripts/python -m scripts.evaluate`. The script verifies the exact SHA-256 values of the frozen v1 inputs and separate gold labels before creating a fresh temporary SQLite database per case. Runtime code cannot read the gold file. The Evaluation view reads the saved report.

The benchmark has 33 developer-designed queries across eight categories. One late-notice case deliberately has before and after queries. All strategies share the same validated cohort of parsed notices, subject and knowledge cutoff. Lexical retrieval ranks word overlap with publication time and stable ID ties. Latest matching uses the exact context and effective interval. The stronger latest trusted baseline additionally excludes rejected issuer claims. These baselines retain their own decision rules and share the resolved evidence format.

Exact answer accuracy requires the right status, operator and value. Evidence accuracy checks allowed notice references and exact source slices among resolved responses. Abstention metrics group CONFLICT, REVIEW, NEED_CONTEXT and NO_EVIDENCE, and the exact-status metric still distinguishes those labels. The unsafe-resolution denominator is gold abstentions. Projection latency uses a shared preloaded SQLite snapshot, one warmup and 20 randomized passes per variant and case. Read `metrics.json` for actual timing and machine details and `cases.jsonl` for predictions, sources, reasons and per-case timings.

| Variant | Exact | Valid evidence on resolved predictions | Resolved on gold abstentions |
|---|---:|---:|---:|
| Lexical retrieval | 15/33 | 12/30 | 9/12 |
| Latest matching | 23/33 | 19/29 | 8/12 |
| Latest trusted | 25/33 | 21/29 | 8/12 |
| MemoryMesh | 33/33 | 21/21 | 0/12 |

The full resolver covered all three gold conflict evidence sets. On case f01 both authoritative notices apply and give different thresholds. Latest matching and latest trusted still give one threshold. On l03 the successor is revoked and its predecessor remains superseded, which the latest baselines cannot infer. The synthetic labels cover the policy semantics described before implementation. Results provide no estimate of real notice coverage, unseen issuer rules or production throughput. Few natural-language examples are insufficient to estimate extraction accuracy.

Run `.venv/Scripts/python -m scripts.probe_extraction` with the local Ollama model for the separate extraction sample. It checks two unseen supported notices and one ambiguous-date notice. Saved artifacts include observed usage, API wall-clock timings and outcomes. The query examples in that artifact use a test client in process and exercise server routing and SQLite.
