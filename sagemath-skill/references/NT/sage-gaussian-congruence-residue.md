---
name: sage-gaussian-congruence-residue
description: Solve Gaussian-integer inverse, linear-congruence, and CRT tasks, and emit structured witnesses for the corresponding existence claims.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - gaussian-congruence
    - chapter-14
    - batch-v4
---

# Sage Gaussian Congruence / Residue

## What this skill does

- Finds one inverse of α modulo μ in Z[i].
- Solves explicit Gaussian linear congruences.
- Solves or refutes explicit Gaussian CRT systems.
- Emits structured witnesses for inverse-existence and Gaussian CRT statements.

## When to use

- The prompt asks for an inverse modulo a Gaussian integer.
- The prompt asks to solve a Gaussian linear congruence or a Gaussian congruence system.
- The prompt asks for the Gaussian-integer analogue of inverse existence or the Chinese remainder theorem.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-gaussian-congruence-residue/run.py" --input <json>`

## Input schema

- `mode = "inverse_definition_existence"`, `"linear_congruence_solvable_claim"`, or `"crt_statement_claim"` use no extra numeric payload.
- `mode = "inverse"`: `alpha`, `modulus`
- `mode = "solve_linear_congruence"`: `alpha`, `beta`, `modulus`
- `mode = "crt_system"`: `congruences` with Gaussian `residue` / `modulus` pairs

## Expected output

- Top-level fields include `status`, `mode`, `inverse`, `solution`, `checks`, `obligations_satisfied`, `counterexample_found`, `witness`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_gaussian_congruence_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "inverse", "alpha": [1, 2], "modulus": [2, 3]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "inverse", "has_inverse": true, "inverse": [0, -2]}
```

## Failure handling

- Malformed Gaussian-congruence payloads are rejected.
- Exact modes return `has_solution = false` instead of failing when the system is inconsistent.
