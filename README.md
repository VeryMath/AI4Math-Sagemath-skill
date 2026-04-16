# sagemath-skill

An OpenCode-first SageMath skill repository for number theory tasks.

This repository keeps only the parts that can run independently of Codex:

- `.opencode/agents/` for OpenCode agent entrypoints
- `.opencode/skills/` for 41 Sage-oriented skill contracts
- `toolchains/` for adapter entrypoints and shared runtime helpers
- `benchmarks/` for machine-checkable cases and rubrics
- `structured_output/初等数论及其应用(第五版)/` for the latest validated number theory source corpus snapshot

The following project areas were intentionally left out:

- Codex orchestration and batch-control code
- multi-book inventory outside `初等数论及其应用(第五版)`
- reports, caches, and generated verification artifacts unrelated to OpenCode runtime

The mirrored `structured_output/初等数论及其应用(第五版)/` snapshot currently reflects the latest validated extraction state from the upstream workspace:

- `total_containers = 205`
- `item_count = 1917`
- `review_queue_count = 0`

## Quick Start

Create the local Python environment expected by the skill contracts:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Make sure these commands are available on `PATH`:

```bash
opencode --version
sage --version
```

Run one adapter directly:

```bash
python toolchains/adapters/sage-gcd-bezout/run.py --input '{"a": 45, "b": 75}'
```

Or run through OpenCode:

```bash
opencode run \
  --agent math-eval \
  --dir "$PWD" \
  "求 45 和 75 的最大公因子，并给出一个贝祖等式证明。"
```

Successful OpenCode responses are expected to return a `FINAL_JSON` object with a non-empty `sagemath_code` field.

## Notes

- The skill contracts call `.venv/bin/python`, so creating `.venv` is the recommended setup.
- The structured output keeps original extraction provenance fields. Some of those fields still mention the historical extraction pipeline, but the runtime in this repository does not depend on Codex.
- Sage absence should be treated as an environment blocker for official verification, not as a passing run.
