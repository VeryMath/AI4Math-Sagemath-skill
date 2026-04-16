---
name: sage-quadratic-congruence-polynomial
description: Solve explicit quadratic congruences `a x^2 + b x + c ≡ 0 (mod m)` by exhaustive modular checking when the task only needs the solution set, not a generic polynomial-root API or root-count contract.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - quadratic-congruence
    - batch-v2
---

# Sage Quadratic Congruence / Polynomial

## What this skill does

- Solves a x^2 + b x + c ≡ 0 (mod m) by direct modular search.
- Returns all incongruent residue-class solutions.
- Calls the dedicated quadratic adapter with scalar inputs `a`, `b`, `c`, `modulus`.

## When to use

- The prompt asks for all solutions of a quadratic congruence.
- The modulus is explicit and small enough for direct residue search.
- The task is naturally parameterized by scalar coefficients `a`, `b`, `c` rather than a generic coefficient list.

## Do not use

- Do not use when the caller asks for a generic polynomial-root surface with `mode="roots_mod"`, `root_count`, and `roots`.
- Do not use when the prompt is framed as "列出多项式在模 n 下的全部根并统计根的个数"; that belongs to `sage-polynomial-roots-mod-n`.
- Do not answer from mental arithmetic; invoke the adapter and reuse its `solutions` field.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-quadratic-congruence-polynomial/run.py" --input <json>`

## Input schema

- Required inputs: `a`, `b`, `c`, `modulus`

## Expected output

- Top-level fields include `status`, `a`, `b`, `c`, `modulus`, `solutions`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_quadratic_congruence_payload`
- `invalid_modulus`

## Benchmark-aligned example

Natural-language routing cue:

- "求解同余方程 x^2 + x + 1 ≡ 0 (mod 7) 的所有解" should route here, because the caller wants the direct quadratic-congruence solution set rather than the generic `roots_mod` / `root_count` surface.

Input:

```json
{"a": 1, "b": 1, "c": 1, "modulus": 7}
```

Expected benchmark surface:

```json
{"status": "ok", "modulus": 7, "solutions": [2, 4]}
```

## Failure handling

- Non-positive moduli or malformed coefficients are rejected.
