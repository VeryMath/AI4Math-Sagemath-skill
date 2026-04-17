---
name: sage-pm1-index-cable-design
description: Compute maximal ±1 indices, best strides, and concrete cable-design mappings from Chapter 10.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - pm1-index
    - batch-v2
---

# Sage ±1 Index / Cable Design

## What this skill does

- Computes λ₀(m), the maximal ±1 index.
- Finds strides attaining that maximum.
- Builds one concrete cable-design mapping.

## When to use

- The prompt asks for a maximal ±1 index.
- The prompt asks for a stride or one concrete cable-design scheme.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-pm1-index-cable-design/run.py" --input <json>`

## Input schema

- `mode = "max_pm1_index"`: `modulus`
- `mode = "stride_pm1_index"`: `modulus`, `stride`
- `mode = "cable_design"`: `modulus`

## Expected output

- Top-level fields include `status`, `mode`, `modulus`, `max_pm1_index`, `best_strides`, `pm1_index`, `stride`, `mapping`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_pm1_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "max_pm1_index", "modulus": 100}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "max_pm1_index", "modulus": 100, "max_pm1_index": 20}
```

## Failure handling

- Non-positive moduli are rejected.
