"""Unscored portal example at the normalized engine boundary.

This fixture adapter is NOT a natural-language parser or a public API extension.
It supplies explicitly authored metadata to the same Ledger and resolver used by
the placement application. The legacy employer/cycle keys identify a subject.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from app.contracts import instant
from app.extraction import unique_span
from app.resolver import resolve
from app.storage import Ledger


@dataclass(frozen=True)
class ServerQuery:
    predicate: str = "runtime_version"
    role: str = "production"
    branch: str = "primary"
    batch: str = "fleet-2026"
    effective_at: str = "2026-12-04"
    cgpa: None = None


def record(ref, version, raw, *, day=1, known=1, target=None, environment=None, trusted=True):
    # All values and authority here are explicit synthetic fixture annotations.
    # No authority is inferred from a sentence saying it is official.
    digest = hashlib.sha256(raw.encode()).hexdigest()
    issuer = "fictional-infrastructure-owner" if trusted else "unverified-forward"
    identity = hashlib.sha256(f"{issuer}:{digest}".encode()).hexdigest()[:24]
    source_id = "s-" + identity
    observed = instant(f"2026-12-{known:02}")
    issued = instant(f"2026-12-{day:02}")
    evidence = unique_span(raw, raw)
    source = dict(id=source_id, sha256=digest, raw_text=raw, issuer=issuer,
                  issuer_name=issuer, source_kind="synthetic_fixture", issued_at=issued,
                  known_at=observed, dataset="unscored-server-example", mode="authored_fixture",
                  extractor_version="fixture-1", model=None, usage=None, error=None)
    claim = dict(id="c-"+identity, source_id=source_id, ref=ref, employer="Server A",
                 cycle="2026", predicate="runtime_version", operator="eq", value=version,
                 unit=None, scope=dict(role=[environment] if environment else None,
                                       branch=None, batch=None), valid_from=issued, valid_until=None,
                 action="correct" if target else "assert", target=target, requires=None,
                 evidence=evidence, spans=[evidence], rejection=None if trusted else "UNVERIFIED_SOURCE",
                 issuer=issuer, issued_at=issued, known_at=observed)
    return dict(source=source, claim=claim)


def run_example(path):
    ledger = Ledger(path)
    operations = []
    def add(*args, **kwargs):
        result = ledger.save(record(*args, **kwargs))
        operations.append(result["operation"])
        return result
    add("A", "3.10", "Server A uses Python 3.10.")
    add("B", "3.12", "Server A migrated to Python 3.12.", day=3, known=4, target="A")
    checks = []
    def query(label, expected, support, *, effective="2026-12-04", known="2026-12-04", environment="production"):
        clock = instant(known)
        result = resolve(ledger.snapshot("Server A", "2026", clock),
                         ServerQuery(role=environment, effective_at=effective), clock)
        assert result["value"] == expected, label
        assert {c["ref"] for c in result["selected"]} == set(support), label
        for claim in result["selected"]:
            raw = ledger.source(claim["source_id"])["source"]["raw_text"]
            e = claim["evidence"]
            assert raw[e["start"]:e["end"]] == e["quote"]
        checks.append(dict(case=label, status=result["status"], value=result["value"],
                           support=sorted(support), effective_at=effective, known_at=known))
        return result
    query("current_version", "3.12", ["B"])
    query("historical_version", "3.10", ["A"], effective="2026-12-02")
    query("before_migration_was_learned", "3.10", ["A"], known="2026-12-03")
    add("C", "3.13", "Server A staging migrated to Python 3.13.", day=5, known=5,
        target="B", environment="staging")
    query("production_unchanged", "3.12", ["B"], effective="2026-12-05", known="2026-12-05")
    query("staging_modified", "3.13", ["C"], effective="2026-12-05", known="2026-12-05", environment="staging")
    add("R", "2.7", "An unverified forward says Server A uses Python 2.7.", day=5, known=5, trusted=False)
    query("unverified_does_not_replace", "3.12", ["B"], effective="2026-12-05", known="2026-12-05")
    add("D", "3.11", "Server A production uses Python 3.11.", day=5, known=5, environment="production")
    conflict = query("unresolved_official_conflict", None, ["B", "D"], effective="2026-12-05", known="2026-12-05")
    assert conflict["status"] == "CONFLICT"
    assert "contradicts" in {e["relation"] for e in conflict["edges"]}
    # Reopen the persisted ledger instead of relying on in-memory state.
    ledger = Ledger(path)
    query("history_after_restart", "3.10", ["A"], effective="2026-12-02")
    assert operations == ["COEXIST", "REPLACE", "MODIFY", "REJECT", "CONFLICT"]
    return dict(scope="Unscored authored adapter; not accepted by placement HTTP ingestion",
                operations=operations, checks=checks, passed=len(checks))


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        result = run_example(Path(directory)/"server.sqlite")
    destination = Path("results/server-example.json")
    destination.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(f"{result['passed']} server-memory checks passed; {destination}")
