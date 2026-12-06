# Evaluation protocol — predeclare before tuning

Goal: demonstrate which memory reasoning features help, not prove general superiority. Use fictional records only. All numbers below are test design targets, not results.

## 1. Acceptance tests (development)
Create independent fixtures for each scenario, so contradictions in one cannot affect another. Use explicit IST timestamps, scope and authority grants. Seed A/B/C as in BUILD_SPEC. Test Data Analyst Dec 4=7.0/B, Cloud Ops Dec 4=7.5/A, Data Analyst Dec 2=7.5/A. Test both clocks with late correction. Test each REPLACE/MODIFY/COEXIST/REJECT event, independent corroboration, duplicate ingestion (same DB counts after repeat), conflicting official sources, full/partial interval overlap, branch/cohort intersections, wildcard vs unknown, exact start/end instants, decimal threshold boundary, other employer/cycle, explicit full correction, out-of-order arrival, revoked successor without resurrection, temporary exception expiry, missing/false dependency, dependency cycles, missing role/date, unverified or unauthorized correction, invalid schema/date/evidence, prompt injection text, unavailable provider, restart persistence, query graph includes actual typed edges. For each assert status, normalized value, evidence ID and reason codes. Include one end-to-end API test with new raw notice, preview, commit, query and graph read after restart. Do not assert only HTTP 200.

## 2. Held-out synthetic benchmark
Generate fresh fictional employers/cycles and values distinct from development fixture before tuning. Aim 32 cases, 4 in each category below. Keep inputs and gold separate; record version, SHA256 and case IDs before running. Independent expected answers derived by manual rule analysis, not output of resolver. Do not edit gold to match implementation; log genuine gold corrections separately. If Codex authors both fixture and engine, report developer-designed synthetic benchmark, not independent blind test. If time allows ask user to supply a few unseen cases after freeze. Split dev and eval corpus. No benchmark-specific rules or output keys in runtime.

| Category | Four case archetypes |
|---|---|
| Updates | full authorized replacement; future-effective update; old notice arriving late; explicit correction from authorized issuer |
| Context | role exception; branch exception; cohort exception; independent employer/cycle |
| Time | before correction; at exact valid_from; at exclusive valid_until; known-before versus known-after late correction |
| Reliability | unverified latest; unauthorized cross-scope update; exact duplicate; independent corroboration |
| Conflict | equal-authority contradiction; overlapping multidimensional conflict; nonoverlapping claims; conflicting authorized notices without update intent |
| Dependencies | base + applicable exception; missing base; dependency not met; cyclic dependency |
| Missing/invalid | ambiguous role; missing effective date in notice; no evidence; invalid evidence span |
| Lifecycle | explicit revocation; temporary exception expires; no resurrection after revoking replacement; future knowledge excluded |

For each case: case_id, category, immutable sources + claim proposals/metadata, query context + natural-language question where relevant, effective_at, known_at. Gold: status, normalized value/operator if resolved, set of acceptable support claim IDs, required competing IDs if conflict, expected reason categories, not-applicable fields null. If a case contains two queries, score them separately and report actual n. Ensure mixture of resolved and abstention cases. Document exact semantics; omit unresolved product semantics from numerical scoring only with explicit disclosure.

## 3. Comparable variants
All share same raw corpus, extracted/validated claims, subject IDs, query input and known-time cutoff. Baseline A: lexical search FTS5/BM25 or documented word overlap, top claim by retrieval score; no effective-time, authority or scope resolution beyond subject/cycle lookup. No secret access to gold; deterministic tie rule. Baseline B: latest eligible matching notice by issued_at (tie deterministic), match exact scope, valid interval and known-time cutoff; no correction-chain, provenance authority prioritization or dependencies; it may pick a rumor. To avoid strawman, optionally add B+ which excludes unverified sources and still uses latest-wins. Full MemoryMesh: same corpus and retrieval, full resolver. Keep common filters explicit. If optional semantic or LLM RAG baseline runs, record model, prompt, costs and exact evaluation; otherwise don't imply an LLM comparison. Optional ablations disable authority, temporal reasoning, dependencies or scope one at a time; only if core done. Do not introduce different inputs or make baseline artificially fail. Gold never accessible by runtime.

## 4. Metrics and artifacts
- Exact answer/status accuracy: correct status plus exact normalized operator/value when resolved / all evaluated queries. Report count/n and percentage; break down category and current/historical.
- Evidence correctness: resolved predictions with allowed source and exact valid span / resolved predictions; conflict evidence coverage separately. Missing denominator => N/A.
- Abstention precision: correct abstentions / all abstentions. Recall: correct abstentions / all gold abstentions. Explicitly define abstention statuses (CONFLICT, REVIEW, NEED_CONTEXT, NO_EVIDENCE); exact status still matters for accuracy.
- Unsafe/incorrect resolution rate on gold abstain cases. Report numerator and denominator.
- Extraction separate: unseen supported raw texts, compare field correctness and span validity; report actual examples, mode/model, failures. Template parser evaluated only on supported formats; don't conflate with natural-language extraction.
- Latency: wall clock perf_counter for identical query-only variants, same machine/corpus, warmup and number of repetitions, median and optional p95; report query-only vs end-to-end separately. Record Python/OS/CPU/RAM, model/provider/GPU if applicable, cold/warm, number of calls, token usage where returned and estimated cost only with pricing basis. No arbitrary zeros for missing data. If measuring scale, separate script with clearly labeled synthetic 100/1k/10k sizes, actual runtime and query plans; not proof of production scaling.
- Save `results/metrics.json`, per-case CSV or JSONL (predicted vs gold, source IDs, timing, failure reason), `results/eval_notes.md`, frozen corpus/gold hashes and reproducible command. Include date, commit/hash, versions, actual n, model/adapter configuration. Keep secrets out. UI reads these exact artifacts. If no results yet, display “Not evaluated.” If failures occur, show at least one real failure; if no failures, explicitly note and describe untested cases rather than inventing one.

## 5. Internal quality gates (not official scores)
Aim 100% development golden and critical safety cases; no fabricated sources or future leakage; held-out accuracy and evidence outperform simple baselines if actual results support it. Report gaps, no guarantee of winning. A weaker actual result is preferable to manipulated evaluation. Run test suite, clean setup, end-to-end UI, screenshot at laptop dimensions, source/license check and evaluator link checks before submission.
