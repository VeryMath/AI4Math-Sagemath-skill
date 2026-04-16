---
name: sage-pythagorean-triples
description: Generate primitive or full Pythagorean triples up to a bound and answer simple membership questions.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - pythagorean
    - batch-v2
---

# Sage Pythagorean Triples

## What this skill does

- Generates primitive triples up to z ≤ B.
- Generates all triples up to z ≤ B.
- Answers whether a number can appear in a triple.

## When to use

- The prompt asks to list triples under a bound.
- The prompt asks whether an integer belongs to some Pythagorean triple.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-pythagorean-triples/run.py" --input <json>`

## Input schema

- `mode = "triples_up_to"`: `bound`, optional `primitive_only`
- `mode = "part_of_triple"`: `n`

## Expected output

- Top-level fields include `status`, `mode`, `bound`, `primitive_only`, `triples`, `n`, `is_part`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_pythagorean_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "triples_up_to", "bound": 40, "primitive_only": true}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "triples_up_to"}
```

## Failure handling

- Malformed bounds or unsupported modes are rejected.
