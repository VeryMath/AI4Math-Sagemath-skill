---
name: sage-fibonacci-lucas-recurrence
description: Compute Fibonacci and Lucas values, list finite prefixes, evaluate finite recurrence sums, and check a small set of textbook identities.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - fibonacci
    - lucas
    - batch-v6
---

# Sage Fibonacci / Lucas Recurrence

## What this skill does

- Computes specific Fibonacci or Lucas values.
- Lists the first k Fibonacci or Lucas numbers or values at explicit indices.
- Evaluates finite odd/even/prefix sums for the standard recurrences.
- Checks a limited set of explicit textbook identities in machine-readable form.

## When to use

- The prompt asks for concrete Fibonacci or Lucas numbers.
- The prompt asks for the first several Fibonacci or Lucas numbers.
- The prompt asks to verify one of the book's standard sum or relation identities.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-fibonacci-lucas-recurrence/run.py" --input <json>`

## Input schema

- `mode = "fibonacci_value"`: `n`
- `mode = "fibonacci_list"`: either `count` or `indices`
- `mode = "lucas_value"`: `n`
- `mode = "lucas_list"`: either `count` or `indices`
- `mode = "recurrence_sum"`: `sequence`, `variant`, `n`
- `mode = "identity_check"`: `variant`

## Expected output

- Top-level fields include `status`, `mode`, `value`, `values`, `sequence`, `sum_value`, `closed_form_value`, `obligations_satisfied`, `checks`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_fibonacci_lucas_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "fibonacci_list", "indices": [10, 13, 15]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "fibonacci_list", "indices": [10, 13, 15], "values": [{"n": 10, "value": 55}, {"n": 13, "value": 233}, {"n": 15, "value": 610}]}
```

## Failure handling

- Malformed indices or unsupported identity variants are rejected.
- Open-ended generating-function or research prompts are intentionally out of scope.
