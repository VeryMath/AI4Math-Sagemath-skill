---
name: sage-quadratic-residue
description: Evaluate Legendre-symbol style residue checks and modular square-root tasks for odd primes. Use when the user asks about quadratic residues, Legendre symbols, or solving x^2 ≡ a (mod p).
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - quadratic-residue
    - pilot
---

# Sage Quadratic Residue

## What this skill does

- Computes Legendre symbols for odd primes.
- Computes Jacobi symbols for odd composite moduli.
- Determines whether a residue class is quadratic.
- Produces all square roots modulo an odd prime when they exist.

## When to use

- The prompt asks whether `a` is a quadratic residue mod `p`.
- The prompt asks for a Legendre symbol.
- The prompt asks to solve `x^2 ≡ a (mod p)` for prime `p`.

## Tool contract

Invoke:

`.venv/bin/python "$PWD/toolchains/adapters/sage-quadratic-residue/run.py" --input <json>`

## Input schema

- Required inputs: `mode`
- Additional required inputs:
  - `mode = "legendre"`: `a`, `prime`
  - `mode = "jacobi"`: `a`, `modulus`
  - `mode = "sqrt_mod_prime"`: `a`, `prime`
  - `mode = "residue_list"`: `modulus`

## Expected output

- Top-level output fields: `status`, `mode`, `is_residue`, `symbol`, `roots`, `residues`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_mode`
- `non_odd_prime`
- `invalid_modulus`

## Benchmark-aligned example

Input:

```json
{"mode": "legendre", "a": 7, "prime": 11}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "legendre", "symbol": -1, "is_residue": false}
```

## Failure handling

- Composite or even primes in prime-only modes: reject.
- Unsupported modes: reject.
