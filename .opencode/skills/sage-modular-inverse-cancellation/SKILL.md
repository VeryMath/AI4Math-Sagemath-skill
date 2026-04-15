---
name: sage-modular-inverse-cancellation
description: Check invertibility mod m, compute inverses, and emit proof-checkable witness data for modular cancellation tasks.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - modular-inverse
    - proof-checkable
    - batch-v2
---

# Sage Modular Inverse / Cancellation

## What this skill does

- Computes modular inverses when they exist.
- Checks invertibility via gcd(a, m) = 1.
- Returns witness-style proof fields for existence claims.

## When to use

- The prompt asks for a modular inverse or whether an inverse exists.
- The prompt asks whether cancellation is valid modulo m.

## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-modular-inverse-cancellation/run.py" --input <json>`

## Input schema

- Required inputs: `mode`, `a`, `modulus`
- `mode = "inverse"`: compute invertibility and one inverse witness
- `mode = "cancellation"`: additionally require `left`, `right`

## Expected output

- Top-level fields include `status`, `mode`, `exists`, `inverse`, `gcd`, `claim`, `obligations_satisfied`, `counterexample_found`, `witness`, `reason`

Canonical reject reasons:

- `invalid_modular_inverse_payload`
- `invalid_modulus`
- `invalid_cancellation_payload`

## Benchmark-aligned example

Input:

```json
{"mode": "inverse", "a": 7, "modulus": 17}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "inverse", "exists": true, "inverse": 5, "obligations_satisfied": true}
```

## Failure handling

- Non-positive moduli or malformed payloads are rejected.
