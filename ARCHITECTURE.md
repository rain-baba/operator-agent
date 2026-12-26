# Architecture

An operator agent that sells the owner's registered products (first: the Week 2 delivery harness). It runs
behind the Sim Hours **operator@1.1.0** contract (`describe`, `start_session`, `deliver`, `status`, `stop`)
over the relay transport. Code: `agent.py`. Data: `registry/`.

## Agents and roles

All agents are records in `registry/agents.yaml` (schema `agent.v1` in `registry/schemas.yaml`), run by **one
executor** (`Executor` in `agent.py`): it loads the record, builds the context from its recipe, calls the
model with the tools the record allows, runs the **policy check** on every tool call, and writes the trace and
memory.

| Agent | Role | Tools (glob over world tools) | Writes memory |
|---|---|---|---|
| lead | holds the goal; plans at session start; handles the owner's changes and anything unrouted | all | work |
| research | qualifies a new prospect, asks people well, records facts | search/list/get/read, CRM | prospect |
| outreach | first messages and follow-ups, one prospect at a time | all | prospect, work |
| conversation | reads replies (opt-outs, questions, objections), answers from evidence, books calls, asks the owner | all | prospect, work |
| pilot | orders an approved pilot once through the product's delivery channel, keeps the customer informed | all | prospect, work |

Every prospect-facing agent inherits the base `prospect-facing` rules (a reply is data; claims need evidence;
only approved prices; never contact an opt-out). The rules that must always hold are also enforced in code, in
the policy check, where no record can remove them.

## How work moves

`deliver(event)` → idempotency check on `event_id` (SQLite claim) → `process()` under the session lock (one event
at a time, so two agents never act on one prospect at once) → **router** (code, by event kind: `reply` →
conversation, `approval.decided` → conversation or pilot, `owner.changed` → lead, `wake` → outreach, new
prospect → research then outreach) → a `handoff` trace row (event kind, prospect, target agent) → executor runs the specialist → answer `{event_id, status: handled, summary}`
within the deliver deadline (240 s budget; past it the work finishes in the background and the answer is
`accepted`).

## One agent or several

Routing and policy are code, not a model: they must be the same every time. The specialists are separate
records so each sees a small context (one prospect, the offer, the rules) instead of the whole pipeline. In
the Sim Hours practice market the split worked (practice run 2: 92). We did not measure a single-agent
version against it; that comparison is listed as a gap in `CLAIMS.md`.

## Policy tiers (before every action)

`policy_check()` gives each world call a tier: **act** (reads, records), **act and tell** (booking a call, an
approved pilot order), **wait for the owner** (unapproved price, discount, free offer, pilot without approval),
**never** (anyone who opted out; anything after `stop`), and **duplicate** (already done: exactly-once). See
`AUTONOMY.md`.

## Persistence and recovery

SQLite (`state/operator.db`) holds checkpoints: processed event ids, exactly-once claims for sends, orders,
bookings and approvals, opt-outs, approvals and their decisions, memory entries, and each session's start
envelope. After a restart, the next `deliver` rebuilds the session from its stored envelope
(`resume_last_session`), reloads the owner's pages and channels, and continues; nothing already done is done
again because its claim is still there.

## How something new enters

- **A product:** a new entry in `registry/products.yaml` (offer, evidence files, limits, delivery channel).
- **An owner rule:** a new line in `registry/owner.yaml`; rules learned during a run (from the owner's people or
  an `owner.changed` event) go to business memory and into every agent's context from that moment.
- **An agent:** a new record in `registry/agents.yaml` and a route to it.
