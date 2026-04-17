---
name: sage-linear-congruence
description: Solve linear congruences of the form ax ≡ b (mod m), including multiple-solution cases. Use when the user asks for modular linear equations or complete residue-class solution sets.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - congruence
    - pilot
---

# Sage Linear Congruence

## What this skill does

- Solves `ax ≡ b (mod m)`.
- Reports whether a solution exists.
- Returns the complete set of incongruent solutions when solvable.

## When to use

- The task is a one-variable linear congruence.
- The user needs all distinct residue-class solutions, not just one witness.

## Tool contract

Invoke:

`.venv/bin/python "$PWD/toolchains/adapters/sage-linear-congruence/run.py" --input <json>`

## Input schema

- Required inputs: `a`, `b`, `modulus`
- Optional inputs: `none`

## Expected output

- Top-level output fields: `status`, `has_solution`, `solutions`, `solution_modulus`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_modulus`
- `invalid_linear_congruence`

## Benchmark-aligned example

Input:

```json
{"a": 6, "b": 3, "modulus": 9}
```

Expected benchmark surface:

```json
{"status": "ok", "has_solution": true, "solutions": [2, 5, 8], "solution_modulus": 3}
```

## Failure handling

- `modulus <= 0`: reject.
- Non-integer payloads: reject.
