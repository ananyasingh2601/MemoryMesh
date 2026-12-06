"""Recheck all frozen predictions without replacing recorded timing artifacts."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from app.baselines import predict
from app.contracts import Notice, Query, instant
from app.extraction import prepare
from app.resolver import resolve
from app.storage import Ledger
from scripts.evaluate import load, score, VARIANTS, ROOT


def verify():
    manifest, cases, gold = load()
    previous = [json.loads(row) for row in (ROOT/"results/cases.jsonl").read_text().splitlines()]
    previous = {(r["case_id"],r["variant"]):r for r in previous}
    counts = dict.fromkeys(VARIANTS, 0)
    with TemporaryDirectory() as folder:
        for case, answer in zip(cases, gold, strict=True):
            ledger = Ledger(Path(folder)/(case["case_id"]+".sqlite"))
            for row in sorted(case["notices"], key=lambda n: instant(n["known_at"])):
                ledger.save(prepare(Notice.model_validate(row)))
            query = Query.model_validate(case["query"])
            known = instant(query.known_at)
            snapshot = ledger.snapshot(query.employer, query.cycle, known)
            for variant in VARIANTS:
                result = resolve(snapshot, query, known) if variant == "memorymesh" else predict(variant, snapshot, query, case["question"])
                row = score(case, answer, variant, result, ledger)
                old = previous[(case["case_id"], variant)]
                for key in ("status","value","operator","support","exact","valid_evidence","conflict_covered","expected_reason_present"):
                    assert row[key] == old[key], (case["case_id"],variant,key)
                counts[variant] += row["exact"]
    return dict(frozen_queries=len(cases), predictions_verified=len(cases)*len(VARIANTS),
                exact_counts=counts, fixture_sha256=manifest["sha256"],
                timing="Previous measured timings retained; this is a prediction regression check.")


if __name__ == "__main__":
    result=verify()
    Path("results/audit-regression.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
