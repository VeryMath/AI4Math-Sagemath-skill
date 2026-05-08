---
name: sage-totient-factorization
description: Factor integers and compute Euler's totient function for Chapter 7 style tasks.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - totient
    - batch-v1
---

# Sage Totient / Factorization

## What this skill does

- Produces the prime factorization of a positive integer.
- Computes Euler's totient from that factorization.
- Returns factorization in a stable sorted format.

## When to use

- The prompt asks for a prime factorization and `φ(n)`.
- The task references Euler's totient function in a computational way.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-totient-factorization/run.py" --input <json>`

## Input schema

- Required inputs: `n`

## Expected output

- Top-level output fields: `status`, `factorization`, `phi`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_positive_integer`

## Benchmark-aligned example

Input:

```json
{"n": 1001}
```

Expected benchmark surface:

```json
{"status": "ok", "factorization": [[7, 1], [11, 1], [13, 1]], "phi": 720}
```

## Failure handling

- Non-positive integers: reject.
