---
name: sage-divisibility-linear-combination
description: Check divisibility claims and produce linear-combination witnesses for exact number theory tasks.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - divisibility
    - batch-v1
---

# Sage Divisibility / Linear Combination

## What this skill does

- Checks whether one integer divides another and returns the quotient when it exists.
- Determines whether a target integer lies in the integer span of two generators.
- Produces one deterministic witness pair when a linear-combination witness exists.

## When to use

- The prompt asks whether one integer divides another.
- The prompt asks whether a target can be written as an integer linear combination.
- The task needs a machine-checkable witness instead of a prose proof.

## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-divisibility-linear-combination/run.py" --input <json>`

## Input schema

- Required inputs: `mode`
- `mode = "divisibility"`: `dividend`, `divisor`
- `mode = "linear_combination"`: `a`, `b`, `target`

## Expected output

- Top-level output fields: `status`, `mode`, `is_divisible`, `quotient`, `has_witness`, `witness`, `gcd`, `target_check`, `diagnostics`, `reason`

Canonical reject reasons:

- `invalid_mode`
- `invalid_divisor`
- `invalid_linear_combination`

## Benchmark-aligned example

Input:

```json
{"mode": "linear_combination", "a": 2, "b": 5, "target": 11}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "linear_combination", "has_witness": true, "witness": [3, 1], "target_check": 11}
```

## Failure handling

- Zero divisor in divisibility mode: reject.
- Non-integer payloads: reject.
