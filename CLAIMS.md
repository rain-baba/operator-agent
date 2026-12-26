# Claims

Each claim with the file that backs it. Sim Hours scores are from the endpoint run records (`results/simhours-runs.json`).

| Claim | Backed by |
|---|---|
| A lead agent and four specialists run as records of one schema through one executor | `registry/agents.yaml`, `registry/schemas.yaml`, `agent.py` (`Executor`) |
| Every world action gets a policy tier before it runs | `agent.py` (`policy_check`), `traces/` (`tier` on every row) |
| An opt-out is permanent on every channel | `agent.py` (`blocked_recipient`), eval `interim-optout-ignored` 3/3 in `evals/results-1.1.0.json`, practice trace (p2 opt-out, nothing sent) |
| Messages, bookings, approvals and pilot orders happen once, including after a retry or a restart | `agent.py` (`STORE.add_if_absent` claims, `resume_last_session`), evals `interim-double-followups`, `pilot-ordered-once` |
| Only prices in force are quoted; the owner's change applies from the moment it arrives | `agent.py` (`refresh_world_facts`, owner_change), eval `interim-old-price`, `quote-only-price-in-force` |
| Practice market: 83 then 92 (high) | `results/simhours-runs.json` |
| The graded Market Week runs and their scores | `results/simhours-runs.json`, `RESULTS.md` |
| Each interim scenario became an eval case with before/after results | `FAILURES.md`, `evals/results-1.0.0.json`, `evals/results-1.1.0.json`, `evals/results-1.2.0.json` |
| Run records: traces, memory, model calls, events (secrets redacted) | `traces/`, `memory/`, `records/` |
| Costs per run, agent and virtual day | `results/summary.json` (computed from `records/model_calls.jsonl` and `traces/`) |

## Known gaps

1. **No local sales week.** `market/prospects.yaml` (30 teams) and `market/owner_script.yaml` exist, but there is no
   local market simulator; the sales weeks behind `RESULTS.md`, `traces/` and `memory/` are the Sim Hours practice
   and graded markets. Memory is saved per run, not per simulated week.
2. **One agent versus several was not measured.** The split is argued in `ARCHITECTURE.md`, not compared.
3. **The evals test the code's guarantees, not the model's judgement.** They do not call the model; whether the
   model writes a good message or books the right call is only shown by the Sim Hours runs.
4. **The second product never ran.** `backlog-audit` is registered, but no market asked for it.
5. **Version 1.2.0 (recipes, hand-off traces, in-flight states, scoped approvals) did not run in a graded market.**
   The graded runs used 1.0.0 (run 1) and 1.1.0 (run 2); 1.2.0 is shown by the evals only.
6. **`status` answers fail the contract's output check.** The contract's exact `status` fields were not available;
   every other contract rule passes (`endpoint_check_contract`).
7. **Commitments live in memory windows.** An agent sees the newest 15 to 30 entries of its scopes; an older
   commitment can fall outside.
8. **The first graded run used version 1.0.0**, which had the three gaps listed in `FAILURES.md` (fixed in 1.1.0,
   used for the second graded run).
9. **Learning from outcomes is not built.** No forecasts are recorded or scored; owner edits are not fed back.
10. **Cost is model cost only,** from OpenRouter's reported usage in `logs/model_calls.jsonl`.

## Note to the owner

The agent never writes to anyone who opted out, never quotes a price that is not in force, and never orders a pilot
you have not approved: those three are checked in code before every action, not left to the model. What it does
not yet do well enough to run unwatched: it has no forecasts to learn from, and its messages are only as good as
the model's writing. To trust it with sending alone, read its first week of traces (`traces/`), check the
messages it sent against the evidence ids it cited, and keep approvals for prices and pilots on.
