---
name: sage-divisibility-linear-combination
description: Check divisibility claims and decide whether a target lies in the Z-span of two generators, returning one witness pair rather than a full Diophantine solution family.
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

## Do not use

- Do not use this family when the prompt asks for the full integer solution family of `ax + by = c`; that belongs to `sage-linear-diophantine`.
- Do not use this family when the prompt asks specifically for a gcd / Bezout certificate with target `gcd(a, b)`; that belongs to `sage-gcd-bezout`.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-divisibility-linear-combination/run.py" --input <json>`

## Input schema

- Required inputs: `mode`
- `mode = "divisibility"`: `dividend`, `divisor`
- `mode = "linear_combination"`: `a`, `b`, `target`

## Expected output

- Top-level output fields: `status`, `mode`, `is_divisible`, `quotient`, `has_witness`, `witness`, `gcd`, `target_check`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_mode`
- `invalid_divisor`
- `invalid_linear_combination`

## Benchmark-aligned example

Natural-language routing cue:

- 判断 11 是否能表示成 2 和 5 的整数线性组合，并返回 `mode = "linear_combination"` 的 witness；不要改成线性丢番图通解。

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
