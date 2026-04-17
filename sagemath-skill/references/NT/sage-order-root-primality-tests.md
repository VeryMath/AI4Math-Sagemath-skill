---
name: sage-order-root-primality-tests
description: Build machine-checkable Lucas, Pocklington, and Proth primality certificates from the chapter on orders and primitive roots.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - primality-test
    - chapter-9
    - batch-v4
---

# Sage Order / Root Primality Tests

## What this skill does

- Searches for a base witnessing Lucas-type primality certificates.
- Checks Pocklington certificates from a partial factorization F of n-1.
- Checks Proth-style certificates for numbers k*2^m + 1.

## When to use

- The prompt explicitly names Lucas, Pocklington, or Proth/庞特 primality tests.
- The prompt asks to prove a specific integer is prime by checking modular residues.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-order-root-primality-tests/run.py" --input <json>`

## Input schema

- `mode = "lucas_primality"`: `n` and optional `base`
- `mode = "pocklington_primality"`: `n`, `F`, and optional `base`
- `mode = "proth_primality"`: `n` and optional `base`

## Expected output

- Top-level fields include `status`, `mode`, `n`, `base`, `checks`, `obligations_satisfied`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_primality_test_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "pocklington_primality", "n": 7057, "F": 144}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "pocklington_primality", "n": 7057, "base": 5, "obligations_satisfied": true}
```

## Failure handling

- Malformed primality-test payloads are rejected.
- If a preferred base fails, the adapter searches a small deterministic base window.
