# MemoryMesh: technical defense notes

**Why is this AI-03 rather than a placement website?** The product decision is what to do with incoming memory. Ingestion records replace, modify, coexist, reject or unresolved decisions. Retrieval projects a persisted evidence graph for context and two clocks. Placement is the implemented adapter that makes those semantics testable.

**What is the AI component?** An optional local Qwen2.5-3B-Instruct model selects literal evidence spans from bounded prose. Shared validation checks those spans and fields. The offline template parser is deterministic and labeled as such. The contradiction engine is symbolic and testable. Queries need no model call.

**Could regex do the extraction?** For the currently supported sentence family, yes. The model component is a constrained extraction demonstration, not evidence of broad language understanding. Keeping an independent validator prevents unsupported model proposals from silently becoming policy. Broader extraction would need a larger labeled evaluation and richer schemas.

**Why not let the newest statement win?** Recency does not establish permission to correct a policy. A newer forward may be untrusted, or an official statement may contradict another without naming a correction. The engine requires explicit authorized intent and scope. Otherwise it preserves the conflict and abstains.

**How does MODIFY differ from REPLACE?** REPLACE covers the target's scope and remaining validity. MODIFY covers a subset, such as Data Analyst or one cohort, or a temporary interval. Both preserve the old source. Query-time masks determine where the old claim still applies.

**Does append-only storage mean you simply append memory?** Physical records are append-only for auditability. Their semantic influence changes through persisted typed edges and temporal projection. A superseded claim cannot keep winning current queries just because it is still stored.

**What do the two clocks mean?** Effective time asks when the policy applies. Knowledge time asks which records had been learned. A late correction can change today's interpretation of an earlier date without changing what the assistant knew before that correction arrived.

**What is confidence?** A qualitative evidence status with explicit reasons, not a probability. A verified match means the applicable configured official evidence agrees. It does not prove a real institution authenticated that issuer.

**How do dependencies work?** An exception names one prerequisite. The resolver checks its scope, validity, availability and masking recursively. A missing, circular or revoked prerequisite yields review. Traversal is capped at 16 levels.

**Can it work outside placement?** The normalized graph resolver accepts other values and predicates. The unscored server-version adapter demonstrates the portal's example through the same persistent engine. The public API, parser and UI remain placement-specific, so new domains still need explicit schema, source-authority and extraction adapters.

**What does 33/33 prove?** That this implementation matches the frozen developer-designed expected outcomes on those 33 queries. It does not prove general accuracy. All baselines share corpus, extraction and knowledge filters; the latest trusted baseline adds authority filtering. Model extraction is measured separately.

**What is original?** This implementation combines explicit correction intent, scoped overlap, two-clock replay, dependency validation and an inspectable evidence workbench. Temporal graphs already exist in related work, including Graphiti. We claim an original implementation and demonstration, not invention of temporal knowledge graphs.

**Where would it fail or need work?** Arbitrary prose, unsupported policy dimensions, ambiguous source references, production identity, high concurrency and large histories. The system rejects or asks for review when supported semantics cannot establish an answer. It is not a production hiring decision service.

**Why SQLite?** It provides local persistence, indexed snapshot reads and atomic transactions with few dependencies. Pairwise classification and revision storage trade scale for auditability. The subject cap is 120 claims; larger-scale performance has not been demonstrated.

**What was AI-assisted?** ChatGPT/Codex assisted specification, implementation, synthetic fixtures, tests, design and documentation. The participant remains responsible for understanding and defending the code. No other participant's work or confidential data is used.
