# Operator agent (TRP2 Week 3)

A persistent, multi-agent operator that sells the products its owner registers, starting with the Week 2
verified delivery harness. It runs behind the Sim Hours **operator@1.1.0** contract over the relay transport.
Test mode only: every prospect is simulated and every message stays in the sandbox.

## Run it

```
pip install -r requirements.txt
copy .env.example .env        # SWRELAY_KEY (relay key of an operator endpoint), OPENROUTER_API_KEY
python check_model.py         # each model must say "OK, calls tools"
python agent.py               # wait for "relay connected"; then start a run in Sim Hours
python evals/run_evals.py     # eval cases, pass^3
python tools/make_results.py  # counts for RESULTS.md from traces/ and logs/
```

## Framework and models

No agent framework: one executor loop in `agent.py` (OpenAI-style tool calling through OpenRouter) and the
official `mcp` Python client for the relay and the world. Models: `mistralai/mistral-5-flash`, falling back to
`deepseek/deepseek-v4.1-flash-1214` (both checked by `check_model.py`).

## Where things are

| Ask | File |
|---|---|
| Agents, roles, how work moves, persistence, policy tiers | `ARCHITECTURE.md`, `agent.py` |
| Context per agent, shared facts, memory, compaction | `CONTEXT.md` |
| Registries and schemas | `registry/agents.yaml`, `registry/products.yaml`, `registry/owner.yaml`, `registry/schemas.yaml` |
| Offer and rules | `OFFER.md`, `RULES.md` |
| Simulated market and owner script | `market/prospects.yaml` (30 teams), `market/owner_script.yaml` |
| Memory, traces | `memory/`, `traces/` |
| Evals and results per version | `evals/run_evals.py`, `evals/results-1.0.0.json`, `evals/results-1.1.0.json` |
| Failures before and after | `FAILURES.md` |
| Results of the runs | `RESULTS.md`, `results/summary.json` |
| Autonomy lines | `AUTONOMY.md` |
| Claims and gaps | `CLAIMS.md` |

## Credit

Reused from my Week 2 harness (`github.com/rain-baba/verified-delivery-harness`): the relay loop and the world MCP
client pattern. Everything else here (registries, executor, policy check, memory, router, evals) was written for
this week. The `mcp` and `httpx` libraries are open source.
