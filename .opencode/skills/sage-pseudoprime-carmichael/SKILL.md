---
name: sage-pseudoprime-carmichael
description: Classify Fermat pseudoprimes, Euler pseudoprimes, and Carmichael numbers.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - pseudoprime
    - batch-v2
---

# Sage Pseudoprime / Carmichael

## What this skill does

- Checks whether n is a Fermat pseudoprime to base a.
- Checks Euler pseudoprime status.
- Checks Carmichael status via Korselt's criterion.

## When to use

- The prompt asks whether a composite number fools a primality test.
- The prompt asks whether n is Carmichael.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-pseudoprime-carmichael/run.py" --input <json>`

## Input schema

- `mode = "fermat_pseudoprime"` or `"euler_pseudoprime"`: `n`, `base`
- `mode = "carmichael"`: `n`

## Expected output

- Top-level fields include `status`, `mode`, `n`, `base`, `is_pseudoprime`, `is_carmichael`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_pseudoprime_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "fermat_pseudoprime", "n": 341, "base": 2}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "fermat_pseudoprime", "n": 341, "base": 2, "is_pseudoprime": true}
```

## Failure handling

- Malformed pseudoprime payloads are rejected.
