# SageMath Skill 50-Domain OpenCode Evaluation

This benchmark checks whether OpenCode discovers and uses `sagemath-skill`
across 50 randomly sampled SageMath reference domains.

Each case contains:

- a mathematical requirement,
- the expected skill lookup behavior,
- the expected mathematical or documentation result.

The companion runner copies nothing by itself. Run it from an experiment directory
that has:

- `.opencode/skill/sagemath-skill/SKILL.md`
- `.opencode/skills` pointing to the same skill directory, for OpenCode discovery
- `cases.json`

Then run:

```bash
python3 run_opencode_eval.py --cases cases.json --results results
```

The runner writes one raw JSONL event log per case plus summary JSON/Markdown.
