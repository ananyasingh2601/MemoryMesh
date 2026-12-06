# Unscored notice-correction smoke test

This is an offline ingestion/API regression test inspired by the user's paraphrase of placement-office notices, added on 4 December 2026 IST. It is **not part of the scored benchmark**, independent blind evaluation, or a reproduction of the original university records.

The user cited [RGUKT placement archive page 4](https://hub.rgukt.ac.in/hub/tnp/index/4) and [page 3](https://hub.rgukt.ac.in/hub/tnp/index/3). Direct retrieval failed during implementation. The fixture relies on the supplied paraphrase, not a claim that these pages were independently verified. Neither the test nor the app fetches the archive.

## Fictionalization and scope

Dexur becomes **Dovetail Example Systems**; Transcon becomes **Trillium Example Works**. The issuer is the existing fictional Meridian Placement Office. All dates, original notice numbers, cycle/cohort/role scopes and Trillium's original 7.5 cutoff are invented test setup. The important supplied features are the reduction from strictly above 8 to 6.5, a separate EEE correction to 7, and both corrections having the same literal reference **014**. The fixture deliberately also shares original reference **013** across the two employers.

The original strict cutoff is manually normalized to `Value: 8.001`: the existing query contract accepts at most three decimal places, so `CGPA > 8` is equivalent to `CGPA >= 8.001` on that supported grid. Boundary checks verify that 8.000 fails, 8.001 passes, and unsupported 8.0001 is rejected. This is an explicit fixture normalization, not newly implemented strict-operator extraction or unrestricted numerical precision.

The original and revised application deadlines are fictional source-context text retained verbatim in the source records. They are **not** extracted deadline claims, and do not set `valid_until`. Deadline reasoning remains unsupported. The test proves CGPA criteria only, not overall placement eligibility.

## Expected behavior

| Context | Before correction | After correction |
|---|---|---|
| Dovetail, CSE, CGPA 7.2 | Fails CGPA criterion | Passes at 6.5 |
| Dovetail, EEE, CGPA 6.8 | — | Passes at 6.5 |
| Trillium, EEE, CGPA 6.8 | — | Fails at 7 |
| Trillium, CSE | — | No applicable evidence |

Both correction arrival orders run through real FastAPI preview, span validation, commit, SQLite persistence, contextual query, ledger, graph and source endpoints using TestClient. The test checks historical effective-date replay and knowledge cutoff, exact-threshold behavior, source/claim identity separation, within-employer correction edges, duplicate ingestion and reopening the same database with a new application instance. Each run uses pytest's temporary directory and disables normal demo seeding; it never mutates the live workbench.

## Run and evidence

```powershell
.venv/Scripts/python -m pytest -q tests/test_notice_corrections_smoke.py
.venv/Scripts/python -m pytest -q
```

Observed: **2 smoke cases passed** (the two arrival orders); **22 total tests passed**, with one existing Starlette/AnyIO deprecation warning. No AI model call was made. This validates the accurately labeled offline template ingestion path.

Fixture: `tests/fixtures/notice_corrections_smoke.json`. Assertions: `tests/test_notice_corrections_smoke.py`. The only runtime extensions are accepting numeric-leading notice references and adding EEE as an explicit branch in extraction/query validation. Extractor version is now 1.1. Existing reference strings are not renamed; subject filtering still scopes references by employer and cycle.

An additional regression run compared all **132 predictions** (33 frozen queries × four variants) with the existing saved predictions, including values, status, citations, evidence validity, conflict coverage and reason codes. All matched. Exact counts remained 15/33, 23/33, 25/33 and 33/33. `output/notice-corrections-smoke/regression.json` records the fixture hash and unchanged hashes of all evaluation and result files. Saved timing measurements were not replaced. New smoke-test results are not included in those totals.

Remaining limitation: handwritten template normalization is not evidence that the local model understands arbitrary real-world prose or deadline changes. Reused references within the same employer/cycle can still require ambiguity review; the guarantee tested here is separation across employers.
