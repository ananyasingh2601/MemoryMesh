"""Run v1 against frozen inputs and independently specified outcomes."""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import platform
from random import Random
from statistics import median, quantiles
from tempfile import TemporaryDirectory
from time import perf_counter

from app.baselines import predict
from app.contracts import Notice, Query, instant
from app.extraction import prepare
from app.resolver import resolve
from app.storage import Ledger

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ("lexical", "latest", "latest_authorized", "memorymesh")
REPEATS = 20


def load():
    manifest = json.loads((ROOT / "eval/manifest.json").read_text(encoding="utf-8"))
    lists = []
    for kind in ("inputs", "gold"):
        payload = (ROOT / "eval" / f"{kind}.jsonl").read_bytes()
        assert hashlib.sha256(payload).hexdigest() == manifest["sha256"][kind]
        rows = [json.loads(line) for line in payload.splitlines()]
        assert [row["case_id"] for row in rows] == manifest["case_ids"]
        lists.append(rows)
    return manifest, *lists


def ratio(n, denominator):
    return {"count": n, "n": denominator, "percent": round(100 * n / denominator, 2) if denominator else None}


def summarize(rows, times):
    abstained = [r for r in rows if r["status"] != "RESOLVED"]
    expected_abstain = [r for r in rows if r["gold"]["status"] != "RESOLVED"]
    correct_abstention = sum(r["status"] != "RESOLVED" for r in expected_abstain)
    resolved = [r for r in rows if r["status"] == "RESOLVED"]
    conflicts = [r for r in rows if r["gold"]["status"] == "CONFLICT"]
    groups = defaultdict(list)
    for row in rows:
        groups[row["category"]].append(row["exact"])
    return dict(
        exact=ratio(sum(r["exact"] for r in rows), len(rows)),
        evidence=ratio(sum(r["valid_evidence"] for r in resolved), len(resolved)),
        conflict_evidence=ratio(sum(r["conflict_covered"] for r in conflicts), len(conflicts)),
        abstention_precision=ratio(correct_abstention, len(abstained)),
        abstention_recall=ratio(correct_abstention, len(expected_abstain)),
        unsafe_resolution=ratio(len(expected_abstain) - correct_abstention, len(expected_abstain)),
        category={key: ratio(sum(group), len(group)) for key, group in groups.items()},
        present_historical={key: ratio(sum(r["exact"] for r in group), len(group))
                            for key in ("present", "historical")
                            if (group := [r for r in rows if r["time_slice"] == key])},
        latency_ms={"n": len(times), "median": round(median(times), 4),
                    "p95": round(quantiles(times, n=100, method="inclusive")[94], 4)},
    )


def score(row, gold, variant, result, store):
    cited = result["selected"]
    references = [claim["ref"] for claim in cited]
    valid_spans = all(
        store.source(c["source_id"])["source"]["raw_text"][c["evidence"]["start"]:c["evidence"]["end"]]
        == c["evidence"]["quote"] for c in cited
    )
    exact = (result["status"], result["operator"], result["value"]) == (
        gold["status"], gold["operator"], gold["value"]
    )
    codes = set(result["excluded"].values()) | {result["reason"]}
    return dict(case_id=row["case_id"], category=row["category"], variant=variant,
                time_slice="historical" if row["history"] else "present", status=result["status"],
                operator=result["operator"], value=result["value"], support=references,
                source_ids=[c["source_id"] for c in cited], gold=gold, exact=exact,
                valid_evidence=bool(cited) and valid_spans and set(references) <= set(gold["support"] or []),
                conflict_covered=result["status"] == "CONFLICT" and valid_spans
                and set(gold["competing"] or []) <= set(references),
                expected_reason_present=gold["reason"] in codes if gold["reason"] else None,
                reason_codes=sorted(codes - {None}))


def main():
    manifest, cases, answers = load()
    rng = Random(20261204)
    by_variant = {variant: [] for variant in VARIANTS}
    times = {variant: [] for variant in VARIANTS}
    extraction = dict(raw_notices=0, valid_claims=0, rejected_by_validation=0)
    details = []
    with TemporaryDirectory() as folder:
        for case, gold in zip(cases, answers, strict=True):
            store = Ledger(Path(folder) / (case["case_id"] + ".sqlite"))
            raw_rows = sorted(case["notices"], key=lambda row: instant(row["known_at"]))
            for row in raw_rows:
                prepared = prepare(Notice.model_validate(row))
                extraction["raw_notices"] += 1
                extraction["valid_claims" if prepared["claim"] else "rejected_by_validation"] += 1
                store.save(prepared)
            query = Query.model_validate(case["query"])
            known = instant(query.known_at)
            snapshot = store.snapshot(query.employer, query.cycle, known)

            def run(variant):
                if variant == "memorymesh":
                    return resolve(snapshot, query, known)
                return predict(variant, snapshot, query, case["question"])

            case_times = {variant: [] for variant in VARIANTS}
            for variant in VARIANTS:
                detail = score(case, gold, variant, run(variant), store)
                by_variant[variant].append(detail)
                details.append(detail)
            order = list(VARIANTS)
            for _ in range(REPEATS):
                rng.shuffle(order)
                for variant in order:
                    start = perf_counter()
                    run(variant)
                    milliseconds = (perf_counter() - start) * 1000
                    times[variant].append(milliseconds)
                    case_times[variant].append(milliseconds)
            for detail in details[-len(VARIANTS):]:
                detail["median_projection_ms"] = round(median(case_times[detail["variant"]]), 5)

    revision = hashlib.sha256()
    for path in sorted((ROOT / "app").glob("*.py")) + [Path(__file__)]:
        revision.update(path.read_bytes())
    metrics = dict(status="measured", dataset="Developer-designed synthetic placement benchmark",
                   version=manifest["version"], queries=len(cases), recorded_ist=datetime.now(
                       timezone(timedelta(hours=5, minutes=30))).isoformat(timespec="seconds"),
                   code_sha256=revision.hexdigest(), fixture_sha256=manifest["sha256"], python=platform.python_version(),
                   machine=platform.platform(), processor=platform.processor(),
                   timing="Query-only in-memory projection on a shared SQLite snapshot; excludes I/O and extraction.",
                   repetitions=REPEATS, warmup_per_case_variant=1, model="Offline templates", token_usage=None,
                   extraction=extraction, variants={v: summarize(by_variant[v], times[v]) for v in VARIANTS},
                   failures=[r for r in details if not r["exact"]])
    root = ROOT / "results"
    root.mkdir(exist_ok=True)
    (root / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    (root / "cases.jsonl").write_text("".join(json.dumps(r) + "\n" for r in details), encoding="utf-8")
    for variant in VARIANTS:
        report = metrics["variants"][variant]
        print(f"{variant}: {report['exact']} | evidence {report['evidence']} | unsafe {report['unsafe_resolution']}")
    for row in by_variant["memorymesh"]:
        if not row["exact"] or row["expected_reason_present"] is False:
            print("Full engine discrepancy:", row["case_id"], row["status"], row["reason_codes"])


if __name__ == "__main__":
    main()
