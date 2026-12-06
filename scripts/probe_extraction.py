"""Measure live local extraction separately from the resolver benchmark."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import json
from urllib.request import urlopen

from fastapi.testclient import TestClient

from app.fixtures import PRIMARY, notice
from app.main import create_app

BASE = "Notice {ref} for Northstar Example Systems (cycle 2027)."
CASES = [
    ("unseen_correction", "GEN-S", "7.2", "Cloud Ops", "ALL", "ALL", "correct", "A",
     "Starts on 2026-12-05 with no end date.", "Candidates need at least 7.2 CGPA."),
    ("unseen_assertion", "GEN-N", "8.15", "Software Engineer", "ECE", "2028", "assert", None,
     "Effective from 2026-12-06 through the day before 2026-12-20.", "A CGPA of at least 8.15 is required."),
    ("ambiguous_date", "GEN-X", None, "Data Analyst", "CSE", "2027", "assert", None,
     "Starts around the end of next week.", "The minimum CGPA is 6.25."),
]


def main():
    rows = []
    queries = []
    with TemporaryDirectory() as directory, TestClient(create_app(Path(directory) / "probe.sqlite")) as client:
        for label, ref, expected, role, branch, batch, kind, target, dates, rule in CASES:
            action = "This corrects notice A." if target else "This is a new rule."
            raw = "\n".join(("Placement bulletin", BASE.format(ref=ref),
                              f"Applies to {role}; branches {branch}; batches {batch}.", dates, rule, action))
            request = notice(ref, "7", start=5, issued=5).model_dump()
            request.update(raw_text=raw, mode="ollama")
            start = perf_counter()
            response = client.post("/api/ingest/preview", json=request)
            elapsed = round((perf_counter() - start) * 1000, 2)
            result = response.json()
            source, claim = result.get("source", {}), result.get("claim")
            operation = None
            if claim:
                saved = client.post("/api/ingest/commit", json={**request, "preview_id": result["preview_id"]})
                operation = saved.json().get("operation")
            expected_scope = {key: None if value == "ALL" else [value]
                              for key, value in zip(("role", "branch", "batch"), (role, branch, batch))}
            exact = bool(claim and claim["value"] == expected and claim["scope"] == expected_scope
                         and claim["ref"] == ref and claim["action"] == kind and claim["target"] == target
                         and claim["employer"] == PRIMARY and claim["cycle"] == "2027"
                         and all(raw[s["start"]:s["end"]] == s["quote"] for s in claim["spans"]))
            passed = (response.status_code == 200 and claim is None and bool(source.get("error"))) if expected is None else exact
            row = dict(case=label, http=response.status_code, raw_notice=raw, expected_value=expected,
                       observed_value=claim["value"] if claim else None, validated=passed, operation=operation,
                       usage=source.get("usage"), model=source.get("model"), api_elapsed_ms=elapsed,
                       error=source.get("error") or result.get("detail"))
            rows.append(row)
            print(label, {key: row[key] for key in ("validated", "observed_value", "usage", "operation", "error")}, flush=True)
        for label, role, effective in (("analyst_current","Data Analyst","2026-12-04"),
                                       ("cloud_after_correction","Cloud Ops","2026-12-05"),
                                       ("analyst_historical","Data Analyst","2026-12-02")):
            request = dict(employer=PRIMARY, cycle="2027", role=role, branch="CSE", batch="2027",
                           effective_at=effective, known_at="2026-12-05")
            start = perf_counter()
            answer = client.post("/api/query", json=request).json()
            queries.append(dict(case=label, status=answer["status"], value=answer["value"],
                                in_process_http_ms=round((perf_counter() - start) * 1000, 2),
                                server_ms=answer["elapsed_ms"], model_calls=0))
    try:
        with urlopen("http://127.0.0.1:11434/api/ps", timeout=2) as response:
            model_allocation = [{k: model.get(k) for k in ("name", "digest", "size", "size_vram")}
                                for model in json.load(response)["models"]]
    except (OSError, ValueError, KeyError):
        model_allocation = None
    report = dict(recorded_ist=datetime.now(timezone(timedelta(hours=5, minutes=30))).isoformat(timespec="seconds"),
                  extraction=rows, extraction_checks_passed=sum(row["validated"] for row in rows),
                  query_examples=queries, model_allocation=model_allocation)
    Path("results/extraction.json").write_text(json.dumps(report, indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
