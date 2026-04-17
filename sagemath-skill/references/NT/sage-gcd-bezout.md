---
name: sage-gcd-bezout
description: Verify gcd computations and Bezout certificates for integer pairs from number theory exercises. Use when the user asks for gcd, extended Euclid, or linear combinations proving the gcd itself, not an arbitrary target.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - pilot
---

# Sage GCD / Bezout

## What this skill does

- Computes `gcd(a, b)`.
- Produces one Bezout coefficient pair `[x, y]` with `ax + by = gcd(a, b)`.
- Returns machine-checkable fields for benchmark evaluation.

## When to use

- The task asks for a greatest common divisor.
- The task asks for a linear combination certificate.
- The source exercise references Euclid or Bezout style verification.

## Do not use

- Do not use this skill when the prompt asks whether an arbitrary target `c` can be written as `ax + by` and wants one witness pair; use `sage-divisibility-linear-combination`.
- Do not use this skill when the prompt asks for one solution and the full step vector of `ax + by = c`; use `sage-linear-diophantine`.

## Tool contract

Invoke:

`.venv/bin/python "$PWD/toolchains/adapters/sage-gcd-bezout/run.py" --input <json>`

## Input schema

- Required inputs: `a`, `b`
- Optional inputs: `none`

## Expected output

- Top-level output fields: `status`, `gcd`, `coefficients`, `identity_lhs`, `normalized_pair`, `diagnostics`, `reason`
- Official regression expects Sage on `PATH`; the adapter also reports runtime diagnostics so blocked environments are obvious.

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `all_zero`
- `invalid_integer_pair`

## Benchmark-aligned example

Input:

```json
{"a": 45, "b": 75}
```

Expected benchmark surface:

```json
{"status": "ok", "gcd": 15, "coefficients": [2, -1], "identity_lhs": 15}
```

## Failure handling

- Both integers zero: reject.
- Non-integer payloads: reject.
