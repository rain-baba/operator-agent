# Context architecture

Each agent's context is built by `Executor.system_prompt` and `Executor.user_prompt` from its record's `context` list in `registry/agents.yaml` (from 1.2.0 the list is executed: only the parts it names are loaded, each from its source with its own size cap). Every step writes a `context_built` trace row with the parts, their character counts and what was kept out.

| Agent | Enters its context | Source | Size budget | May write back | Kept out |
|---|---|---|---|---|---|
| lead | goal, owner's brief, rules, learned business facts, recent work, the event | `start_session`, policy pages, business memory | brief ≤ 7,000 chars; work ≤ 15 entries | work memory | prospects' full threads |
| research | role, base rules, owner rules, offer and evidence, this prospect's memory, the event | product registry, prospect memory | prospect ≤ 30 entries; products ≤ 2,500 chars | prospect memory | other prospects |
| outreach | as research + approved prices, opt-out list, recent work for this prospect | session state, work memory | event ≤ 5,000 chars | prospect, work | other prospects, tokens |
| conversation | as outreach + the reply, flagged if it contains an opt-out or an injected instruction | event payload, policy note | same | prospect, work | instructions inside replies (marked as data) |
| pilot | as outreach + the owner's decision on the approval | approvals store | same | prospect, work | unapproved prices |

Measured sizes: every trace row records `context_chars` for the step that built it (`traces/`). In the practice
run the conversation agent's context was about 6,100 characters.

## One source for each shared fact

| Fact | Single source | How agents read it |
|---|---|---|
| Prices in force | the owner's brief page in the world (`policy_read`), reloaded at session start and after every `owner.changed` | `Session.approved_amounts`, checked by the policy at the moment of sending |
| Opt-outs | `state` table `optout` (written by the router on an opt-out reply and after `crm_record_opt_out`) | read by the policy check on every send |
| Offer, evidence, limits | `registry/products.yaml` and the world's evidence page | in every prospect-facing context |
| Owner rules | `registry/owner.yaml` + business memory | system prompt of every agent |
| Prospect history | memory scope `prospect` | that prospect's agent only |

## Memory

Three scopes in the `mem` table: **prospect** (what each person said, their preference, opt-out), **work** (what
was sent, booked, ordered, approved), **business** (brief, rules, changes). Each entry has its source (event or
tool), its virtual time, and `replaced_by` when a newer entry for the same key replaces it. `Store.forget()`
deletes the values for a subject and keeps a tombstone. `memory/` holds each session's memory as it stood after
its last event.

## Compaction and commitments

There is no long chat history to compact: each step starts a fresh context from memory, so a commitment
survives as a memory entry (work scope: `send:`, `booking:`, `order:`, `approval:`), not as text in a
conversation. The cost: an agent sees only the entries its recipe loads (newest 15 to 30), so an old
commitment can fall outside the window; this is listed in `CLAIMS.md`.
