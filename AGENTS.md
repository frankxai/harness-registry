# AGENTS.md · harness-registry

Agent contract for this repo (PROPOSED, 13 Dec 2026). It adds no new policy; it records how the repo already works.

## Read first (portfolio)

Before portfolio-level work (strategy, cross-repo agents, gates), read [`frankxai/agentic-ops` AGENTS.md](https://github.com/frankxai/agentic-ops/blob/main/AGENTS.md), the estate's reviewed portfolio authority. Proposed strategy docs are in review at [agentic-ops#784](https://github.com/frankxai/agentic-ops/pull/784) and are not policy until merged. Link, don't copy: if this file conflicts with agentic-ops, agentic-ops wins.

## What this repo is

`registry.json` is the source of truth for the cross-CLI harness index. `registry.html` is generated from it by `build_registry_page.py`; never hand-edit the HTML.

## Build and test

Python 3.11+, stdlib only. Run before asking for review:

```bash
python scripts/check_rows.py --selftest
python scripts/check_rows.py
python build_registry_page.py --check   # render + self-grade, exits 1 on fail
```

`python scripts/flag_stale.py` checks wall-clock freshness. CI (`.github/workflows/registry-check.yml`) runs it on pushes to main, weekly and on manual dispatch, not on pull requests.

## Rules

- Every entry must feed a decision: adapter priority, routing rule or positioning.
- A row says LIVE only with measured numbers. Leave `measured_diff` as pending until a battery run backs it.
- Change `registry.json` and re-render `registry.html` in the same PR.

## Gates

- Work on a branch named `agent/<harness>/<scope>` and open draft PRs. CTO reviews before merge.
- No spend, secrets, DNS, deletes or deploy changes from an agent session. Leave `.github/workflows/pages.yml` to the owner.
