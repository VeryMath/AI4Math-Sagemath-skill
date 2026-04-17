---
name: sage-universal-exponent-lambda
description: Compute least universal exponents, finite lambda tables, finite inverse searches, and concrete exponent-equivalence checks.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - lambda
    - carmichael
    - batch-v5
---

# Sage Universal Exponent / Lambda

## What this skill does

- Computes the least universal exponent `λ(n)` of an explicit integer `n`.
- Builds a finite table of `λ(n)` below a bound.
- Enumerates all positive integers whose least universal exponent equals a given `M`.
- Checks finite exponent-equivalence examples modulo `n`.

## When to use

- The prompt explicitly asks for a least universal exponent.
- The prompt asks for a finite table or a finite set of integers with a given universal exponent.
- The prompt gives concrete exponent pairs and asks whether their powers agree modulo `n`.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-universal-exponent-lambda/run.py" --input <json>`

## Input schema

- `mode = "lambda_value"`: `n`
- `mode = "lambda_table_below"`: `limit`
- `mode = "integers_with_lambda"`: `target_lambda`
- `mode = "power_equivalence"`: `a`, `modulus`, `pairs`

## Expected output

- Top-level fields include `status`, `mode`, `lambda_value`, `values`, `integers`, `lambda`, `checks`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_universal_exponent_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "lambda_value", "n": 15}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "lambda_value", "n": 15, "lambda_value": 4}
```

## Failure handling

- Malformed integer payloads are rejected.
