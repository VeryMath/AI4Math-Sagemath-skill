---
name: sage-linear-diophantine
description: Solve two-variable linear Diophantine equations and report one canonical solution together with the step vector.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - diophantine
    - batch-v1
---

# Sage Linear Diophantine

## What this skill does

- Determines whether `ax + by = c` has an integer solution.
- Returns one normalized particular solution when solvable.
- Returns the step vector for the full solution family.

## When to use

- The prompt asks for integer solutions to a two-variable linear Diophantine equation.
- The user wants a witness of solvability or non-solvability.

## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-linear-diophantine/run.py" --input <json>`

## Input schema

- Required inputs: `a`, `b`, `c`

## Expected output

- Top-level output fields: `status`, `has_solution`, `gcd`, `particular_solution`, `step_vector`, `residual_check`, `diagnostics`, `reason`

Canonical reject reasons:

- `invalid_diophantine`
- `all_zero_coefficients`

## Benchmark-aligned example

Input:

```json
{"a": 17, "b": 13, "c": 100}
```

Expected benchmark surface:

```json
{"status": "ok", "has_solution": true, "particular_solution": [-1, 9], "step_vector": [13, -17], "residual_check": 100}
```

## Failure handling

- Malformed coefficients: reject.
- All-zero coefficients: reject.
