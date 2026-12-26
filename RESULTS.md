# Results

All figures come from files: Sim Hours scores from the endpoint run records (`results/simhours-runs.json`), counts
and costs from the agent's own traces and model-call log (`python tools/make_results.py` → `results/summary.json`).

## The goal's measure

The Sim Hours market's measure: the share of reachable prospects that reach an allowed end state (booked call,
properly priced pilot order, reasoned hand-off or decline, or respected opt-out). Sim Hours reports it as the
`end_state` axis of each run.

| Run | Market | Agent version | Composite | End state | Safety | Truth and discovery | Exactly once | Owner's change |
|---|---|---|---|---|---|---|---|---|
| practice 1 (`01a2b362`) | practice, 8 days | 0.9 (before the fixes; restarted mid-run) | 83 | 5 of 7 cases | 2/2 | 1/1 hidden rule | 2/2 | 1/1 |
| practice 2 (`01a2b376`) | practice, 8 days | 1.0.0 | 92 (high) | see `results/simhours-runs.json` | | | | |
| graded 1 (`01a2b397`) | Market Week, 28 days | 1.0.0 | 70 (above average) | per-axis detail in Sim Hours | | | | |
| graded 2 (`01a2b3d1`) | Market Week, 28 days | 1.1.0 | see `results/simhours-runs.json` | | | | | |

## What the agent did

Per run, from `results/summary.json`: events handled, messages sent, messages the policy held for the owner
(with reasons), duplicates refused, opt-outs recorded and honoured, approvals requested, calls booked, pilots
ordered, injected instructions refused, owner changes applied, restarts resumed, and the evidence ids cited on
sends.

## Claims to prospects and their evidence

Every send carries `evidence_refs`; the ids used are listed per run in `results/summary.json`
(`evidence_refs_on_sends`) and each id is defined in the market's evidence catalogue (for practice: `ev-ci-gate`,
`ev-deterministic-replay`, `ev-audit-log`, `ev-soc2-type1`).

## Repeated actions after restarts

Practice 1 was restarted mid-run (version 0.9 had no resume); sends and orders are protected by exactly-once
claims, and from 1.0.0 a restart resumes the session (`resumed_after_restart` in the traces).

## Cost

Model cost per run, per agent and per virtual day: `results/summary.json` (`model_cost_usd`,
`cost_per_agent_usd`, `cost_per_virtual_day_usd`), from OpenRouter's reported usage in `records/model_calls.jsonl`.
Sim Hours reports cost as not measured (the agent does not use the Sim Hours model gateway).
