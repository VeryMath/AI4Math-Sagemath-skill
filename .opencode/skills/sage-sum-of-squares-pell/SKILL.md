---
name: sage-sum-of-squares-pell
description: Solve small Pell-type tasks and bounded conic searches from the Diophantine chapter.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - pell
    - conic
    - batch-v2
---

# Sage Sum of Squares / Pell

## What this skill does

- Computes the minimal positive Pell solution x^2 - d y^2 = 1 when it exists.
- Searches bounded positive solutions to x^2 + d y^2 = z^2.

## When to use

- The prompt explicitly names a Pell equation.
- The prompt asks for bounded solution searches on conic Diophantine equations.

## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-sum-of-squares-pell/run.py" --input <json>`

## Input schema

- `mode = "pell_minimal"`: `d`
- `mode = "conic_search"`: `d`, `bound`

## Expected output

- Top-level fields include `status`, `mode`, `d`, `minimal_solution`, `bound`, `solutions`, `reason`

Canonical reject reasons:

- `invalid_pell_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "pell_minimal", "d": 2}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "pell_minimal", "d": 2, "minimal_solution": [3, 2]}
```

## Failure handling

- Square d or malformed inputs are rejected or return null minimal solutions.
