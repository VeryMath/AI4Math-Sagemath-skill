---
name: sage-pollard-rho-factorization
description: Run bounded Pollard rho searches, produce one nontrivial factor, compare seeds/polynomials, and return full prime factorizations for explicit small inputs.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - pollard-rho
    - factorization
    - batch-v6
---

# Sage Pollard rho Factorization

## What this skill does

- Finds one nontrivial factor of n by Pollard rho with an explicit seed and polynomial.
- Produces a bounded rho trace summary.
- Compares multiple seed/polynomial configurations for one n.
- Returns the full prime factorization of an explicit integer.

## When to use

- The prompt explicitly names Pollard rho.
- The prompt gives n, a seed x_0, and a generating polynomial f(x).
- The prompt asks to compare several rho starting choices on the same n.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-pollard-rho-factorization/run.py" --input <json>`

## Input schema

- `mode = "rho_single_factor"`: `n`, optional `seed`, optional `coefficients`
- `mode = "rho_full_factorization"`: `n`, optional `seed`, optional `coefficients`
- `mode = "rho_seed_comparison"`: `n`, `configurations` with `seed` and `coefficients`
- `mode = "rho_trace"`: `n`, optional `seed`, optional `coefficients`, optional `max_steps`

## Expected output

- Top-level fields include `status`, `mode`, `factor_found`, `factor`, `prime_factors`, `results`, `steps`, `trace_length`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_pollard_rho_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "rho_single_factor", "n": 8051, "seed": 2, "coefficients": [1, 0, 1]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "rho_single_factor", "n": 8051, "factor_found": true}
```

## Failure handling

- Malformed integer, seed, or polynomial payloads are rejected.
- The full-factorization mode falls back deterministically when the bounded rho search stalls.
