"""Unscored API smoke test inspired by a user-supplied real notice paraphrase.

Runs offline against temporary SQLite, never the workbench or benchmark corpus.
"""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


FIXTURE = Path(__file__).parent / "fixtures" / "notice_corrections_smoke.json"
DOVETAIL = "Dovetail Example Systems"
TRILLIUM = "Trillium Example Works"


def query(client, employer, branch, cgpa, effective="2026-12-03", known="2026-12-03"):
    response = client.post("/api/query", json=dict(
        employer=employer, cycle="2027", role="Data Analyst", branch=branch,
        batch="2027", predicate="min_cgpa", cgpa=cgpa,
        effective_at=effective, known_at=known,
    ))
    assert response.status_code == 200, response.text
    return response.json()


def ingest(client, request, operation):
    response = client.post("/api/ingest/preview", json=request)
    assert response.status_code == 200, response.text
    preview = response.json()
    claim = preview["claim"]
    assert claim and claim["rejection"] is None, preview
    assert preview["source"]["mode"] == "template"
    assert preview["source"]["model"] is None
    for span in claim["spans"]:
        assert request["raw_text"][span["start"]:span["end"]] == span["quote"]
    response = client.post("/api/ingest/commit", json={**request, "preview_id": preview["preview_id"]})
    assert response.status_code == 200, response.text
    saved = response.json()
    assert saved["operation"] == operation, saved
    return saved


def expect(result, employer, value, meets, ref):
    assert result["status"] == "RESOLVED", result
    assert result["value"] == value
    assert result["operator"] == "gte"
    assert result["meets_minimum"] is meets
    assert [(c["employer"], c["ref"]) for c in result["selected"]] == [(employer, ref)]


@pytest.mark.parametrize("correction_order", [
    ("dovetail_correction", "trillium_correction"),
    ("trillium_correction", "dovetail_correction"),
])
def test_fictionalized_numbered_corrections(tmp_path, correction_order):
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert fixture["scored"] is False
    requests = {n["key"]: n["request"] for n in fixture["notices"]}
    db = tmp_path / "unscored-notices.sqlite3"
    saved = {}
    with TestClient(create_app(db, seed_demo=False)) as client:
        assert "EEE" in client.get("/api/catalog").json()["branches"]
        for key in ("dovetail_original", "trillium_original"):
            saved[key] = ingest(client, requests[key], "COEXIST")

        # Before correction, the 7.2 CSE CGPA check fails.
        expect(query(client, DOVETAIL, "CSE", "7.2", known="2026-12-02"),
               DOVETAIL, "8.001", False, "013")
        # Preserve strict 'above 8', rather than silently changing it to >= 8.
        expect(query(client, DOVETAIL, "CSE", "8.000"), DOVETAIL, "8.001", False, "013")
        expect(query(client, DOVETAIL, "CSE", "8.001"), DOVETAIL, "8.001", True, "013")
        assert client.post("/api/query", json=dict(
            employer=DOVETAIL, cycle="2027", cgpa="8.0001",
        )).status_code == 422  # normalization is valid only on the supported grid

        for key in correction_order:
            saved[key] = ingest(client, requests[key], "REPLACE")
        expect(query(client, DOVETAIL, "CSE", "7.2"), DOVETAIL, "6.5", True, "014")
        expect(query(client, DOVETAIL, "EEE", "6.8"), DOVETAIL, "6.5", True, "014")
        expect(query(client, TRILLIUM, "EEE", "6.8"), TRILLIUM, "7", False, "014")
        expect(query(client, DOVETAIL, "EEE", "6.5"), DOVETAIL, "6.5", True, "014")
        expect(query(client, TRILLIUM, "EEE", "7"), TRILLIUM, "7", True, "014")
        assert query(client, TRILLIUM, "CSE", "6.8")["status"] == "NO_EVIDENCE"

        # Both temporal projections preserve the original, after both updates.
        expect(query(client, DOVETAIL, "CSE", "7.2", effective="2026-12-02"),
               DOVETAIL, "8.001", False, "013")
        expect(query(client, DOVETAIL, "CSE", "7.2", known="2026-12-02"),
               DOVETAIL, "8.001", False, "013")

        corrections = [saved[key] for key in correction_order]
        assert len({row["source_id"] for row in corrections}) == 2
        assert len({row["claim_id"] for row in corrections}) == 2
        records = client.get("/api/ledger").json()
        assert len(records) == 4
        numbered = [row for row in records if row["claim"]["ref"] == "014"]
        assert {row["claim"]["employer"] for row in numbered} == {DOVETAIL, TRILLIUM}
        for name, employer in (("dovetail", DOVETAIL), ("trillium", TRILLIUM)):
            graph = client.get("/api/graph", params=dict(employer=employer, cycle="2027")).json()
            assert {c["employer"] for c in graph["claims"]} == {employer}
            supersedes = [e for e in graph["edges"] if e["relation"] == "supersedes"]
            assert len(supersedes) == 1
            assert supersedes[0]["source"] == saved[name + "_correction"]["claim_id"]
            assert supersedes[0]["target"] == saved[name + "_original"]["claim_id"]

        # Deadline text survives as evidence; Until stays OPEN, not a deadline.
        for key, deadline in (("dovetail_original", "2026-12-04 17:00 IST"),
                              ("dovetail_correction", "2026-12-06 17:00 IST")):
            source = client.get("/api/sources/" + saved[key]["source_id"]).json()
            assert deadline in source["source"]["raw_text"]
            assert source["claim"]["valid_until"] is None

        ingest(client, requests["dovetail_correction"], "DUPLICATE")
        assert len(client.get("/api/ledger").json()) == 4

    with TestClient(create_app(db, seed_demo=False)) as restarted:
        expect(query(restarted, DOVETAIL, "EEE", "6.8"), DOVETAIL, "6.5", True, "014")
        expect(query(restarted, TRILLIUM, "EEE", "6.8"), TRILLIUM, "7", False, "014")
        assert len(restarted.get("/api/ledger").json()) == 4
