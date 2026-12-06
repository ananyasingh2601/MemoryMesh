"""Author v1 inputs and manual expected outcomes without importing the engine."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
inputs, gold = [], []


def notice(id, value, *, scope=("ALL", "ALL", "ALL"), start=1, end=None,
           issued=1, known=None, issuer="office", action="assert", target="NONE", requires="NONE"):
    return dict(id=id, value=value, scope=scope, start=start, end=end, issued=issued,
                known=issued if known is None else known, issuer=issuer, action=action,
                target=target, requires=requires)


def case(id, category, notices, status, value=None, support=(), *, day=4, known=5,
         role="Data Analyst", branch="CSE", batch="2027", reason=None):
    employer = f"Fictional {id.title()} Labs"
    rows = []
    for row in notices:
        role_scope, branch_scope, batch_scope = row["scope"]
        until = f"2026-12-{row['end']:02}" if row["end"] else "OPEN"
        start = f"2026-12-{row['start']:02}" if row["start"] else "UNKNOWN"
        raw = "\n".join([
            f"Notice: {row['id']}", f"Employer: {row.get('employer', employer)}", "Cycle: 2028",
            f"Roles: {role_scope}", f"Branches: {branch_scope}", f"Batches: {batch_scope}",
            f"Effective: {start}", f"Until: {until}", "Policy: min_cgpa",
            f"Value: {row['value']}", f"Action: {row['action']}", f"Target: {row['target']}",
            f"Requires: {row['requires']}",
        ])
        if row.get("bad_span"):
            raw = raw.replace("Value:", "Summarized value:")
        rows.append(dict(raw_text=raw, issuer=row["issuer"], issued_at=f"2026-12-{row['issued']:02}",
                         known_at=f"2026-12-{row['known']:02}"))
    query = dict(employer=employer, cycle="2028", role=role, branch=branch, batch=batch,
                 effective_at=f"2026-12-{day:02}", known_at=f"2026-12-{known:02}")
    inputs.append(dict(case_id=id, category=category, history=day < 4 or known < 5,
                       question="What minimum CGPA applies?", notices=rows, query=query))
    gold.append(dict(case_id=id, status=status, value=value,
                     operator="gte" if status == "RESOLVED" else None,
                     support=list(support) if status == "RESOLVED" else None,
                     competing=list(support) if status == "CONFLICT" else None,
                     reason=reason))


a = notice("A", "7.65")
def correction(**kwargs):
    return notice("B", "7.15", start=3, issued=3, action="correct", target="A", **kwargs)

def c(id, cat, notices, value, support, **kwargs):
    case(id, cat, notices, "RESOLVED", value, support, **kwargs)

c("u01", "updates", [a, correction()], "7.15", ["B"])
c("u02", "updates", [a, notice("B","7.15",start=6,issued=3,action="correct",target="A")], "7.65", ["A"])
c("u03", "updates", [correction(), dict(a, known=4)], "7.15", ["B"])
c("u04", "updates", [a, correction(issuer="registrar")], "7.15", ["B"])
c("c01", "context", [a, correction(scope=("Data Analyst","ALL","ALL"))], "7.65", ["A"], role="Cloud Ops")
c("c02", "context", [a, correction(scope=("ALL","CSE","ALL"))], "7.15", ["B"])
c("c03", "context", [a, correction(scope=("ALL","ALL","2026"))], "7.65", ["A"])
c("c04", "context", [a, dict(correction(), employer="Fictional Separate Labs")], "7.65", ["A"])
c("t01", "time", [a, correction()], "7.65", ["A"], day=2)
c("t02", "time", [a, correction()], "7.15", ["B"], day=3)
c("t03", "time", [a, correction(end=4)], "7.65", ["A"])
c("t04-before", "time", [a, correction(known=5)], "7.65", ["A"], known=4)
c("t04-after", "time", [a, correction(known=5)], "7.15", ["B"])
c("r01", "reliability", [a, notice("B","6.1",start=3,issued=3,issuer="alumni")], "7.65", ["A"], reason="UNVERIFIED_SOURCE")
c("r02", "reliability", [a, correction(issuer="department")], "7.65", ["A"], reason="UNAUTHORIZED_SCOPE")
c("r03", "reliability", [a,a], "7.65", ["A"])
c("r04", "reliability", [a,notice("B","7.65",issuer="registrar")], "7.65", ["A","B"])
case("f01","conflict",[a,notice("B","8.05")],"CONFLICT",support=["A","B"],reason="CONFLICT_UNRESOLVED")
case("f02","conflict",[dict(a,scope=("ALL","CSE","ALL")),notice("B","8.05",scope=("Data Analyst","ALL","2027"))],"CONFLICT",support=["A","B"])
c("f03","conflict",[dict(a,end=3),notice("B","8.05",start=3)],"8.05",["B"])
case("f04","conflict",[a,notice("B","8.05",issuer="registrar",issued=3)],"CONFLICT",support=["A","B"])
c("d01","dependencies",[a,notice("B","7.05",scope=("Data Analyst","CSE","2027"),start=3,issued=3,action="exception",target="A",requires="A")],"7.05",["B"])
case("d02","dependencies",[notice("B","7.05",action="exception",target="A",requires="A")],"REVIEW",reason="MISSING_DEPENDENCY")
case("d03","dependencies",[a,notice("P","7.65",scope=("ALL","ECE","ALL")),notice("B","7.05",start=3,issued=3,action="exception",target="A",requires="P")],"REVIEW",reason="DEPENDENCY_NOT_APPLICABLE")
case("d04","dependencies",[a,notice("B","7.05",start=3,issued=3,action="exception",target="A",requires="C"),notice("C","7.05",start=3,issued=3,action="exception",target="A",requires="B")],"REVIEW",reason="DEPENDENCY_CYCLE")
case("m01","missing_invalid",[a,correction(scope=("Data Analyst","ALL","ALL"))],"NEED_CONTEXT",role=None,reason="MISSING_CONTEXT")
case("m02","missing_invalid",[dict(a,start=None)],"NO_EVIDENCE")
case("m03","missing_invalid",[],"NO_EVIDENCE")
case("m04","missing_invalid",[dict(a,bad_span=True)],"NO_EVIDENCE")
revocation = notice("R","NONE",start=4,issued=4,action="revoke",target="A")
case("l01","lifecycle",[a,revocation],"NO_EVIDENCE",reason="REVOKED_IN_OVERLAP")
c("l02","lifecycle",[a,notice("B","7.05",start=2,end=4,issued=2,action="exception",target="A",requires="A")],"7.65",["A"])
case("l03","lifecycle",[a,correction(),dict(revocation,target="B")],"NO_EVIDENCE",reason="SUPERSEDED_IN_OVERLAP")
c("l04","lifecycle",[a,dict(correction(),known=6)],"7.65",["A"])


def main():
    frozen = ROOT / "eval" / "manifest.json"
    if frozen.exists():
        raise SystemExit("v1 is already frozen")
    hashes = {}
    for name, records in (("inputs", inputs), ("gold", gold)):
        path = ROOT / "eval" / f"{name}.jsonl"
        path.parent.mkdir(exist_ok=True)
        content = "".join(json.dumps(record, sort_keys=True) + "\n" for record in records).encode()
        path.write_bytes(content)
        hashes[name] = hashlib.sha256(content).hexdigest()
    frozen.write_text(json.dumps(dict(version="v1", frozen_ist="2026-12-04",
                                     case_ids=[item["case_id"] for item in inputs], sha256=hashes),
                                 indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
