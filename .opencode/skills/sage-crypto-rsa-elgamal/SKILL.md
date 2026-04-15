---
name: sage-crypto-rsa-elgamal
description: Run exact block-level RSA and ElGamal arithmetic for cryptography exercises.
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
- Encrypts and decrypts numeric ElGamal blocks.
- Returns exact arithmetic outputs in machine-checkable form.

## When to use

- The prompt asks for RSA numeric encryption or decryption.
- The prompt asks for ElGamal block encryption or decryption with explicit parameters.

## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-crypto-rsa-elgamal/run.py" --input <json>`

## Input schema

- Required inputs: `mode`
- `mode = "rsa_encrypt"`: `message`, `e`, `n`
- `mode = "rsa_decrypt"`: `ciphertext`, `d`, `n`
- `mode = "elgamal_encrypt"`: `message`, `prime`, `generator`, `public_component`, `k`
- `mode = "elgamal_decrypt"`: `gamma`, `delta`, `prime`, `private_key`

## Expected output

- Top-level output fields: `status`, `mode`, `ciphertext`, `cipherpair`, `plaintext`, `diagnostics`, `reason`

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
