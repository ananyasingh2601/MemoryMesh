"""Pure graph classification over one subject and knowledge snapshot."""

from .contracts import DIMENSIONS

VERSION = "1.0"


def overlap(first, second):
    scope = {}
    for key in DIMENSIONS:
        a, b = first["scope"][key], second["scope"][key]
        scope[key] = b if a is None else a if b is None else sorted(set(a) & set(b))
        if scope[key] == []:
            return None
    start = max(first["valid_from"], second["valid_from"])
    ends = [item["valid_until"] for item in (first, second) if item["valid_until"]]
    end = min(ends, default=None)
    if end is not None and start >= end:
        return None
    return dict(scope=scope, valid_from=start, valid_until=end)


def fits(region, context, at):
    return (region["valid_from"] <= at
            and (region["valid_until"] is None or at < region["valid_until"])
            and all(values is None or context[key] in values for key, values in region["scope"].items()))


def _target(claim, refs):
    target = refs.get(claim["target"])
    if target is None or target["rejection"] or target["predicate"] != claim["predicate"]:
        return None, "MISSING_TARGET"
    if target["issued_at"] > claim["issued_at"] or target["action"] == "revoke":
        return None, "INVALID_TARGET"
    if overlap(claim, target) is None:
        return None, "TARGET_OUTSIDE_SCOPE_OR_TIME"
    return target, None


def classify(claims, observed_at):
    references = {}
    for claim in claims:
        if not claim["rejection"]:
            references.setdefault(claim["ref"], []).append(claim)
    refs = {ref: group[0] for ref, group in references.items() if len(group) == 1}
    ambiguous = references.keys() - refs.keys()
    edges, events = [], {}

    def edge(claim, target, relation, reason, region=None):
        edges.append(dict(source=claim["id"], target=target, relation=relation,
                          reason=reason, observed_at=observed_at, region=region, version=VERSION))

    def event(claim, operation, reason):
        events[claim["id"]] = dict(operation=operation, reason=reason, observed_at=observed_at)

    def authority_chain(claim, seen):
        if claim["id"] in seen:
            return "CORRECTION_CYCLE"
        if claim["action"] == "assert":
            return None
        if claim["target"] in ambiguous:
            return "AMBIGUOUS_TARGET"
        target, issue = _target(claim, refs)
        if issue:
            return issue
        return authority_chain(target, seen | {claim["id"]})

    for claim in claims:
        edge(claim, claim["source_id"], "derived_from", "VALIDATED_SPAN")
        if claim["rejection"]:
            event(claim, "REJECT", claim["rejection"])
            continue
        dependency = refs.get(claim["requires"])
        if dependency:
            edge(claim, dependency["id"], "depends_on", "EXPLICIT_PREREQUISITE", overlap(claim, dependency))
        if claim["action"] == "assert":
            event(claim, "COEXIST", "INDEPENDENT_ASSERTION")
            continue
        issue = authority_chain(claim, set())
        if issue:
            event(claim, "REVIEW", issue)
            continue
        target = refs[claim["target"]]
        region = overlap(claim, target)
        remaining = target["valid_until"]
        full = (claim["action"] == "correct" and region["scope"] == target["scope"]
                and (claim["valid_until"] is None or (remaining is not None and claim["valid_until"] >= remaining)))
        operation = "REPLACE" if full else "MODIFY"
        relation = {"revoke": "revokes"}.get(claim["action"], "supersedes" if full else "qualifies")
        edge(claim, target["id"], relation, "AUTHORIZED_" + claim["action"].upper(), region)
        if claim["requires"] and not dependency:
            reason = "AMBIGUOUS_DEPENDENCY" if claim["requires"] in ambiguous else "MISSING_DEPENDENCY"
            event(claim, "REVIEW", reason)
        else:
            event(claim, operation, "AUTHORIZED_" + claim["action"].upper())

    targets = {(e["source"], e["target"]) for e in edges if e["relation"] in {"supersedes", "qualifies", "revokes"}}

    def ancestral_pair(first, second):
        for source, target in ((first, second), (second, first)):
            seen = set()
            while source["target"] in refs and source["id"] not in seen:
                seen.add(source["id"])
                parent = refs[source["target"]]
                if (source["id"], parent["id"]) not in targets:
                    break
                if parent["id"] == target["id"]:
                    return True
                source = parent
        return False

    for index, first in enumerate(claims):
        if events[first["id"]]["operation"] in {"REJECT", "REVIEW"} or first["action"] == "revoke":
            continue
        for second in claims[:index]:
            if (events[second["id"]]["operation"] in {"REJECT", "REVIEW"} or second["action"] == "revoke"
                    or first["predicate"] != second["predicate"] or ancestral_pair(first, second)):
                continue
            region = overlap(first, second)
            if not region:
                continue
            if first["value"] == second["value"]:
                edge(first, second["id"], "corroborates", "INDEPENDENT_SUPPORT", region)
            else:
                edge(first, second["id"], "contradicts", "INCOMPATIBLE_OVERLAP", region)
                for claim in (first, second):
                    if events[claim["id"]]["operation"] == "COEXIST":
                        event(claim, "CONFLICT", "INCOMPATIBLE_OVERLAP")
    return edges, events
