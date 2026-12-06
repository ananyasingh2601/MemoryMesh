"""Original fictional notices used by the workbench and development tests."""
from .contracts import Notice
from .extraction import prepare

PRIMARY = "Northstar Example Systems"
LATE = "Lumen Example Systems"
CONFLICT = "Harbor Example Systems"


def notice(ref, value, *, employer=PRIMARY, role="ALL", branch="ALL", batch="ALL",
           start=1, until=None, issued=1, known=None, action="assert",
           target="NONE", requires="NONE", issuer="office", predicate="min_cgpa"):
    raw = "\n".join((
        f"Notice: {ref}", f"Employer: {employer}", "Cycle: 2027",
        f"Roles: {role}", f"Branches: {branch}", f"Batches: {batch}",
        f"Effective: 2026-12-{start:02}", f"Until: {until or 'OPEN'}",
        f"Policy: {predicate}", f"Value: {value}", f"Action: {action}",
        f"Target: {target}", f"Requires: {requires}",
    ))
    return Notice(raw_text=raw, issuer=issuer, issued_at=f"2026-12-{issued:02}",
                  known_at=f"2026-12-{known or issued:02}")


def fixtures():
    return [
        notice("A", "7.5"),
        notice("B", "7", role="Data Analyst", start=3, issued=3, action="correct", target="A"),
        notice("C", "6.5", start=4, issued=4, issuer="alumni"),
        notice("D", "6.8", role="Data Analyst", branch="ECE", batch="2028",
               start=4, issued=4, action="exception", target="B", requires="B"),
        notice("MODE", "portal", predicate="application_mode"),
        notice("A", "7.8", employer=LATE),
        notice("F", "7.2", employer=LATE, start=3, issued=3, known=5, action="correct", target="A"),
        notice("A", "7.4", employer=CONFLICT),
        notice("E", "8", employer=CONFLICT, start=4, issued=4, role="Data Analyst", issuer="registrar"),
    ]


def seed(store):
    for row in fixtures():
        store.save(prepare(row))
