---
name: sage-base-conversion-radix-arithmetic
description: Convert integers across bases and perform small exact arithmetic inside a chosen radix.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - radix
    - batch-v2
---

# Sage Base Conversion / Radix Arithmetic

## What this skill does

- Converts numbers across bases 2..36.
- Performs exact add/subtract/multiply in a radix.
- Returns both radix and decimal surfaces.

## When to use

- The prompt asks to convert a numeral from one base to another.
- The prompt asks to compute an arithmetic expression in a fixed base.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-base-conversion-radix-arithmetic/run.py" --input <json>`

## Input schema

- `mode = "convert"`: `value`, `source_base`, `target_base`
- `mode = "batch_convert"`: `conversions`
- `mode = "arithmetic"`: `base`, `lhs`, `rhs`, `operator`

## Expected output

- Top-level fields include `status`, `mode`, `converted_value`, `decimal_value`, `conversions`, `result`, `decimal_result`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_radix_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "convert", "value": "1999", "source_base": 10, "target_base": 7}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "convert", "converted_value": "5554", "decimal_value": 1999}
```

## Failure handling

- Invalid digits for a base or unsupported operators are rejected.
