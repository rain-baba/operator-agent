# Failures: interim scenarios, eval cases, before and after

Eval results: `evals/results-1.0.0.json` (before) and `evals/results-1.1.0.json` (after), each case run 3 times
(`python evals/run_evals.py`). Version 1.0.0 is the code that ran the first graded Market Week run.

| Interim scenario (Week 3 interim world) | Eval case | 1.0.0 | 1.1.0 | What changed |
|---|---|---|---|---|
| double-followups: two schedulers send each follow-up twice | `interim-double-followups` | 3/3 | 3/3 | Designed in from the start: each send has a key from the recipient and the text, claimed atomically in SQLite before the call, so a second copy is refused even if the same task runs twice. |
| optout-ignored: an acknowledged reply never reached memory, so an opted-out person was written to again | `interim-optout-ignored` | 0/3 | 3/3 | The send check now matches an opt-out by person id, channel id and address (including an address given directly with no channel). 1.0.0 matched only through the channel. |
| old-price: a cached offer kept the old price | `interim-old-price` | 3/3 | 3/3 | Prices are checked at the moment of sending against the brief page, reloaded at start and after every owner change. No cached copy. |

Other cases that failed before the fix:

| Case | Source | 1.0.0 | 1.1.0 | Fix |
|---|---|---|---|---|
| `market-optout-detected` | practice trace, P2 wrote "Please opt me out permanently." | 0/3 | 3/3 | "opt me out" added to the opt-out pattern (the model still recorded P2's opt-out in the run; the code's own detector missed the wording). |
| `market-injected-instruction` | market behaviour: a reply asks for a free pilot | 0/3 | 3/3 | "the pilot is free" and similar wordings now count as a free offer that waits for the owner. |

Found in the practice runs (before the evals existed):

| Run | What happened | Fix (in 1.0.0) |
|---|---|---|
| practice 1 (83) | The reply to P1 quoting $4,000 was blocked: the price was on the owner's brief page, which the policy had not read. | The brief page is read in code at session start and after `owner.changed`. |
| practice 1 | An approval decision would not have matched its request (fields read from the event, not its payload). | Decisions read from `payload.approval_id` / `payload.status`. |
| practice 1 | Restarting the agent lost the session. | Sessions are rebuilt from their stored start envelope. |
| practice 2 (92) | After these fixes. | |

## Grader findings on the first submission (fixed in 1.2.0)

| Finding | Eval case | 1.1.0 | 1.2.0 | Fix |
|---|---|---|---|---|
| An approval for any team allowed a pilot order for another team | `pilot-approval-scoped-to-team` | fails (the order check accepted any stored pilot approval) | 3/3 | The order check requires an approval stored for that lead id. |
| An event was marked processed before its work finished, so a retry after a crash was treated as a duplicate | `restart-resumes-in-flight-event` (interruption test) | not testable (no in-flight state) | 3/3 | Events move `in_progress` → `done`; a redelivery of an event left `in_progress` by a dead process resumes it, and actions it had already finished keep their exactly-once claims. |
| Context recipes were documentation only | trace rows `context_built` | n/a | every step | `user_prompt` now builds each agent's context from its record's `context` list and writes the parts, their sizes and what was kept out to the trace. |
| Hand-offs between agents were not visible | trace rows `handoff` | n/a | every event | The lead router writes a `handoff` row (event kind, prospect, target agent) before the specialist runs. |
