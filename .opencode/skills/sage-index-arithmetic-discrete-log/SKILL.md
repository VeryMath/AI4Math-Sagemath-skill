---
name: sage-index-arithmetic-discrete-log
description: Build index tables and solve textbook index-arithmetic congruences using a declared primitive-root base.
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

## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-index-arithmetic-discrete-log/run.py" --input <json>`

## Input schema

- `mode = "build_index_table"`: `modulus`, `base`
- `mode = "discrete_log"`: `modulus`, `base`, `target`
- `mode = "solve_by_index"`: `modulus`, `a`, `k`, `c`
- `mode = "power_residue_by_index"`: `modulus`, `a`, `k`, `rhs`

## Expected output

- Top-level fields include `status`, `mode`, `table`, `exponent`, `solutions`, `admissible_values`, `reason`

Canonical reject reasons:

- `invalid_index_payload`
- `invalid_modulus`
- `invalid_mode`
- `discrete_log_not_found`

## Benchmark-aligned example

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
