from collections import OrderedDict
from contextlib import asynccontextmanager
import json
import os
from pathlib import Path
import secrets
from threading import Lock
from time import monotonic, perf_counter
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query as Parameter
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .contracts import BATCHES, BRANCHES, ROLES, Commit, Comparison, Notice, Query, instant
from .extraction import ISSUERS, MODEL, ModelUnavailable, model_available, prepare
from .fixtures import PRIMARY, notice, seed
from .resolver import FIXTURE_CLOCK, resolve
from .storage import Ledger

ROOT = Path(__file__).resolve().parents[1]


def create_app(path=None, seed_demo=True):
    previews = OrderedDict()
    lock = Lock()

    @asynccontextmanager
    async def lifespan(app):
        app.state.ledger = Ledger(path or os.environ.get("MEMORYMESH_DB", ROOT / "var" / "demo.sqlite3"))
        if seed_demo:
            seed(app.state.ledger)
        yield

    app = FastAPI(title="MemoryMesh", version="1.0", lifespan=lifespan)
    static = ROOT / "app" / "static"
    if static.exists():
        app.mount("/static", StaticFiles(directory=static), name="static")

        @app.get("/", include_in_schema=False)
        def index():
            return FileResponse(static / "index.html")

    def store():
        return app.state.ledger

    def cutoff(value=None):
        return instant(value) if value else max(store().latest() or FIXTURE_CLOCK, FIXTURE_CLOCK)

    def run(query):
        start = perf_counter()
        try:
            known = cutoff(query.known_at)
            result = resolve(store().snapshot(query.employer, query.cycle, known), query, known)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        result["elapsed_ms"] = round((perf_counter() - start) * 1000, 3)
        return result

    @app.get("/api/health")
    def health():
        return {"status": "ready", "mode": "offline template", "ollama_available": model_available(), "model": MODEL}

    @app.get("/api/catalog")
    def catalog():
        sample = notice("NEW", "7.1", start=5, issued=5, role="Cloud Ops", action="correct", target="A")
        prose = ("Meridian placement update\n"
                 "Notice GEN for Northstar Example Systems (cycle 2027).\n"
                 "Applies to Cloud Ops; branches ALL; batches ALL.\n"
                 "Starts on 2026-12-05 with no end date.\n"
                 "Candidates need at least 7.2 CGPA.\n"
                 "This corrects notice A.")
        return dict(subjects=store().subjects(), roles=ROLES, branches=BRANCHES, batches=BATCHES,
                    issuers=ISSUERS, clock=cutoff(), primary=PRIMARY,
                    template=sample.model_dump(), prose=prose)

    @app.post("/api/ingest/preview")
    def preview(notice: Notice):
        try:
            prepared = prepare(notice)
        except ModelUnavailable as error:
            raise HTTPException(503, str(error)) from error
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        token = secrets.token_urlsafe(24)
        with lock:
            if len(previews) >= 64:
                previews.popitem(last=False)
            previews[token] = (monotonic() + 900, notice, prepared)
        return {"preview_id": token, **prepared}

    @app.post("/api/ingest/commit")
    def commit(request: Commit):
        with lock:
            saved = previews.get(request.preview_id)
        if (not saved or saved[0] < monotonic()
                or saved[1] != Notice.model_validate(request.model_dump(include=set(Notice.model_fields)))):
            raise HTTPException(409, "Preview expired or notice changed. Preview the exact notice again.")
        prepared = saved[2]
        rejected = not prepared["claim"] or prepared["claim"]["rejection"]
        if rejected and not request.quarantine:
            raise HTTPException(422, "Explicitly select quarantine to store rejected evidence.")
        try:
            return store().save(prepared)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error

    @app.post("/api/query")
    def query(request: Query):
        return run(request)

    @app.post("/api/compare")
    def compare(request: Comparison):
        return {"first": run(request.first), "second": run(request.second)}

    @app.get("/api/ledger")
    def ledger(term: Annotated[str, Parameter(max_length=100)] = ""):
        return store().records(term)

    @app.get("/api/sources/{id}")
    def source(id: str):
        value = store().source(id)
        if not value:
            raise HTTPException(404, "Source not found")
        return value

    @app.get("/api/graph")
    def graph(employer: Annotated[str, Parameter(max_length=100)],
              cycle: Annotated[str, Parameter(pattern=r"^20[0-9]{2}$")],
              known_at: Annotated[str | None, Parameter(max_length=40)] = None):
        try:
            known = cutoff(known_at)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        claims, edges, events = store().snapshot(employer, cycle, known)
        return dict(claims=claims, edges=edges, events=events, known_at=known)

    @app.get("/api/benchmarks")
    def benchmarks():
        metrics = ROOT / "results" / "metrics.json"
        if metrics.is_file():
            return json.loads(metrics.read_text(encoding="utf-8"))
        return {"status": "Not evaluated"}

    return app


app = create_app()
