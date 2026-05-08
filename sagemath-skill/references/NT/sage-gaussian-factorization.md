---
name: sage-gaussian-factorization
description: Check Gaussian primality, report associates, and factor small Gaussian integers.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - gaussian-factorization
    - batch-v2
---

# Sage Gaussian Factorization

## What this skill does

- Checks whether a Gaussian integer is Gaussian prime.
- Returns its associates and norm.
- Factors small Gaussian integers into deterministic Gaussian-prime factors.

## When to use

- The prompt asks whether α is a Gaussian prime.
- The prompt asks for a Gaussian factorization.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-gaussian-factorization/run.py" --input <json>`

## Input schema

- `mode = "prime_test"` or `"factorize"`, with `alpha` as `[a, b]`

## Expected output

- Top-level fields include `status`, `mode`, `alpha`, `norm`, `is_gaussian_prime`, `associates`, `factors`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_gaussian_factorization_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "prime_test", "alpha": [2, -1]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "prime_test", "alpha": [2, -1], "norm": 5, "is_gaussian_prime": true}
```

## Failure handling

- Malformed Gaussian-factorization payloads are rejected.
