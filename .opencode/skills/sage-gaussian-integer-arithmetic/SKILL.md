---
name: sage-gaussian-integer-arithmetic
description: Simplify Gaussian-integer expressions, test divisibility, and emit the lattice basis of multiples.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - gaussian-integer
    - batch-v2
---

# Sage Gaussian Integer Arithmetic

## What this skill does

- Simplifies products of Gaussian-integer factors and powers.
- Checks Gaussian divisibility with explicit quotient witnesses.
- Returns the integer lattice basis for multiples of a Gaussian integer.

## When to use

- The prompt asks to simplify an expression into a + bi.
- The prompt asks whether α divides β in Z[i].
- The prompt asks for all multiples of α.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-gaussian-integer-arithmetic/run.py" --input <json>`

## Input schema

- `mode = "simplify"`: `expressions` with factor lists
- `mode = "divisibility_cases"`: `cases`
- `mode = "divisible_lattice"`: `alpha`

## Expected output

- Top-level fields include `status`, `mode`, `expressions`, `cases`, `basis`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_gaussian_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "simplify", "expressions": [{"factors": [{"real": 2, "imag": 1, "exponent": 2}, {"real": 3, "imag": 1, "exponent": 1}]}]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "simplify"}
```

## Failure handling

- Malformed Gaussian coefficient payloads are rejected.
