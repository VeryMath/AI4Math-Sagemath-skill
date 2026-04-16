---
name: sage-congruence-predicate-arithmetic
description: Evaluate pairwise congruence predicates and derive all moduli for a given congruence relation.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - congruence
    - batch-v2
---

# Sage Congruence Predicate / Arithmetic

## What this skill does

- Checks whether integer pairs are congruent modulo m.
- Computes every modulus m satisfying a ≡ b (mod m).

## When to use

- The prompt asks whether numbers are congruent modulo m.
- The prompt asks for all moduli making a congruence true.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-congruence-predicate-arithmetic/run.py" --input <json>`

## Input schema

- `mode = "pairwise_congruence"`: `modulus`, `pairs`
- `mode = "moduli_for_congruence"`: `a`, `b`

## Expected output

- Top-level fields include `status`, `mode`, `results`, `moduli`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_congruence_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "pairwise_congruence", "modulus": 7, "pairs": [[1, 15], [0, 42], [2, 99]]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "pairwise_congruence"}
```

## Failure handling

- Non-positive moduli or malformed pair lists are rejected.
