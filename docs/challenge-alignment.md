# SNH-AI-03 alignment audit

Reviewed against the [official AI challenge](https://snh.hiringspectov.com/tracks/ai/) and [submission form](https://snh.hiringspectov.com/submission/) on 6 December 2026. Rules and presentation format were retrieved on 5 December and are recorded in `official-review/`. This is an implementation audit, not organizer approval.

## Requirement-first interpretation

The challenge concerns updating an AI agent's memory when information changes, conflicts, duplicates an existing fact, or applies only in a particular context. Correct retrieval needs to distinguish historical truth from current truth and retain the evidence behind each decision. The required outputs are a memory graph, contradiction and temporal reasoning, provenance, contextual retrieval and a deliberate conflicting-input demonstration. Four update outcomes and dependency/confidence information are explicit requirements.

The portal illustrates this with a server moving from Python 3.10 to 3.12. It does not prescribe servers as the application domain, require a chat interface, mandate a vector database, or specify three models. The three-component/dynamic-routing requirement belongs to AI-02 and does not apply to this entry.

**Verdict:** MemoryMesh addresses AI-03. Placement notices are its implemented domain adapter and demonstration. The engine performs real persisted memory decisions. It is not a universal arbitrary-text memory product: public input schemas, issuer permissions and UI remain placement-specific. The submission must preserve that distinction.

## Evidence matrix

| Official capability | Implemented behavior | Verification and boundary |
|---|---|---|
| Replace | Authorized full correction records `supersedes`; earlier evidence remains stored | `test_operations_and_rejected_forward`; server example B replaces A; mask applies from effective time |
| Modify | Partial correction/exception qualifies only the shared scope and interval | Role/cohort tests and actual browser ingestion; other roles retain their base rule |
| Coexist | Disjoint contexts, times or dimensions retain independent claims; equal independent statements corroborate | `test_demo`, independent-issuer regression and frozen context cases |
| Reject | Unverified or unauthorized claim is inactive; malformed source may be quarantined | Rejected-forward, scope-grant, prompt-text tests; explicit quarantine required by API |
| Temporal validity | Half-open validity intervals, effective date and knowledge cutoff; preserved history | Historical demo, late-arrival revisions, temporary exception and revocation tests |
| Provenance | Immutable source text/hash/issuer, literal span offsets, source/claim IDs and `derived_from` edges | Exact source slicing in tests; browser source inspector; model output cannot establish authority |
| Confidence | Explained evidence states: verified match, conflict, review, missing context or no evidence | Resolver responses and visible status; qualitative, not a calibrated probability or per-claim numerical certainty |
| Contradictions | Persisted `contradicts` edges; incompatible trusted overlap yields abstention and both sources | `test_conflict_and_missing_context`; browser conflict demonstration; latest trusted baseline failure |
| Context | Subject/cycle, policy dimension, role, branch, cohort; intersections are conjunctive | Golden outputs, missing-context check, separate same-number employer corrections |
| Dependencies | Explicit prerequisite edge; recursive applicability, missing/cyclic/masked handling, depth cap | Dependency, cyclic and revoked-prerequisite tests; one named prerequisite per exception |
| Memory graph | SQLite source/claim nodes, typed edges, immutable graph revisions and operation events | Restart API test and graph endpoint; interactive graph plus accessible relationship list |
| Contextual retrieval | Indexed subject/time snapshot followed by full scoped projection | No top-k removal of conflicts; all visible claims considered up to explicit subject capacity |
| Conflicting demonstration | Official correction, untrusted forward, two trusted incompatible claims, context and time replay | Browser workbench, source evidence and local demo recording |
| AI memory implementation | Optional Qwen span extraction followed by shared validation and deterministic resolution | Three recorded real local model probes; current offline mode explicitly labeled. Supported prose is bounded |

## Independent checks added during this audit

`python -m scripts.server_memory_example` verifies eight scenarios through the existing `Ledger`, `classify` and `resolve` path: current 3.12, historical 3.10, knowledge before the migration was learned, production unchanged by staging correction, staging 3.13, unverified forward excluded, trusted conflict and history after restart. The fixture produces COEXIST, REPLACE, MODIFY, REJECT and CONFLICT events.

This is a small authored adapter at the normalized engine boundary. It supplies explicit synthetic metadata and reuses the legacy storage subject keys. It does not prove that the HTTP placement parser can ingest server prose. No runtime rule was added to produce these answers. It remains outside the scored benchmark.

`python -m scripts.verify_frozen` rechecked 132 saved predictions (33 queries × four variants), including evidence and expected reason fields. All match. The frozen input/gold hashes and previous measured timings are retained. `python -m pytest -q` passed 23 tests with one existing Starlette/AnyIO deprecation warning.

## Material limitations and defenses

- The model proposes five literal spans from a documented family of sentences. Regex/schema validation narrows what is accepted. An LLM is not necessary for template inputs and never decides authority or final rule applicability.
- Issuer identity is a fictional administrative selection, not authentication. There is no production authorization boundary or internet-facing deployment.
- Public policy types are minimum CGPA and application mode. Strict inequalities, deadline reasoning, arbitrary documents, multiple claims per notice and unconstrained prose need additional adapters/semantics. The separate deadline correction fixture retains deadlines as source context only.
- The storage graph uses JSON claim bodies plus indexed subject/knowledge columns. Classification is pairwise and revisions duplicate edge state. A 120-claim subject cap and 200-record ledger display cap are explicit demo-scale limits. No production scalability claim is supported.
- Deduplication covers identical raw text from the same issuer. Semantically equivalent rewordings are not guaranteed to merge. Independent agreeing evidence is retained.
- Historical knowledge time is supplied as simulation metadata; this is an audit/replay prototype, not a tamper-proof production clock.
- The 33-query benchmark was designed by the same developer workflow as the engine. Perfect synthetic performance is not independent validation or real-world accuracy. No LongMemEval or commercial-system comparison was run.

## Submission interpretation

Lead with the reusable scoped memory decisions, then demonstrate them through placement policies. Show the source graph and both clocks, not only a CGPA answer. Present the server example as an additional unscored engine check. Keep model limitations and issuer simulation visible. This audit found no missing mandatory output that requires changing the chosen demo domain.

Final administrative readiness is separate: confirmed participant details, an organizer-issued Project ID, accessible deck/source/video links and explicit submission authorization remain required. The portal gives 6 December 2026 as the deadline; an exact cutoff hour was not displayed on the inspected pages.
