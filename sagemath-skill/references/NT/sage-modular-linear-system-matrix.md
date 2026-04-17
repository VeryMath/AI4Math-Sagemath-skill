---
name: sage-modular-linear-system-matrix
description: Multiply matrices mod m, invert explicit matrices mod m, and solve explicit linear congruence systems.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - matrix
    - linear-system
    - batch-v3
---

# Sage Modular Linear System / Matrix

## What this skill does

- Computes matrix products modulo m.
- Computes inverses of small invertible matrices modulo m.
- Solves explicit small linear congruence systems modulo m.
- Checks involution-style matrix claims with proof-checkable witness fields.

## When to use

- The prompt asks for a matrix product modulo m.
- The prompt asks for the inverse of an explicit matrix modulo m.
- The prompt gives an explicit linear congruence system and asks for its solutions.
- The prompt asks whether an explicit matrix is an involution modulo m.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-modular-linear-system-matrix/run.py" --input <json>`

## Input schema

- `mode = "matrix_product_mod"`: `modulus`, `left`, `right`
- `mode = "matrix_inverse_mod"`: `modulus`, `matrix`
- `mode = "solve_linear_system_mod"`: `modulus`, `coefficients`, `rhs`
- `mode = "matrix_involution_check"`: `modulus`, `matrix`

## Expected output

- Top-level fields include `status`, `mode`, `product`, `inverse`, `solutions`, `solution_count`, `has_unique_solution`, `claim`, `obligations_satisfied`, `witness`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_modular_matrix_payload`
- `invalid_modulus`
- `matrix_not_invertible_modulus`

## Benchmark-aligned example

Input:

```json
{"mode": "matrix_product_mod", "modulus": 5, "left": [[2, 1], [4, 3]], "right": [[4, 0], [2, 1]]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "matrix_product_mod", "product": [[0, 1], [2, 3]]}
```

## Failure handling

- Malformed matrices or incompatible dimensions are rejected.
- Singular matrices in inverse mode are rejected.
