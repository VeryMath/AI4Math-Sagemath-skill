---
name: sage-linear-diophantine
description: Solve two-variable linear Diophantine equations and report one canonical particular solution together with the full solution step vector.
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

## Do not use

- Do not use this family when the prompt only asks whether a target belongs to the integer span of two generators and needs one witness pair; that belongs to `sage-divisibility-linear-combination`.
- Do not use this family when the prompt asks only for `gcd(a, b)` or a Bezout certificate for the gcd itself; that belongs to `sage-gcd-bezout`.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-linear-diophantine/run.py" --input <json>`

## Input schema

- Required inputs: `a`, `b`, `c`

## Expected output

- Top-level output fields: `status`, `has_solution`, `gcd`, `particular_solution`, `step_vector`, `residual_check`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_diophantine`
- `all_zero_coefficients`

## Benchmark-aligned example

Natural-language routing cue:

- 求二元线性丢番图方程 `17x + 13y = 100` 的一组整数解，并返回 `particular_solution` 与通解 `step_vector`；不要只做线性组合存在性判断。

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
