---
name: sage-hash-probing-addressing
description: Emit explicit probe sequences, assign addresses under linear or double-hash probing, and detect whether a probing step reaches all addresses.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - hash
    - probing
    - batch-v6
---

# Sage Hash Probing / Addressing

## What this skill does

- Lists finite probe sequences for an explicit key and probing rule.
- Assigns addresses to explicit keys under linear or double-hash probing.
- Detects whether a probing rule cycles through every address.

## When to use

- The prompt gives an explicit hash function h(k) and an explicit probing rule h_j(k).
- The prompt asks for explicit address assignment of a finite key list.
- The prompt asks whether a fixed probing step visits all addresses.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-hash-probing-addressing/run.py" --input <json>`

## Input schema

- `mode = "probe_sequence"`: `key`, `modulus`, `scheme`, optional `limit`
- `mode = "insert_keys"` or `"address_assignment"`: `keys`, `modulus`, `scheme`, optional `occupied`
- `mode = "cycle_detection"`: `modulus`, `scheme`, and either `key` or `home`

## Expected output

- Top-level fields include `status`, `mode`, `sequence`, `assignments`, `step`, `cycle_length`, `visits_all`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_hash_probing_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "probe_sequence", "key": 42, "modulus": 19, "scheme": {"type": "linear"}, "limit": 5}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "probe_sequence", "key": 42, "modulus": 19, "home": 4, "step": 1, "sequence": [4, 5, 6, 7, 8], "cycle_length": 5, "visits_all": false}
```

## Failure handling

- Malformed probing schemes or missing modulus/key fields are rejected.
- Open-ended hash-function design prompts are intentionally unsupported.
