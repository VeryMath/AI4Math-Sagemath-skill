#!/usr/bin/env python3
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.book_math import exponentiation_cipher_decrypt, exponentiation_cipher_encrypt
from toolchains.runtime.number_theory import elgamal_decrypt_numeric, elgamal_encrypt_numeric


def handle(payload, diagnostics):
    mode = payload.get("mode")
    diagnostics = {**diagnostics, "engine": "python-reference", "declared_runtime": "sage_contract"}
    if mode == "rsa_encrypt":
        try:
            message = int(payload["message"])
            e = int(payload["e"])
            modulus = int(payload["n"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, ciphertext=pow(message, e, modulus), cipherpair=None, plaintext=None, diagnostics=diagnostics)
    if mode == "rsa_decrypt":
        try:
            ciphertext = int(payload["ciphertext"])
            d = int(payload["d"])
            modulus = int(payload["n"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, ciphertext=None, cipherpair=None, plaintext=pow(ciphertext, d, modulus), diagnostics=diagnostics)
    if mode == "rsa_factor_from_phi":
        try:
            modulus = int(payload["n"])
            phi = int(payload["phi"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        trace = modulus - phi + 1
        discriminant = trace * trace - 4 * modulus
        if discriminant < 0:
            return reject_result("invalid_rsa_factor_payload", diagnostics=diagnostics)
        root = math.isqrt(discriminant)
        if root * root != discriminant:
            return reject_result("invalid_rsa_factor_payload", diagnostics=diagnostics)
        p = (trace - root) // 2
        q = (trace + root) // 2
        return ok_result(mode=mode, n=modulus, phi=phi, factors=sorted([p, q]), diagnostics=diagnostics)
    if mode == "rsa_sign":
        try:
            message = int(payload["message"])
            d = int(payload["d"])
            modulus = int(payload["n"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, message=message, signature=pow(message, d, modulus), diagnostics=diagnostics)
    if mode == "rsa_verify":
        try:
            signature = int(payload["signature"])
            e = int(payload["e"])
            modulus = int(payload["n"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, signature=signature, recovered_message=pow(signature, e, modulus), diagnostics=diagnostics)
    if mode == "elgamal_encrypt":
        try:
            message = int(payload["message"])
            prime = int(payload["prime"])
            generator = int(payload["generator"])
            public_component = int(payload["public_component"])
            k = int(payload["k"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(
            mode=mode,
            ciphertext=None,
            cipherpair=elgamal_encrypt_numeric(message, prime, generator, public_component, k),
            plaintext=None,
            diagnostics=diagnostics,
        )
    if mode == "elgamal_decrypt":
        try:
            gamma = int(payload["gamma"])
            delta = int(payload["delta"])
            prime = int(payload["prime"])
            private_key = int(payload["private_key"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        plaintext = elgamal_decrypt_numeric(gamma, delta, prime, private_key)
        if plaintext is None:
            return reject_result("non_invertible_shared_secret", diagnostics=diagnostics)
        return ok_result(mode=mode, ciphertext=None, cipherpair=None, plaintext=plaintext, diagnostics=diagnostics)
    if mode == "exponentiation_encrypt":
        try:
            prime = int(payload["prime"])
            exponent = int(payload["e"])
            plaintext = str(payload["plaintext"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        try:
            result = exponentiation_cipher_encrypt(plaintext, prime, exponent)
        except ValueError:
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, diagnostics=diagnostics, **result)
    if mode == "exponentiation_decrypt":
        try:
            prime = int(payload["prime"])
            exponent = int(payload["e"])
            ciphertext = str(payload["ciphertext"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        try:
            result = exponentiation_cipher_decrypt(ciphertext, prime, exponent)
        except ValueError:
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, diagnostics=diagnostics, **result)
    return reject_result("invalid_mode", diagnostics=diagnostics)


if __name__ == "__main__":
    run_adapter("sage-crypto-rsa-elgamal", handle)
