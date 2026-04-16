---
name: sage-modular-power-euler-fermat
description: Compute modular powers and radix-last-digit style residues for Euler-Fermat exercises.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - modular-power
    - batch-v1
---

# Sage Modular Power / Euler-Fermat

## What this skill does

- Computes `base^exponent mod modulus` exactly.
- Handles radix-last-digit questions by reducing to a modulus calculation.
- Returns deterministic residues for large exponents.

## When to use

- The prompt asks for a modular residue of a large power.
- The prompt asks for the last digit in base 10 or base 16.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-modular-power-euler-fermat/run.py" --input <json>`

## Input schema

- Required inputs: `mode`, `base`, `exponent`
- `mode = "pow_residue"`: `modulus`
- `mode = "radix_last_digit"`: `radix`

## Expected output

- Top-level output fields: `status`, `mode`, `residue`, `modulus`, `radix`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_mode`
- `invalid_modulus`
- `invalid_radix`

## Benchmark-aligned example

Input:

```json
{"mode": "pow_residue", "base": 3, "exponent": 100000, "modulus": 35}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "pow_residue", "residue": 11, "modulus": 35}
```

## Failure handling

- Non-positive moduli or radices: reject.
- Non-integer exponents: reject.
