---
name: sage-prime-pattern-search
description: Search for consecutive composite blocks and fixed-offset prime tuple patterns such as p, p+2, p+6.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - prime-search
    - batch-v2
---

# Sage Prime Pattern Search

## What this skill does

- Finds the first run of k consecutive composites.
- Finds the first few prime tuples for a given offset pattern like [0, 2, 6] or [0, 4, 6].

## When to use

- The prompt asks for neighboring composites.
- The prompt asks for the smallest prime tuples of a fixed offset pattern such as p, p+2, p+6.
- The prompt gives an explicit tuple shape and wants the first few matching prime tuples.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-prime-pattern-search/run.py" --input <json>`

## Input schema

- `mode = "consecutive_composites"`: `count`
- `mode = "prime_tuple"`: `offsets`, `count`

## Expected output

- Top-level fields include `status`, `mode`, `block`, `offsets`, `tuples`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_prime_pattern_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "prime_tuple", "offsets": [0, 2, 6], "count": 4}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "prime_tuple", "tuples": [[5, 7, 11], [11, 13, 17], [17, 19, 23], [41, 43, 47]]}
```

## Failure handling

- Malformed offset lists are rejected.
- This family is the preferred router for fixed-offset tuple searches and should win over the interval/counting family.
