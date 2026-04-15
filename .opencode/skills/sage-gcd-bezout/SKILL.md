---
name: sage-gcd-bezout
description: Verify gcd computations and Bezout certificates for integer pairs from number theory exercises. Use when the user asks for gcd, extended Euclid, or linear combinations proving a gcd.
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

## Tool contract

Invoke:

`.venv/bin/python "$PWD/toolchains/adapters/sage-gcd-bezout/run.py" --input <json>`

## Input schema

- Required inputs: `a`, `b`
- Optional inputs: `none`

## Expected output

- Top-level output fields: `status`, `gcd`, `coefficients`, `identity_lhs`, `normalized_pair`, `diagnostics`, `reason`
- Official regression expects Sage on `PATH`; the adapter also reports runtime diagnostics so blocked environments are obvious.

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
