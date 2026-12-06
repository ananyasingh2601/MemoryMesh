# MemoryMesh submission form draft

**Track** Artificial Intelligence  
**Challenge** SNH-AI-03  
**Official deadline** 6 December 2026

| Required field | Draft or private input |
|---|---|
| Registration ID | Participant enters verified registration ID privately |
| Project ID | Participant enters organizer-issued Project ID privately |
| Full Name | Participant enters registered name |
| Email ID | Participant enters registered email privately |
| Mobile Number | Participant enters registered Indian 10-digit number privately |
| Problem Statement | Use the text below |
| Proposed Solution | Use the text below |
| Technologies Used | Use the stack below |
| PPT (Drive Link) | Pending authorized upload with anyone-with-link viewer access |
| GitHub / Source Code Repository Link | Pending authorized sharing and access check |
| Demo Video | Local captioned recording ready (174.2 seconds); authorized share link pending |

## Problem statement

SNH-AI-03: MemoryMesh, Conflict-Aware Long-Term AI Memory. AI agents accumulate outdated, contradictory, duplicated and context-dependent information. They need to decide whether incoming memory replaces, modifies, coexists with or should be rejected from active memory while retaining temporal validity, source provenance, confidence, contradictions, context and dependencies. Our fictional placement-policy demonstration makes these memory failures concrete through changing rules and conflicting notices.

## Proposed solution

MemoryMesh validates typed claims and literal source evidence from fictional notices, using optional local Qwen extraction for bounded prose or a clearly labeled offline template parser. A deterministic engine classifies memory changes using explicit correction intent, configured issuer permissions, scope, time and prerequisites. SQLite preserves source history, typed graph relationships and decision revisions. Contextual retrieval distinguishes effective time from knowledge time and abstains on unresolved trusted contradictions. The workbench exposes evidence, excluded claims, graph relationships and historical replay. On 33 frozen developer-designed synthetic queries, MemoryMesh scored 33 exact versus 25 for the latest trusted baseline and abstained on all 12 designated abstention cases. These are synthetic results, not a claim of production accuracy. An additional unscored server-version fixture reproduces the portal's example at the engine boundary.

## Technologies used

Python 3.11, FastAPI, Pydantic, Uvicorn, SQLite, HTML/CSS/JavaScript, Ollama, Qwen2.5-3B-Instruct, pytest and Playwright.

Check shared materials from a logged-out viewer before authorized submission. The public form gives the deadline date and leaves the cutoff hour unverified. [Official form](https://snh.hiringspectov.com/submission/) · [Deck format](https://snh.hiringspectov.com/submission/format/)
