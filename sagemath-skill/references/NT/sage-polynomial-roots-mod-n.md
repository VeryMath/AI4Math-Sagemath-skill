---
name: sage-polynomial-roots-mod-n
description: List polynomial roots modulo n and count them, including quadratic polynomials when the contract expects `mode="roots_mod"`, `root_count`, and `roots`; also evaluate Lagrange interpolation values and threshold-secret-sharing shadows.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - polynomial
    - lagrange
    - secret-sharing
    - batch-v5
---

# Sage Polynomial Roots mod n

## What this skill does

- Lists all incongruent roots of an explicit integer polynomial modulo n.
- Evaluates a polynomial value by Lagrange interpolation modulo a prime.
- Builds or reconstructs threshold-secret-sharing shadows.
- Emits structured witnesses for the finite polynomial-root claims used in Chapter 9.
- Calls the adapter and returns its structured `roots_mod` surface instead of improvising a quadratic-congruence answer.

## When to use

- The prompt asks for the roots or root count of a specific polynomial modulo n.
- The polynomial happens to be quadratic, but the caller still wants the generic polynomial-root surface `mode="roots_mod"` plus `root_count` and `roots`.
- The prompt asks to recover `f(x)` or `f(0)` from interpolation data modulo a prime.
- The prompt asks to compute or reconstruct secret-sharing shadows from an explicit polynomial.

## Do not use

- Do not hand off to `sage-quadratic-congruence-polynomial` when the request is framed as a polynomial-root problem or explicitly asks for the number of roots.
- Do not use for plain quadratic-congruence prompts of the form "求解同余方程 ... 的所有解" when the caller does not ask for `root_count`, `roots`, or `roots_mod`.
- Do not answer from mental arithmetic; this skill is expected to invoke the adapter and reuse the adapter JSON fields.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-polynomial-roots-mod-n/run.py" --input <json>`

## Input schema

- `mode = "roots_mod"`: `coefficients`, `modulus`
- `mode = "lagrange_interpolation_value"`: `points`, `x`, `modulus`
- `mode = "threshold_secret_shares"`: `coefficients`, `modulus`, `x_values`
- `mode = "threshold_secret_recover"`: `points`, `modulus`
- Claim modes use only `mode`.

## Expected output

- Top-level fields include `status`, `mode`, `root_count`, `roots`, `value`, `shares`, `secret`, `obligations_satisfied`, `counterexample_found`, `witness`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_polynomial_roots_payload`
- `invalid_mode`

## Benchmark-aligned example

Natural-language routing cue:

- "把多项式 `f(x)=x^2+x+1` 在模 `7` 下的全部根列出来，并给出根的个数" should still route here, because the required surface is `roots_mod`, not the quadratic-congruence-only solver.

Input:

```json
{"mode": "roots_mod", "coefficients": [1, 1, 1], "modulus": 7}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "roots_mod", "modulus": 7, "root_count": 2, "roots": [2, 4]}
```

## Failure handling

- Malformed coefficient lists or non-invertible interpolation denominators are rejected.
