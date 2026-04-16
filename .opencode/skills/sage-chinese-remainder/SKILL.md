---
name: sage-chinese-remainder
description: Solve compatible or incompatible systems of linear congruences with possibly non-coprime moduli. Use when the user mentions Chinese remainder theorem, simultaneous congruences, or mixed-modulus systems.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - crt
    - pilot
---

# Sage Chinese Remainder

## What this skill does

- Solves finite systems of congruences.
- Distinguishes compatible systems from inconsistent systems.
- Returns the canonical solution and combined modulus when a solution exists.

## When to use

- The prompt references the Chinese remainder theorem.
- The task contains two or more congruences with one unknown.
- The moduli may or may not be pairwise coprime.

## Tool contract

Invoke:

`.venv/bin/python "$PWD/toolchains/adapters/sage-chinese-remainder/run.py" --input <json>`

## Input schema

- Required inputs: `congruences`
- Optional inputs: `none`

## Expected output

- Top-level output fields: `status`, `has_solution`, `solution`, `modulus`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_system`
- `invalid_modulus`

## Benchmark-aligned example

Input:

```json
{"congruences": [{"residue": 4, "modulus": 6}, {"residue": 13, "modulus": 15}]}
```

Expected benchmark surface:

```json
{"status": "ok", "has_solution": true, "solution": 28, "modulus": 30}
```

## Failure handling

- Empty systems: reject.
- Non-positive moduli: reject.
