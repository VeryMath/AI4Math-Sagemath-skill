---
name: sage-modular-order-primitive-root
description: Compute multiplicative orders and search for primitive roots modulo n. Use when the user asks for ord_n(a), primitive roots, or generator checks in modular arithmetic.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - primitive-root
    - pilot
---

# Sage Modular Order / Primitive Root

## What this skill does

- Computes the multiplicative order of a unit modulo `n`.
- Finds the smallest primitive root when one exists.
- Lists all primitive roots and their product when the prompt is exhaustive rather than existential.
- Checks primitive-root certificates and solves small discrete-log / power-membership queries.
- Explicitly reports when a modulus has no primitive roots.

## When to use

- The prompt asks for `ord_n(a)`.
- The prompt asks whether an integer is a primitive root.
- The prompt asks to find one primitive root modulo `n`.

## Tool contract

Invoke:

`.venv/bin/python "$PWD/toolchains/adapters/sage-modular-order-primitive-root/run.py" --input <json>`

## Input schema

- Required inputs: `mode`, `modulus`
- Additional required inputs:
  - `mode = "order"`: `element`
  - `mode = "primitive_root"`: none
  - `mode = "primitive_root_certificate"`: `element`
  - `mode = "primitive_root_absence"`: none
  - `mode = "all_primitive_roots"`: none
  - `mode = "product_of_primitive_roots"`: none
  - `mode = "discrete_log"`: `base`, `target`
  - `mode = "is_power_solution"`: `base`, `target`
  - `mode = "good_multiplier"`: none

## Expected output

- Top-level output fields: `status`, `mode`, `order`, `has_primitive_root`, `primitive_root`, `diagnostics`, `reason`

Canonical reject reasons:

- `invalid_mode`
- `not_a_unit`
- `invalid_modulus`
- `discrete_log_not_found`
- `primitive_root_absent`

## Benchmark-aligned example

Input:

```json
{"mode": "primitive_root", "modulus": 14}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "primitive_root", "has_primitive_root": true, "primitive_root": 3, "order": 6}
```

## Failure handling

- Unsupported modes: reject.
- `order` mode with non-unit input: reject.
