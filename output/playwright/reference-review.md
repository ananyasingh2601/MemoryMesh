# Reference-theme verification

5 December 2026 IST. Local implementation inspired by the participant's [Nixtio reference](https://dribbble.com/shots/27627802-Banking-Dashboard-UI-Design). See DESIGN.md for the observed palette, original implementation choices and accessibility tokens.

## Results

- Backend regression: `.venv/Scripts/python -m pytest -q`: 22 passed; one existing Starlette/AnyIO deprecation warning.
- `reference-checks-1.js`: 16 assertions, resolver, temporal/context scenarios and source inspection.
- `reference-checks-2.js`: 9 assertions, real preview/commit, ledger persistence and evaluation.
- `reference-checks-3.js`: 17 assertions, all four workbench screens at 1440, 1366 and 390px and mobile scenario disclosure.
- `reference-states.js`: 9 assertions, keyboard, loading, injected network failure and stale-preview recovery.
- `reference-landing-checks.js`: 26 assertions, actual API results, context handoff, ledger count, navigation, keyboard, retry and overflow. Landing captures at 1440, 1366, 768, 390 and 320px; the other four screens additionally checked at 768 and 320px.
- Total: 77 browser assertions. Repeated runs are not counted twice. No normal-flow console errors or uncaught browser exceptions. Recovery tests intentionally produce network errors.
- All seven frozen benchmark/result file hashes match `output/notice-corrections-smoke/regression.json`; scored results were not recomputed or altered.

## Actual behavior and visual review

The landing page resolves Data Analyst to 7 and Cloud Ops to 7.5 from persisted fictional notices. Selecting Inspect this decision opens the matching workbench context. Query failure clears the available handoff and provides a working retry. Inventory reads the actual ledger; QA screenshots show 10 records because the separate ingestion test adds UICHECK. The user's running database remains separate with its existing records.

Reviewed desktop and mobile captures. Fixed the initial body/route-selector collision, mobile long-reference crowding, introduction contrast and corrupted HTML punctuation before final captures. Tables and graph scroll within their containers. Narrow-screen navigation scrolls horizontally within the navigation region. Text/boundary calculations: muted on white 6.22:1; white on orange 4.95:1; main text on white 16.67:1; accent on cream 6.98:1; input boundaries 3.20:1. This is not a full accessibility certification.

## Reproduction

Start the application using a new isolated database on port 8768 (see the project's database environment variable and local startup instructions). Start a Playwright CLI session named `mm-reference` with Microsoft Edge. Run scripts 1, 2, 3, states and landing in order using CLI `run-code`. Script 2 assumes UICHECK has not already been committed. The other scripts may be rerun. Files are standalone async page functions; PowerShell callers can read them as raw text and replace newlines with spaces for the CLI argument.

Captures: `reference-{workbench,ingest,ledger,evaluation}-{1440,1366,390}.png`, `reference-overview-{1440,1366,768,390,320}.png`, and `reference-mobile-scenarios.png`. The downloaded reference image is ignored by version control and is not a product asset.

## Limits

No provider/model call was required for this visual revision. Current health reports offline template mode and Ollama unavailable. No benchmark, resolver or database schema change was made. Generalization, participant metadata, final video and authorized publication remain outside this interface milestone.
