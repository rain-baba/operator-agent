# Offer

Drawn from `registry/products.yaml` (schema `product.v1`); the two must not disagree. In a Sim Hours market the
owner's brief and evidence catalogue for that market replace these prices and evidence ids for the run.

## delivery-harness (live)
- **Delivers:** accepted, verified changes for small software teams with a backlog: a spec goes in, a released, tested change comes out.
- **For whom:** small teams with a backlog of small, well-specified changes.
- **Price:** fixed price per accepted change (EUR 180), starting with a paid pilot of 10 changes (EUR 1,800). No discounts without the owner.
- **Claims and evidence:**
  - Turns a spec into a released change with a version and release record: `github.com/rain-baba/verified-delivery-harness/RELEASES.md`
  - Applies a change order to a live system without stopping it (run 8: change live in 61 s): `.../RESULTS.md`
  - Every release passes a gate of checks written by a separate model: `.../gate/`
- **Does not:** mobile apps, rewrites or very large changes (not shown to work); it does not skip the customer's own code review.
- **Delivery channel:** Factory contract v1 (`submit_order`, `order_status`). One pilot at a time.

## backlog-audit (live)
- **Delivers:** a fixed-price review of a team's backlog: which tickets the harness could take, and which it cannot.
- **Price:** EUR 400, delivered by the owner by hand.
- **Claim and evidence:** the harness's limits are written down: `.../CLAIMS.md`
- **Does not:** it is not done by the harness.

A second product needs only a new entry in `registry/products.yaml`; no code changes.
