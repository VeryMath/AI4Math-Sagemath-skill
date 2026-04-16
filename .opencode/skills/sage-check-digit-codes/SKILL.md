---
name: sage-check-digit-codes
description: Compute and validate parity bits, ISBN check digits, and UPC check digits, with limited structured claim checks for textbook error-detection statements.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - check-digit
    - isbn
    - upc
    - batch-v6
---

# Sage Check Digit Codes

## What this skill does

- Computes parity bits for binary strings and checks whether received strings pass even parity.
- Computes, validates, and repairs ISBN-10 check digits.
- Computes and validates UPC check digits.
- Emits structured proof-checkable claim data for a few fixed textbook checksum statements.

## When to use

- The prompt asks for a parity bit, checksum digit, or whether a code is valid.
- The prompt asks for an ISBN missing digit or to repair a transposition error in an ISBN.
- The prompt asks for a UPC check digit or whether a UPC is valid.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-check-digit-codes/run.py" --input <json>`

## Input schema

- `mode = "parity_bit"`: `bitstring`
- `mode = "parity_error_check"`: either `bitstring` or `bitstrings`
- `mode = "isbn_check_digit"`: `prefix` with the first nine ISBN digits
- `mode = "isbn_validate"`: `code`
- `mode = "isbn_missing_digit"`: `code` containing one `?`
- `mode = "isbn_transposition_repair"`: `code`
- `mode = "upc_check_digit"`: `prefix` with the first eleven digits
- `mode = "upc_validate"`: `code`
- `mode = "claim_check"`: `variant` for a fixed textbook claim

## Expected output

- Top-level fields include `status`, `mode`, `parity_bit`, `completed_bitstring`, `results`, `check_digit`, `complete_code`, `is_valid`, `missing_digit`, `repaired_code`, `obligations_satisfied`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_check_digit_payload`
- `invalid_mode`

## Benchmark-aligned example

Natural-language routing cue:

- When the prompt explicitly asks whether `0-394-38049-5` is a valid ISBN or asks for a parity / UPC check digit, route here rather than to a generic modular-arithmetic skill.

Input:

```json
{"mode": "isbn_validate", "code": "0-394-38049-5"}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "isbn_validate", "code": "0394380495", "provided_check_digit": "5", "expected_check_digit": "5", "is_valid": true}
```

## Failure handling

- Malformed code lengths or malformed payloads are rejected.
- Unsupported claim variants are rejected instead of guessed.
