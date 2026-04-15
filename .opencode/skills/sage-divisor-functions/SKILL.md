---
name: sage-divisor-functions
description: Compute divisor-count and divisor-sum functions from the prime factorization of an integer.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - tau
    - sigma
    - batch-v1
---

# Sage Divisor Functions

## What this skill does

- Computes the divisor-count function `τ(n)`.
- Computes the divisor-sum function `σ(n)`.
- Returns the factorization used to produce those values.

## When to use

- The prompt asks for the number of divisors or the sum of divisors.
- The task uses Chapter 7 divisor-function formulas computationally.

## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-divisor-functions/run.py" --input <json>`

## Input schema

- Required inputs: `n`

## Expected output

- Top-level output fields: `status`, `factorization`, `tau`, `sigma`, `diagnostics`, `reason`

Canonical reject reasons:

- `invalid_positive_integer`

## Benchmark-aligned example

Input:

```json
{"n": 360}
```

Expected benchmark surface:

```json
{"status": "ok", "tau": 24, "sigma": 1170}
```

## Failure handling

- Non-positive integers: reject.
