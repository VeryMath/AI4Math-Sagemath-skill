---
name: sage-quadratic-congruence-polynomial
description: Solve quadratic congruences by exhaustive modular checking.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - quadratic-congruence
    - batch-v2
---

# Sage Quadratic Congruence / Polynomial

## What this skill does

- Solves a x^2 + b x + c ≡ 0 (mod m) by direct modular search.
- Returns all incongruent residue-class solutions.

## When to use

- The prompt asks for all solutions of a quadratic congruence.
- The modulus is explicit and small enough for direct residue search.

## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-quadratic-congruence-polynomial/run.py" --input <json>`

## Input schema

- Required inputs: `a`, `b`, `c`, `modulus`

## Expected output

- Top-level fields include `status`, `a`, `b`, `c`, `modulus`, `solutions`, `reason`

Canonical reject reasons:

- `invalid_quadratic_congruence_payload`
- `invalid_modulus`

## Benchmark-aligned example

Input:

```json
{"a": 1, "b": 1, "c": 1, "modulus": 7}
```

Expected benchmark surface:

```json
{"status": "ok", "modulus": 7, "solutions": [2, 4]}
```

## Failure handling

- Non-positive moduli or malformed coefficients are rejected.
