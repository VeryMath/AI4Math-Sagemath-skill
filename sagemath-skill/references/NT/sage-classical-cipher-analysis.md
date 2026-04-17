---
name: sage-classical-cipher-analysis
description: Encrypt, decrypt, crack, and recover keys for the book's classical ciphers, including Hill, Vernam, and autokey variants.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - crypto
    - classical-cipher
    - batch-v2
---

# Sage Classical Cipher Analysis

## What this skill does

- Encrypts and decrypts Caesar, affine, Vigenere, Vernam, autokey, and Hill ciphers.
- Cracks Caesar and affine ciphertexts by scoring English plausibility.
- Recovers Hill keys from matched plaintext/ciphertext blocks and counts fixed digraphs.

## When to use

- The prompt explicitly names a classical cipher family or gives a small linear key matrix.
- The prompt asks for a letter-frequency table or a Hill key-recovery computation.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-classical-cipher-analysis/run.py" --input <json>`

## Input schema

- Modes include Caesar / affine / Vigenere, plus `vernam_encrypt`, `vernam_decrypt`, `autokey_encrypt`, `autokey_decrypt`, `hill_encrypt`, `hill_decrypt`, `hill_key_recovery`, `hill_fixed_points`.

## Expected output

- Top-level fields include `status`, `mode`, `plaintext`, `ciphertext`, `profile`, `shift`, `a`, `b`, `key`, `matrix`, `score`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_classical_cipher_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "caesar_decrypt", "ciphertext": "WKLVLVKRZZHGHFLSKHU", "shift": 3}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "caesar_decrypt", "plaintext": "THISISHOWWEDECIPHER"}
```

## Failure handling

- Malformed keys or unsupported modes are rejected.
