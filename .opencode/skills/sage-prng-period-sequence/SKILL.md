---
name: sage-prng-period-sequence
description: Compute sequence prefixes and periods for textbook pseudo-random generator recurrences.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - prng
    - batch-v1
---

# Sage PRNG Sequence / Period

## What this skill does

- Computes finite prefixes of linear congruential generators.
- Computes finite prefixes of the middle-square method.
- Computes finite prefixes of modular Fibonacci generators and reports observed periods when available.

## When to use

- The prompt asks for the first terms of a pseudo-random sequence.
- The prompt asks for the period length of a recurrence-based generator.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-prng-period-sequence/run.py" --input <json>`

## Input schema

- Required inputs: `mode`, `terms`
- `mode = "lcg"`: `a`, `c`, `modulus`, `seed`
- `mode = "middle_square"`: `seed`, `width`
- `mode = "fibonacci_mod"`: `modulus`, `x0`, `x1`

## Expected output

- Top-level output fields: `status`, `mode`, `sequence`, `period`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_mode`
- `invalid_generator_payload`

## Benchmark-aligned example

Input:

```json
{"mode": "lcg", "a": 5, "c": 2, "modulus": 19, "seed": 6, "terms": 10}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "lcg", "period": 9}
```

## Failure handling

- Non-positive moduli, widths, or term counts: reject.
- Malformed generator payloads: reject.
