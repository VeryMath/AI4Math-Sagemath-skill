---
name: sage-factorial-residue-wilson-fermat
description: Compute residues of factorial products and Wilson-style products modulo an integer.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - factorial
    - batch-v2
---

# Sage Factorial Residue / Wilson-Fermat

## What this skill does

- Evaluates products containing factorial terms modulo m.
- Handles textbook residue questions driven by Wilson/Fermat techniques.

## When to use

- The prompt asks for n! mod m.
- The prompt asks for a product residue modulo m involving factorials or integer factors.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-factorial-residue-wilson-fermat/run.py" --input <json>`

## Input schema

- Required inputs: `mode = "factorial_residue"`, `modulus`, `terms` where each term has `kind` and `value`

## Expected output

- Top-level fields include `status`, `mode`, `modulus`, `residue`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_factorial_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "factorial_residue", "modulus": 19, "terms": [{"kind": "factorial", "value": 16}]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "factorial_residue", "modulus": 19, "residue": 9}
```

## Failure handling

- Malformed term lists or invalid moduli are rejected.
