---
name: sage-continued-fraction
description: Expand rationals into simple continued fractions and list convergents. Use when the user asks for continued-fraction expansions, convergents, or best rational approximations from a bounded denominator.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - continued-fraction
    - pilot
---

# Sage Continued Fraction

## What this skill does

- Expands rational numbers into canonical simple continued fractions.
- Lists convergents in order.
- Can also emit the first convergents of `e` for later phase extensions.

## When to use

- The prompt asks for a simple continued fraction.
- The prompt asks for convergents or bounded-denominator approximations.
- The prompt works with rational inputs from Chapter 12 style exercises.

## Tool contract

Invoke:

`.venv/bin/python "$PWD/toolchains/adapters/sage-continued-fraction/run.py" --input <json>`

## Input schema

- Required inputs: `mode`
- Additional required inputs:
  - `mode = "rational"`: `numerator`, `denominator`
  - `mode = "e_convergents"`: `term_count`
- Optional inputs: `max_denominator`

## Expected output

- Top-level output fields: `status`, `mode`, `partial_quotients`, `convergents`, `best_approximation`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_mode`
- `invalid_rational`
- `invalid_term_count`

## Benchmark-aligned example

Input:

```json
{"mode": "rational", "numerator": 22, "denominator": 7}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "rational", "partial_quotients": [3, 7], "convergents": [[3, 1], [22, 7]]}
```

## Failure handling

- Zero denominator: reject.
- Non-positive `term_count` in `e_convergents`: reject.
