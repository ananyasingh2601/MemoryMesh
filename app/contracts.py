from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

IST = timezone(timedelta(hours=5, minutes=30))
DIMENSIONS = ("role", "branch", "batch")
PREDICATES = ("min_cgpa", "application_mode")
ROLES = ("Data Analyst", "Cloud Ops", "Software Engineer")
BRANCHES = ("CSE", "ECE", "EEE", "ME")
BATCHES = tuple(str(year) for year in range(2025, 2033))


def instant(value: str) -> str:
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        dt = datetime.combine(date.fromisoformat(value), time.min, IST)
    else:
        dt = datetime.fromisoformat(value)
        if dt.utcoffset() is None:
            raise ValueError("Time needs an explicit UTC offset")
    return dt.astimezone(timezone.utc).isoformat(timespec="microseconds")


def scope_values(value: str, allowed: tuple[str, ...]) -> list[str] | None:
    if value == "ALL":
        return None
    lookup = {option.casefold(): option for option in allowed}
    if allowed == ROLES:
        lookup.update({"cloud operations": "Cloud Ops", "analyst": "Data Analyst"})
    tokens = [part.strip().casefold() for part in value.split(",")]
    if not all(token in lookup for token in tokens):
        raise ValueError(f"Unknown scope: {value}. Use an explicit list or ALL.")
    return sorted({lookup[token] for token in tokens})


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Notice(Input):
    raw_text: Annotated[str, Field(min_length=1, max_length=8000)]
    issuer: Literal["office", "registrar", "department", "alumni"]
    issued_at: Annotated[str, Field(max_length=40)]
    known_at: Annotated[str, Field(max_length=40)]
    mode: Literal["template", "ollama"] = "template"


class Commit(Notice):
    preview_id: Annotated[str, Field(min_length=16, max_length=160)]
    quarantine: bool = False


class Query(Input):
    employer: Annotated[str, Field(min_length=1, max_length=100)]
    cycle: Annotated[str, Field(pattern=r"^20[0-9]{2}$")]
    predicate: Literal["min_cgpa", "application_mode"] = "min_cgpa"
    role: Literal["Data Analyst", "Cloud Ops", "Software Engineer"] | None = None
    branch: Literal["CSE", "ECE", "EEE", "ME"] | None = None
    batch: Annotated[str, Field(pattern=r"^20[0-9]{2}$")] | None = None
    effective_at: Annotated[str, Field(max_length=40)] | None = None
    known_at: Annotated[str, Field(max_length=40)] | None = None
    cgpa: Annotated[Decimal, Field(ge=0, le=10, max_digits=5, decimal_places=3)] | None = None


class Comparison(Input):
    first: Query
    second: Query
