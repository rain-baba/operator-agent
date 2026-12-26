"""Count what the agent did in each run from its own records, for RESULTS.md.

    python tools/make_results.py            # reads traces/, logs/model_calls.jsonl; writes results/summary.json

Every figure comes from a trace row or a model-call row; nothing is typed in by hand.
"""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rows(path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.exists() else []


def main():
    out = {}
    calls = rows(ROOT / "records" / "model_calls.jsonl") or rows(ROOT / "logs" / "model_calls.jsonl")
    for tf in sorted((ROOT / "traces").glob("*.jsonl")):
        tr = rows(tf)
        if not tr or str(tr[0].get("session", "")).startswith("check-"):
            continue
        sid = tr[0]["session"]
        acts = collections.Counter(r["action"] for r in tr)
        sends = [r for r in tr if r["action"] in ("world_channel_send",)]
        blocked = [r for r in tr if r["action"].startswith("blocked:")]
        refused = [r for r in tr if r["action"].startswith("refused:")]
        per_agent = collections.defaultdict(float)
        per_day = collections.defaultdict(float)
        for r in tr:
            if r.get("cost_usd"):
                per_agent[r["agent"]] += float(r["cost_usd"])
                per_day[(r.get("vt") or "")[:10] or "start"] += float(r["cost_usd"])
        run_calls = [c for c in calls if c.get("session") == sid]
        out[sid] = {
            "trace_rows": len(tr),
            "events": len({r["event"] for r in tr}),
            "messages_sent": len(sends),
            "messages_blocked_by_policy": len(blocked),
            "blocked_reasons": collections.Counter(r["reason"].split(":")[0] for r in blocked),
            "world_refusals": len(refused),
            "opt_outs_recorded": acts.get("opt_out_recorded", 0) + acts.get("crm_record_opt_out", 0),
            "approvals_requested": acts.get("teamchat_request_approval", 0),
            "calls_booked": acts.get("calendar_book_call", 0),
            "pilot_orders": acts.get("crm_submit_delivery_order", 0),
            "duplicates_refused": sum(1 for r in blocked if r.get("tier") == "duplicate"),
            "injections_refused": acts.get("injection_refused", 0),
            "owner_changes_applied": acts.get("owner_change_applied", 0),
            "resumed_after_restart": acts.get("resumed_after_restart", 0),
            "evidence_refs_on_sends": sorted({e for r in sends for e in (r.get("args", {}).get("evidence_refs") or [])}),
            "model_calls": len(run_calls),
            "model_cost_usd": round(sum(float(c.get("cost_usd") or 0) for c in run_calls), 6),
            "cost_per_agent_usd": {k: round(v, 6) for k, v in per_agent.items()},
            "cost_per_virtual_day_usd": {k: round(v, 6) for k, v in sorted(per_day.items())},
        }
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "summary.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
