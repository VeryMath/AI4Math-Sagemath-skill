---
name: sage-radix-expansion-rational
description: Convert rational numbers to radix expansions, recover fractions from repeating expansions, and characterize finite expansions.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - radix-expansion
    - batch-v2
---

# Sage Radix Expansion / Rational

## What this skill does

- Computes finite or repeating radix expansions of rationals.
- Recovers reduced fractions from repeating expansions.
- Returns prime-factor conditions for finite expansions.

## When to use

- The prompt asks for a base-b expansion of a fraction.
- The prompt gives a repeating expansion and asks for the fraction.
- The prompt asks when an expansion is finite.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-radix-expansion-rational/run.py" --input <json>`

## Input schema

- `mode = "fraction_to_expansion"`: `numerator`, `denominator`, `base`
- `mode = "expansion_to_fraction"`: `integer_part`, `nonrepeating`, `repeating`, `base`
- `mode = "finite_expansion_condition"`: `numerator`, `denominator`

## Expected output

- Top-level fields include `status`, `mode`, `integer_part`, `nonrepeating`, `repeating`, `is_terminating`, `fraction`, `required_prime_factors`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_radix_expansion_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "fraction_to_expansion", "numerator": 12, "denominator": 13, "base": 10}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "fraction_to_expansion", "integer_part": "0", "repeating": "923076", "is_terminating": false}
```

## Failure handling

- Zero denominators or malformed expansions are rejected.
