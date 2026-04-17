---
name: sage-prime-search-and-count
description: Count primes, search explicit intervals, find twin-prime pairs, and verify concrete prime arithmetic progressions from the distribution chapter.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - prime-search
    - batch-v3
---

# Sage Prime Search / Count

## What this skill does

- Counts primes up to n and lists primes in explicit intervals.
- Finds twin-prime pairs below a bound or the first twin-prime pair after a threshold.
- Verifies explicit prime arithmetic progressions and Goldbach-style search tasks.

## When to use

- The prompt asks for the smallest prime in an interval or between two explicit bounds.
- The prompt asks for twin-prime pairs, prime counts, or Goldbach partitions.
- The prompt gives a fixed arithmetic progression and asks whether every term is prime.
- Do not use this family for fixed-offset prime tuple searches like p, p+2, p+6 or p, p+4, p+6; those belong to sage-prime-pattern-search.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-prime-search-and-count/run.py" --input <json>`

## Input schema

- Modes include `prime_count`, `smallest_prime_between`, `goldbach_pair`, `goldbach_three_primes`, `goldbach_count`, `goldbach_verify_up_to`
- `mode = "twin_primes_below"`: `limit`
- `mode = "first_twin_prime_after"`: `start_after`
- `mode = "verify_prime_progression"`: `start`, `difference`, `length`

## Expected output

- Top-level fields include `status`, `mode`, `prime_count`, `primes`, `pair`, `twins`, `progression`, `all_prime`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_prime_search_payload`
- `goldbach_pair_not_found`
- `goldbach_triple_not_found`
- `prime_ap_not_found`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "smallest_prime_between", "lower": 19, "upper": 38}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "smallest_prime_between", "smallest_prime": 23, "primes": [23, 29, 31, 37]}
```

## Failure handling

- Malformed interval, twin-prime-pair, or progression payloads are rejected.
- Search modes return deterministic failures when no object exists.
- Fixed-offset tuple prompts should be routed to sage-prime-pattern-search instead of this family.
