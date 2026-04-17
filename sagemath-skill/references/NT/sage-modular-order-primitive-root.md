---
name: sage-modular-order-primitive-root
description: Compute multiplicative orders and search for primitive roots modulo n. Use when the user asks for ord_n(a), primitive roots, or generic generator checks in modular arithmetic, not explicit index-table arithmetic.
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

## Do not use

- Do not use this skill when the prompt explicitly mentions an index table, 指数表, 指数系, or Chapter 9.4 index arithmetic; use `sage-index-arithmetic-discrete-log`.
- Do not use this skill when the task is framed as “use a declared primitive-root base / index table to solve a congruence”; that also belongs to `sage-index-arithmetic-discrete-log`.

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
  - `mode = "order_product_lcm_claim"`: none
  - `mode = "order_product_coprime_claim"`: none
  - `mode = "order_power_division_claim"`: none
  - `mode = "full_order_implies_prime_claim"`: none
  - `mode = "primitive_root_criterion_prime_claim"`: none

## Expected output

- Top-level output fields: `status`, `mode`, `order`, `has_primitive_root`, `primitive_root`, `diagnostics`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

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
