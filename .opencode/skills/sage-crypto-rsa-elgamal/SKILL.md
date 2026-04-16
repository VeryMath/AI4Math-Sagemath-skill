---
name: sage-crypto-rsa-elgamal
description: Run exact RSA / Rabin / ElGamal arithmetic and emit structured witnesses for the book's machine-checkable RSA attack narratives.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - crypto
    - rsa
    - elgamal
    - batch-v1
---

# Sage RSA / ElGamal

## What this skill does

- Encrypts and decrypts numeric RSA blocks.
- Encrypts textbook plaintext strings with RSA-style or Rabin-style block encodings.
- Encrypts and decrypts numeric ElGamal blocks.
- Returns structured proof-checkable witnesses for common RSA security narratives.

## When to use

- The prompt asks for RSA numeric encryption or decryption.
- The prompt asks for a Rabin text-encryption computation with an explicit modulus and offset.
- The prompt asks for ElGamal block encryption or decryption with explicit parameters.
- The prompt states a standard RSA attack pattern and wants a structured witness instead of prose.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-crypto-rsa-elgamal/run.py" --input <json>`

## Input schema

- Required inputs: `mode`
- `mode = "rsa_encrypt"`: `message`, `e`, `n`
- `mode = "rsa_decrypt"`: `ciphertext`, `d`, `n`
- `mode = "rsa_text_encrypt"` or `"rsa_text_decrypt"`: plaintext/ciphertext plus `(e, n)`
- `mode = "rabin_text_encrypt"`: `plaintext`, `offset`, `n`
- `mode = "elgamal_encrypt"`: `message`, `prime`, `generator`, `public_component`, `k`
- `mode = "elgamal_decrypt"`: `gamma`, `delta`, `prime`, `private_key`

## Expected output

- Top-level output fields: `status`, `mode`, `ciphertext`, `cipherpair`, `plaintext`, `diagnostics`, `reason`, and for proof-checkable modes `claim`, `obligations_satisfied`, `counterexample_found`, `witness`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_mode`
- `invalid_crypto_payload`
- `non_invertible_shared_secret`

## Benchmark-aligned example

Input:

```json
{"mode": "rsa_encrypt", "message": 12, "e": 3, "n": 55}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "rsa_encrypt", "ciphertext": 23}
```

## Failure handling

- Malformed RSA or ElGamal payloads: reject.
- Non-invertible ElGamal shared secrets: reject.
