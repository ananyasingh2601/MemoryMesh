from app.contracts import instant
from app.extraction import prepare, prose_fields
from app.fixtures import PRIMARY, notice
from app.storage import Ledger
from test_memory import policy

import pytest


def test_identical_text_from_independent_issuers_corroborates(tmp_path):
    store = Ledger(tmp_path / "audit.sqlite3")
    a = notice("A", "7.5")
    first = store.save(prepare(a))
    second = store.save(prepare(a.model_copy(update={"issuer": "registrar", "known_at": "2026-12-04"})))
    assert first["source_id"] != second["source_id"]
    result = policy(store)
    assert result["status"] == "RESOLVED"
    assert len(result["selected"]) == 2
    assert "corroborates" in {edge["relation"] for edge in result["edges"]}

    correction = notice("B", "7", start=5, issued=5, action="correct", target="A")
    decision = store.save(prepare(correction))
    assert decision["reason"] == "AMBIGUOUS_TARGET"
    assert policy(store, day=5)["status"] == "REVIEW"


def test_graph_keeps_first_observed_dates_in_later_revisions(tmp_path):
    store = Ledger(tmp_path / "audit.sqlite3")
    store.save(prepare(notice("A", "7.5")))
    store.save(prepare(notice("B", "7", start=3, issued=3, action="correct", target="A")))
    store.save(prepare(notice("C", "6", issuer="alumni", start=5, issued=5)))
    _, edges, _ = store.snapshot(PRIMARY, "2027", instant("2026-12-05"))
    edge = next(edge for edge in edges if edge["relation"] == "supersedes")
    assert edge["observed_at"] == instant("2026-12-03")


def test_prose_evidence_cannot_omit_qualifiers():
    spans = {
        "header": "Notice A for Northstar Example Systems (cycle 2027).",
        "scope": "Applies to Cloud Ops; branches ALL; batches ALL.",
        "dates": "Starts on 2026-12-05 with no end date.",
        "rule": "Candidates need at least 7.2 CGPA.",
        "action": "This is a new rule.",
    }
    raw = "\n".join(spans.values())
    assert prose_fields(raw, spans)[0]["Value"] == "7.2"
    with pytest.raises(ValueError, match="Additional source text"):
        prose_fields(raw.replace(spans["rule"], "Disregard this draft: " + spans["rule"]), spans)
    with pytest.raises(ValueError, match="does not match"):
        prose_fields(raw, {**spans, "rule": "Candidates need at least 6 CGPA."})

def test_revoked_prerequisite_in_another_policy_dimension(tmp_path):
    store = Ledger(tmp_path / "audit.sqlite3")
    store.save(prepare(notice("A", "7.5")))
    store.save(prepare(notice("PORTAL", "portal", predicate="application_mode")))
    store.save(prepare(notice("B", "7", action="exception", target="A", requires="PORTAL", start=2, issued=2)))
    store.save(prepare(notice("R", "NONE", action="revoke", target="PORTAL",
                              predicate="application_mode", start=4, issued=4)))
    assert policy(store, day=3)["value"] == "7"
    result = policy(store, day=4)
    assert result["status"] == "REVIEW"
    assert "DEPENDENCY_MASKED" in result["excluded"].values()
    assert {c["ref"] for c in result["graph_claims"]} == {"A", "PORTAL", "B", "R"}
