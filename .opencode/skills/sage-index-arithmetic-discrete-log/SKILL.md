---
name: sage-index-arithmetic-discrete-log
description: Build explicit index tables and solve Chapter 9.4 index-arithmetic congruences using a declared primitive-root base, rather than generic order or primitive-root queries.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - index-arithmetic
    - discrete-log
    - batch-v3
---

# Sage Index Arithmetic / Discrete Log

## What this skill does

- Builds the index table of nonzero residues with respect to a base.
- Solves discrete-log equations of the form b^x ≡ c (mod m).
- Solves ax^k ≡ c (mod m) and related exact residue-admission problems by index arithmetic or exhaustive verification.

## When to use

- The prompt explicitly mentions an index table, index system, or arithmetic of indices.
- The prompt asks to solve b^x ≡ c (mod m) with a chosen primitive-root base.
- The prompt asks which coefficients make ax^k ≡ c (mod m) solvable.

## Do not use

- Do not use this family for generic order / primitive-root queries that do not mention an index table or index arithmetic; those belong to `sage-modular-order-primitive-root`.
- Do not use this family when the prompt asks for ord_n(a), whether an element is a primitive root, or to list primitive roots.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-index-arithmetic-discrete-log/run.py" --input <json>`

## Input schema

- `mode = "build_index_table"`: `modulus`, `base`
- `mode = "discrete_log"`: `modulus`, `base`, `target`
- `mode = "solve_by_index"`: `modulus`, `a`, `k`, `c`
- `mode = "power_residue_by_index"`: `modulus`, `a`, `k`, `rhs`
- `mode = "quartic_minus_one_prime_claim"`: `modulus` accepted but ignored for the fixed Chapter 9.4 theorem claim
- `mode = "ind_negative_one_prime_claim"`: `modulus` accepted but ignored
- `mode = "cubic_residue_prime_claim"`: `modulus` accepted but ignored
- `mode = "odd_power_residue_mod_2e_claim"`: `modulus` accepted but ignored
- `mode = "even_power_residue_mod_2e_claim"`: `modulus` accepted but ignored
- `mode = "kth_residue_count_mod_2e_claim"`: `modulus` accepted but ignored
- `mode = "minus_one_power_solution_count_prime_claim"`: `modulus` accepted but ignored

## Expected output

- Top-level fields include `status`, `mode`, `table`, `exponent`, `solutions`, `admissible_values`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_index_payload`
- `invalid_modulus`
- `invalid_mode`
- `discrete_log_not_found`

## Benchmark-aligned example

Natural-language routing cue:

- 利用模 23 对原根 5 的指数表，把 `3^x ≡ 2 (mod 23)` 化成指数算术并返回 `mode = "discrete_log"`, `modulus = 23`, `base = 3`, `target = 2`, `exponent`；不要改成原根或阶查询。

Input:

```json
{"mode": "discrete_log", "modulus": 23, "base": 3, "target": 2}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "discrete_log", "modulus": 23, "base": 3, "target": 2, "exponent": 7}
```

## Failure handling

- Non-unit bases or malformed payloads are rejected.
- When a target is outside the generated subgroup, the adapter rejects deterministically.
