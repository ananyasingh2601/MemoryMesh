"""Project a persisted graph at one effective time and knowledge cutoff."""
from decimal import Decimal
from itertools import product
from time import perf_counter

from .contracts import DIMENSIONS, instant
from .relations import fits

FIXTURE_CLOCK = instant("2026-12-05T23:59:59+05:30")
MASKS = {"supersedes", "qualifies", "revokes"}
EXPLANATIONS = {
    "RESOLVED": "Applicable official evidence agrees for this context and both dates.",
    "CONFLICT": "Applicable official notices disagree. No authorized change resolves this overlap.",
    "NEED_CONTEXT": "Provide the missing context to identify which rule applies.",
    "NO_EVIDENCE": "No applicable official rule is supported at these dates.",
    "REVIEW": "An applicable change has an unresolved target or prerequisite.",
}


def resolve(snapshot, query, known_at):
    start = perf_counter()
    claims, edges, events = snapshot
    at = instant(query.effective_at) if query.effective_at else None
    own = [claim for claim in claims if claim["predicate"] == query.predicate]
    by_id = {claim["id"]: claim for claim in claims}
    masks = {edge["source"]: edge for edge in edges if edge["relation"] in MASKS}
    prerequisites = {edge["source"]: edge["target"] for edge in edges if edge["relation"] == "depends_on"}

    def project(context):
        reasons, usable = {}, {}

        def membership(claim):
            if claim["rejection"]:
                return claim["rejection"]
            if not (claim["valid_from"] <= at and (claim["valid_until"] is None or at < claim["valid_until"])):
                return "OUTSIDE_VALIDITY"
            if not fits(claim, context, at):
                return "OUT_OF_SCOPE"
            return None

        def region(claim):
            ancestor = claim
            while ancestor["id"] in masks:
                edge = masks[ancestor["id"]]
                if not fits(edge["region"], context, at):
                    return "OUTSIDE_TARGET_OVERLAP"
                ancestor = by_id[edge["target"]]
            if ancestor["target"]:
                return events[ancestor["id"]]["reason"]
            return None

        def evaluate(claim, stack=()):
            id = claim["id"]
            if id in stack:
                return "DEPENDENCY_CYCLE"
            if len(stack) >= 16:
                return "DEPENDENCY_DEPTH_LIMIT"
            if issue := membership(claim):
                return issue
            if claim["requires"]:
                dep_id = prerequisites.get(id)
                if dep_id is None:
                    outcome = events[id]["reason"]
                    return outcome if outcome == "AMBIGUOUS_DEPENDENCY" else "MISSING_DEPENDENCY"
                dependency = by_id[dep_id]
                problem = evaluate(dependency, (*stack, id))
                if problem in {"DEPENDENCY_CYCLE", "DEPENDENCY_DEPTH_LIMIT"}:
                    return problem
                if problem or dependency["action"] == "revoke":
                    return "DEPENDENCY_NOT_APPLICABLE"
                for edge in masks.values():
                    other = edge["source"]
                    if (edge["target"] == dep_id and other not in (*stack, id)
                            and not by_id[other]["requires"] and fits(edge["region"], context, at)
                            and not region(by_id[other])):
                        return "DEPENDENCY_MASKED"
            return region(claim)

        outside = {"OUTSIDE_VALIDITY", "OUT_OF_SCOPE", "OUTSIDE_TARGET_OVERLAP",
                   "UNVERIFIED_SOURCE", "UNAUTHORIZED_SCOPE"}
        for claim in own:
            issue = evaluate(claim)
            if issue:
                reasons[claim["id"]] = issue
            else:
                usable[claim["id"]] = claim

        masked = set()
        for id in usable:
            if id in masks:
                edge = masks[id]
                masked.add(edge["target"])
                reasons[edge["target"]] = {
                    "revokes": "REVOKED_IN_OVERLAP", "qualifies": "QUALIFIED_IN_OVERLAP",
                    "supersedes": "SUPERSEDED_IN_OVERLAP",
                }[edge["relation"]]
        active = [claim for id, claim in usable.items() if id not in masked and claim["action"] != "revoke"]
        blocked = [claim for claim in own if claim["id"] not in masked
                   and claim["id"] in reasons and reasons[claim["id"]] not in outside]
        if blocked:
            return "REVIEW", blocked + active, reasons
        values = {(claim["operator"], claim["value"]) for claim in active}
        if len(values) > 1:
            reasons.update({claim["id"]: "CONFLICT_UNRESOLVED" for claim in active})
            return "CONFLICT", active, reasons
        return ("RESOLVED" if active else "NO_EVIDENCE"), active, reasons

    provided = {key: getattr(query, key) for key in DIMENSIONS}
    concrete = {key: [value] if value else sorted(
        {item for claim in claims for item in (claim["scope"][key] or [])} | {"<other>"})
        for key, value in provided.items()}
    if at is None:
        status, selected, excluded = "NEED_CONTEXT", [], {}
    else:
        projections = [project(dict(zip(DIMENSIONS, values))) for values in product(*concrete.values())]
        first = projections[0]
        signature = lambda p: (p[0], {claim["id"] for claim in p[1]})
        if any(signature(candidate) != signature(first) for candidate in projections[1:]):
            status, selected, excluded = "NEED_CONTEXT", [], {}
        else:
            status, selected, excluded = first

    chosen = selected[0] if status == "RESOLVED" else {}
    confidence = {"RESOLVED": "VERIFIED_MATCH", "NEED_CONTEXT": "REVIEW"}.get(status, status)
    return dict(status=status, confidence=confidence, explanation=EXPLANATIONS[status],
                value=chosen.get("value"), operator=chosen.get("operator"), unit=chosen.get("unit"),
                selected=selected, considered=own, graph_claims=claims, excluded=excluded, events=events, edges=edges,
                reason="MISSING_CONTEXT" if status == "NEED_CONTEXT" else None,
                effective_at=at, known_at=known_at, context=provided,
                meets_minimum=(query.cgpa >= Decimal(chosen["value"])
                               if chosen and query.cgpa is not None and query.predicate == "min_cgpa" else None),
                elapsed_ms=round((perf_counter() - start) * 1000, 3))
