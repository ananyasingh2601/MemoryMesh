# MemoryMesh architecture

```mermaid
flowchart LR
    N[Raw notice and fictional issuer metadata] --> X[Template parser or local Qwen span extraction]
    X --> V[Shared field and evidence validation]
    V --> P[Preview bound to exact input]
    P --> L[(SQLite source, claim and graph revisions)]
    Q[Policy context, effective date and known-by date] --> S[Indexed visible graph snapshot]
    L --> S
    S --> R[Deterministic projection and prerequisites]
    R --> E[Rule or abstention with evidence]
```

## Extraction and trust

The API accepts one fictional notice per transaction. Offline input uses 13 explicit fields. Ollama receives a JSON-quoted notice and returns proposed verbatim spans. The server verifies unique, literal quotes in the original Unicode text, rejects additional unverifiable prose, then normalizes the typed rule, scope and validity through the same path as the offline parser. Model tokens and latency are retained when returned. Source authority comes from the simulated issuer registry. Registrar and Placement Office can issue and correct rules. The CSE Department can assert within CSE. Alumni forwards are retained as inactive evidence. The model has no tools and never sets authority or decides a conflict.

A random preview ID is bound to the original payload, expires after 15 minutes and lives in a bounded process cache. A commit requires the identical payload. Saving a rejected record requires explicit quarantine. The notice is content-addressed by issuer and text. Repeats are idempotent; independent issuers can corroborate even with identical text. A named target must resolve to one authoritative claim in the same employer and cycle. An ambiguous target goes to review.

## Storage and the two clocks

SQLite stores immutable source records, typed claim documents, graph revision records, edge and operation rows. WAL and an immediate write transaction protect record and graph writes. The timestamp on a notice and claim starts at midnight IST for date-only values; the database stores UTC. Validity intervals are half-open. A query selects the latest graph revision at or before its knowledge cutoff and projects that graph on the requested effective date. Late-arriving records create new revisions for affected cutoffs while preserving earlier revisions. A two-clock query never reads future claims or graph edges. The workbench interprets **Known by** as the end of the selected day and uses an explicit local fixture clock when a cutoff is omitted.

## Decision rules

| Situation | Recorded relation and outcome |
|---|---|
| Authorized correction covers the target scope and remaining lifetime | Supersedes, REPLACE |
| Correction covers only a subset, or a temporary prerequisite applies | Qualifies, MODIFY |
| Unrelated context, different policy dimension or equal claims | COEXIST; overlapping independent agreement records corroboration |
| Unverified source or insufficient authority | REJECT; original text stays in the ledger |
| Applicable authoritative disagreement | Contradicts; query abstains with CONFLICT and competing spans |
| Missing, ambiguous or out-of-context prerequisite | REVIEW with explicit reason |
| Explicit revocation | Revokes target in the intersecting context and interval |
| Same issuer and same raw bytes | DUPLICATE; record counts stay stable |

A correction only masks its target within their overlapping effective interval and scope. The resolver follows correction links, enforces prerequisite validity and caps prerequisite traversal at 16 steps. If a successor is revoked, its predecessor stays superseded within the original overlap. An expired temporary exception ends its mask and exposes the baseline. When a missing dimension can change the result or its source evidence, the resolver asks for context. Confidence is a qualitative evidence status. Decimal arithmetic supports an optional minimum CGPA check through the API; the workbench reports individual rules.

## Evaluation and boundaries

Projection considers all visible claims for the exact employer and cycle. Indexed queries select the subject and knowledge time. A subject accepts up to 120 claim rows, and the ledger view displays up to 200 records per search. Pairwise classification and revision storage favor auditability at demo scale. Large workloads, production identity verification, general-purpose prose, document uploads, embeddings and external service integrations are outside this implementation. The fixed clock, scope dictionary, two policy predicates and actor registry are demo configuration.

Related work includes [Zep / Graphiti](https://arxiv.org/abs/2501.13956), [LongMemEval](https://arxiv.org/abs/2410.10813) and [W3C PROV](https://www.w3.org/TR/prov-overview/). MemoryMesh’s implementation focuses on scoped authority, replay and verifiable evidence.
