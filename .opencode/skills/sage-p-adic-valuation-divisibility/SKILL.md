---
name: sage-p-adic-valuation-divisibility
description: Compute maximal prime-power divisibility and exact divisibility checks over lists of integers.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - valuation
    - batch-v2
---

# Sage p-adic Valuation / Divisibility

## What this skill does

- Computes v_p(n) for multiple integers.
- Checks divisibility by a fixed divisor over a list.

## When to use

- The prompt asks for the largest power of p dividing n.
- The prompt asks which items in a list are divisible by a given divisor.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-p-adic-valuation-divisibility/run.py" --input <json>`

## Input schema

- `mode = "valuation"`: `prime`, `values`
- `mode = "divisibility_check"`: `divisor`, `values`

## Expected output

- Top-level fields include `status`, `mode`, `valuations`, `results`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_valuation_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "valuation", "prime": 2, "values": [201984]}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "valuation", "valuations": [{"value": 201984, "valuation": 8}]}
```

## Failure handling

- Non-prime bases and malformed value lists are rejected.
