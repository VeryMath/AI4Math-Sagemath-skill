---
name: sage-sum-of-squares-classification
description: Classify and construct representations of integers as sums of two, three, or four squares.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - sum-of-squares
    - batch-v3
---

# Sage Sum of Squares Classification

## What this skill does

- Constructs one representation as a sum of two squares when it exists.
- Tests whether an integer is a sum of two squares.
- Constructs one representation as a sum of three or four squares.
- Counts unordered nonnegative two-square representations.

## When to use

- The prompt asks to write an integer as a sum of two, three, or four squares.
- The prompt asks whether an integer can be written as a sum of two squares.
- The prompt asks for the number of two-square representations.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-sum-of-squares-classification/run.py" --input <json>`

## Input schema

- Required inputs: `mode`, `n`
- `mode = "two_square_representation"`: construct one representation when possible
- `mode = "two_square_test"`: decide whether a representation exists
- `mode = "two_square_count"`: count unordered nonnegative representations
- `mode = "three_square_representation"` or `"four_square_representation"`: construct one representation

## Expected output

- Top-level fields include `status`, `mode`, `n`, `has_representation`, `representation`, `representation_count`, `representations`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_sum_of_squares_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "two_square_representation", "n": 90}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "two_square_representation", "n": 90, "has_representation": true, "representation": [9, 3]}
```

## Failure handling

- Negative integers or malformed payloads are rejected.
