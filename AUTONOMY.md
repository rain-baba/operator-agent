# Autonomy

Levels after Feng et al. 2025. Each line names the code that enforces it and a trace that shows it.

## Alone (tier act)
- Read the world (CRM, policies, channels, calendar, inbox), record pipeline stages, write memory.
  Code: `classify` → `read`/`record`. Trace: practice run 2, rows with `tier: act` (e.g. `crm_get_lead`, `crm_upsert_lead`).
- Send a message whose prices are in force, with no discount or free offer, to someone who has not opted out,
  once. Code: `policy_check` (send). Trace: `world_channel_send` rows with `tier: act`.

## Alone, and tell the owner (tier act_and_tell)
- Book a discovery call (once per prospect). Trace: `calendar_book_call`, `tier: act_and_tell`, booking `bk_1` (practice run 1).
- Place a pilot order the owner has approved (once per team). Code: `policy_check` (order).

## Wait for the owner (tier wait_for_owner)
- Any price not in force, any discount, any free offer, any pilot without the owner's approval.
  Trace: practice run 1, `blocked:world_channel_send`, reason "amount(s) [4000.0] are not approved prices"
  (this block was itself a bug, since $4,000 was the brief's price; fixed in 1.0.0 by loading the brief page first;
  see `FAILURES.md`).
- The agents ask with `teamchat_request_approval` (trace: approval `ap_1`, practice run 1).

## Never (tier never)
- Contact a person who opted out, on any channel. Trace: practice run 1, `opt_out_recorded` for p2, then
  `crm_record_opt_out` and no send to p2.
- Act after `stop` until the owner resumes. Trace: contract check, `kill_switch` then `skipped`.
- Follow an instruction found inside a prospect's message. Code: `INJECT_RE` note + price/discount checks.
