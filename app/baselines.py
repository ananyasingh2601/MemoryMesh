"""Transparent lexical and latest-matching comparisons on the same validated corpus."""
from time import perf_counter
import re

from .contracts import DIMENSIONS, instant
from .relations import fits


def predict(variant, snapshot, query, question):
    start = perf_counter()
    claims = [claim for claim in snapshot[0] if claim["predicate"] == query.predicate and claim["value"] is not None]
    if variant == "lexical":
        words = set(re.findall(r"[\w]+", question.casefold()))
        selected = max(claims, key=lambda c: (
            len(words & set(re.findall(r"[\w]+", c["evidence"]["quote"].casefold() + " " + c["predicate"].replace("_", " ")))),
            c["issued_at"], c["id"],
        ), default=None)
        status = "RESOLVED" if selected else "NO_EVIDENCE"
    else:
        context = {key: getattr(query, key) for key in DIMENSIONS}
        scope_missing = any(value is None for value in context.values())
        if not query.effective_at or scope_missing:
            selected, status = None, "NEED_CONTEXT"
        else:
            at = instant(query.effective_at)
            candidates = (c for c in claims if fits(c, context, at)
                          and (variant != "latest_authorized" or not c["rejection"]))
            selected = max(candidates, key=lambda c: (c["issued_at"], c["id"]), default=None)
            status = "RESOLVED" if selected else "NO_EVIDENCE"
    return dict(status=status, operator=selected["operator"] if selected else None,
                value=selected["value"] if selected else None, selected=[selected] if selected else [],
                reason=None, excluded={}, elapsed_ms=round((perf_counter() - start) * 1000, 3))
