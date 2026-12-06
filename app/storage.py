"""SQLite records and immutable revisions of the decision graph."""
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3

from .relations import classify

LIMIT = 120
DDL = """
CREATE TABLE IF NOT EXISTS sources (
    id TEXT PRIMARY KEY, known_at TEXT NOT NULL, body TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS claims (
    id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(id),
    employer TEXT NOT NULL, cycle TEXT NOT NULL, known_at TEXT NOT NULL, body TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS claim_snapshot ON claims(employer, cycle, known_at);
CREATE INDEX IF NOT EXISTS source_clock ON sources(known_at);
CREATE TABLE IF NOT EXISTS revisions (
    id INTEGER PRIMARY KEY, employer TEXT NOT NULL, cycle TEXT NOT NULL, cutoff TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS revision_snapshot ON revisions(employer, cycle, cutoff, id);
CREATE TABLE IF NOT EXISTS edges (
    revision INTEGER NOT NULL REFERENCES revisions(id), origin TEXT NOT NULL,
    destination TEXT NOT NULL, relation TEXT NOT NULL, body TEXT NOT NULL,
    PRIMARY KEY(revision, origin, destination, relation)
);
CREATE INDEX IF NOT EXISTS edge_destination ON edges(revision, destination);
CREATE TABLE IF NOT EXISTS events (
    revision INTEGER NOT NULL REFERENCES revisions(id), claim_id TEXT NOT NULL REFERENCES claims(id),
    body TEXT NOT NULL, PRIMARY KEY(revision, claim_id)
);
"""


class Ledger:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode = WAL")
            db.executescript(DDL)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=8)
        try:
            db.execute("PRAGMA foreign_keys = ON")
            with db:
                yield db
        finally:
            db.close()

    def save(self, prepared):
        source, original = prepared["source"], prepared["claim"]
        claim = dict(original) if original else None
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM sources WHERE id=?", (source["id"],)).fetchone():
                return {"operation": "DUPLICATE", "reason": "EXACT_SOURCE", "source_id": source["id"]}
            db.execute("INSERT INTO sources VALUES (?,?,?)",
                       (source["id"], source["known_at"], json.dumps(source)))
            if not claim:
                return {"operation": "REJECT", "reason": source["error"], "source_id": source["id"]}

            employer, cycle = claim["employer"], claim["cycle"]
            subject = (employer, cycle)
            prior = list(self._claims(db, *subject))
            if len(prior) >= LIMIT:
                raise ValueError("Subject history limit reached. No records were committed.")
            db.execute("INSERT INTO claims VALUES (?,?,?,?,?,?)",
                       (claim["id"], claim["source_id"], employer, cycle, claim["known_at"], json.dumps(claim)))
            prior.append(claim)
            prior.sort(key=lambda item: (item["known_at"], item["issued_at"], item["id"]))
            cutoffs = sorted({item["known_at"] for item in prior if item["known_at"] >= claim["known_at"]})
            for cutoff in cutoffs:
                visible = [item for item in prior if item["known_at"] <= cutoff]
                edges, events = classify(visible, cutoff)
                previous = db.execute(
                    "SELECT id FROM revisions WHERE employer=? AND cycle=? AND cutoff<? "
                    "ORDER BY cutoff DESC,id DESC LIMIT 1", (*subject, cutoff)
                ).fetchone()
                if previous:
                    edge_times = {(origin, target, relation): json.loads(body)["observed_at"]
                                  for origin, target, relation, body in db.execute(
                                      "SELECT origin,destination,relation,body FROM edges WHERE revision=?", previous)}
                    for edge in edges:
                        key = edge["source"], edge["target"], edge["relation"]
                        edge["observed_at"] = edge_times.get(key, cutoff)
                    for id, body in db.execute("SELECT claim_id,body FROM events WHERE revision=?", previous):
                        old = json.loads(body)
                        new = events[id]
                        if (new["operation"], new["reason"]) == (old["operation"], old["reason"]):
                            new["observed_at"] = old["observed_at"]
                revision = db.execute("INSERT INTO revisions(employer,cycle,cutoff) VALUES (?,?,?)",
                                      (*subject, cutoff)).lastrowid
                db.executemany("INSERT INTO edges VALUES (?,?,?,?,?)",
                               ((revision, e["source"], e["target"], e["relation"], json.dumps(e)) for e in edges))
                db.executemany("INSERT INTO events VALUES (?,?,?)",
                               ((revision, key, json.dumps(event)) for key, event in events.items()))
            event = events[claim["id"]]
            return {**event, "source_id": source["id"], "claim_id": claim["id"],
                    "edges": [edge for edge in edges if edge["source"] == claim["id"]
                              or edge["target"] == claim["id"]]}

    def _claims(self, db, employer, cycle, known_at=None):
        if known_at is None:
            rows = db.execute("SELECT body FROM claims WHERE employer=? AND cycle=?", (employer, cycle))
        else:
            rows = db.execute("SELECT body FROM claims WHERE employer=? AND cycle=? AND known_at<=? "
                              "ORDER BY known_at,id", (employer, cycle, known_at))
        return [json.loads(row[0]) for row in rows]

    def snapshot(self, employer, cycle, known_at):
        with self.connect() as db:
            db.execute("BEGIN")
            rev = db.execute("SELECT id FROM revisions WHERE employer=? AND cycle=? AND cutoff<=? "
                             "ORDER BY cutoff DESC,id DESC LIMIT 1", (employer, cycle, known_at)).fetchone()
            if not rev:
                return [], [], {}
            edges = [json.loads(row[0]) for row in db.execute(
                "SELECT body FROM edges WHERE revision=? ORDER BY origin,destination,relation", rev)]
            events = {id: json.loads(body) for id, body in db.execute(
                "SELECT claim_id,body FROM events WHERE revision=?", rev)}
            return self._claims(db, employer, cycle, known_at), edges, events

    def latest(self):
        with self.connect() as db:
            return db.execute("SELECT max(known_at) FROM sources").fetchone()[0]

    def subjects(self):
        with self.connect() as db:
            return [dict(employer=row[0], cycle=row[1]) for row in db.execute(
                "SELECT DISTINCT employer,cycle FROM claims ORDER BY employer,cycle")]

    def source(self, id):
        with self.connect() as db:
            source = db.execute("SELECT body FROM sources WHERE id=?", (id,)).fetchone()
            claim = db.execute("SELECT body FROM claims WHERE source_id=?", (id,)).fetchone()
            if source:
                return {"source": json.loads(source[0]), "claim": json.loads(claim[0]) if claim else None}

    def records(self, term=""):
        with self.connect() as db:
            return [{"source": json.loads(raw), "claim": json.loads(claim) if claim else None}
                    for raw, claim in db.execute(
                        "SELECT s.body,c.body FROM sources s LEFT JOIN claims c ON c.source_id=s.id "
                        "WHERE instr(lower(s.body),lower(?))>0 ORDER BY s.known_at DESC,s.id LIMIT 200",
                        (term,))]
