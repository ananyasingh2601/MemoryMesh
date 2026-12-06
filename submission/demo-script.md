# MemoryMesh demo script

**Target 4:30. Organizer maximum 5:00.** Open the local workbench with a fresh synthetic database. Capture the application window. Keep the selected extraction mode visible.

| Time | On screen | Narration |
|---|---|---|
| 0:00–0:25 | Default workbench | “Three notices give different CGPA values. Which applies depends on who issued it, the student’s context, and when we learned it. These are fictional placement records.” |
| 0:25–1:05 | Compare Analyst and Cloud Ops on 4 Dec, then replay Analyst on 2 Dec | “The correction gives Data Analyst a threshold of 7. Cloud Ops still gets 7.5. On 2 December the correction was not yet effective. The forwarded 6.5 claim stays visible and excluded.” |
| 1:05–1:55 | Ingest an unseen notice, inspect preview, commit, then query Cloud Ops on 5 Dec | “This is a new source. The highlighted quote supplies the value. The server records a scoped modification and the new query cites this notice.” |
| 1:55–2:35 | Resolve Delayed notice, change Known by from 4 to 5 Dec, then show Cohort exception | “I keep the effective date fixed. The answer changes when the notice becomes known. A cohort exception can also require an applicable base claim.” |
| 2:35–2:55 | Resolve Official conflict | “Two official notices disagree in the same context. MemoryMesh abstains and cites both.” |
| 2:55–3:35 | Evaluation tab and one baseline discrepancy | “All variants share frozen synthetic inputs. MemoryMesh got all 33 exact and abstained on 12 of 12 designated cases. Latest trusted got 25 exact and resolved eight abstention cases.” |
| 3:35–4:15 | Architecture and measured model probe | “A local model proposes verbatim evidence. Validation checks it and the conflict engine stays deterministic. Query-time model calls are zero. The extraction probes took tens of seconds on this CPU.” |
| 4:15–4:30 | Evidence quote and graph | “The prototype supports two policy dimensions and bounded prose. The graph preserves the sources, context and dates needed to reproduce each decision.” |

For the new notice, use **Load offline template**, replace `Notice: NEW` with `Notice: LIVE-DEC05` and `Value: 7.1` with `Value: 7.05`. Preview and commit. Select **Cloud Ops · 4 Dec**, set both dates to 5 December and resolve. If showing the model probe, label it as a captured local run and show the actual model and timing.

Time the full rehearsal and check the final video length. The video share link remains pending participant authorization.

## Prepared recording

The current captioned video is 174.2 seconds and uses the actual browser with an isolated database. It follows the technical flow above with shorter pauses and no voice narration. The committed notice is LIVE-DEC06 with value 7.05. `output/playwright/demo-verification.json` records the actual sequence and timing. The accompanying SRT is editable. The earlier 4:30 narration remains available for a participant-recorded voiceover or live presentation.
