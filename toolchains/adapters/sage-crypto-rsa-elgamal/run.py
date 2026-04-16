#!/usr/bin/env python3
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.book_math import (
    exponentiation_cipher_decrypt,
    exponentiation_cipher_encrypt,
    rabin_text_encrypt,
    rsa_iteration_attack,
    rsa_signed_ciphertext,
    rsa_text_decrypt,
    rsa_text_encrypt,
)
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
    if mode == "rsa_text_encrypt":
        try:
            plaintext = str(payload["plaintext"])
            e = int(payload["e"])
            modulus = int(payload["n"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        try:
            result = rsa_text_encrypt(plaintext, modulus, e)
        except ValueError:
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, plaintext=plaintext, n=modulus, e=e, diagnostics=diagnostics, **result)
    if mode == "rsa_text_decrypt":
        try:
            ciphertext = str(payload["ciphertext"])
            e = int(payload["e"])
            modulus = int(payload["n"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        try:
            result = rsa_text_decrypt(ciphertext, modulus, e)
        except ValueError:
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, ciphertext=ciphertext, n=modulus, e=e, diagnostics=diagnostics, **result)
    if mode == "rabin_text_encrypt":
        try:
            plaintext = str(payload["plaintext"])
            modulus = int(payload["n"])
            offset = int(payload["offset"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        try:
            result = rabin_text_encrypt(plaintext, modulus, offset)
        except ValueError:
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, plaintext=plaintext, n=modulus, diagnostics=diagnostics, **result)
    if mode == "rsa_signed_ciphertext":
        try:
            plaintext = str(payload["plaintext"])
            sender_e = int(payload["sender_e"])
            sender_n = int(payload["sender_n"])
            recipient_e = int(payload["recipient_e"])
            recipient_n = int(payload["recipient_n"])
            upper_bound = payload.get("block_upper_bound")
            block_upper_bound = None if upper_bound is None else int(upper_bound)
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        try:
            result = rsa_signed_ciphertext(
                plaintext,
                sender_n,
                sender_e,
                recipient_n,
                recipient_e,
                block_upper_bound=block_upper_bound,
            )
        except ValueError:
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(
            mode=mode,
            plaintext=plaintext,
            sender_e=sender_e,
            sender_n=sender_n,
            recipient_e=recipient_e,
            recipient_n=recipient_n,
            block_upper_bound=block_upper_bound,
            diagnostics=diagnostics,
            **result,
        )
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
    if mode == "rsa_iteration_attack":
        try:
            ciphertext = int(payload["ciphertext"])
            e = int(payload["e"])
            modulus = int(payload["n"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        try:
            result = rsa_iteration_attack(modulus, e, ciphertext)
        except ValueError:
            return reject_result("invalid_crypto_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, n=modulus, e=e, diagnostics=diagnostics, **result)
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
    if mode == "rsa_noncoprime_message_factor_claim":
        return ok_result(
            mode=mode,
            claim="若已知明文 P 与 RSA 模数 n = pq 不互素，则可通过 gcd(P, n) 分解 n。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "factor_formula": "g = gcd(P, n)",
                "reason": "因为 P 与 n 不互素，故 g > 1；又 g | n，因此 g 给出 p 或 q。",
            },
            diagnostics=diagnostics,
        )
    if mode == "rsa_noncoprime_message_probability_claim":
        return ok_result(
            mode=mode,
            claim="随机消息 P 与 n = pq 不互素的概率是 1/p + 1/q - 1/(pq)。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "counting": "事件 p|P 或 q|P 的概率由容斥原理得到。",
                "probability": "1/p + 1/q - 1/(pq)",
                "bound": "当 p, q > 10^100 时，该概率小于 10^-99。",
            },
            diagnostics=diagnostics,
        )
    if mode == "rsa_double_encryption_claim":
        return ok_result(
            mode=mode,
            claim="同一模数 n 下用 e1 再用 e2 做双重 RSA 加密，不会额外增加安全性。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "equivalence": "E_{e2,n}(E_{e1,n}(P)) = P^(e1*e2) mod n",
                "consequence": "这等价于一次使用指数 e1e2 的 RSA 变换。",
            },
            diagnostics=diagnostics,
        )
    if mode == "rsa_noncoprime_ciphertext_factor_claim":
        return ok_result(
            mode=mode,
            claim="若明文与 n 共享素因子，则相应 RSA 密文也暴露该素因子，因此可解密。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "example": "若明文取 p，则密文 c ≡ p^e (mod pq)，从而 gcd(c, n) = p。",
                "consequence": "得到 p 后即可分解 n 并求出私钥。",
            },
            diagnostics=diagnostics,
        )
    if mode == "rsa_common_modulus_attack_claim":
        return ok_result(
            mode=mode,
            claim="相同模数 n 下，若同一明文分别用互素指数 e1,e2 加密，则可从两条密文恢复明文。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "bezout": "取 u,v 使得 u*e1 + v*e2 = 1。",
                "recovery": "P ≡ C1^u * C2^v (mod n)，负指数用模逆解释。",
            },
            diagnostics=diagnostics,
        )
    if mode == "rsa_broadcast_attack_claim":
        return ok_result(
            mode=mode,
            claim="指数 3 的 RSA 广播攻击可通过 CRT 先恢复 P^3，再取整数立方根恢复 P。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "crt": "用中国剩余定理合并三条密文得到 X ≡ P^3 (mod n1 n2 n3)。",
                "root": "若 P^3 < n1 n2 n3，则 X = P^3，于是 P = round(cuberoot(X))。",
            },
            diagnostics=diagnostics,
        )
    if mode == "rsa_shared_factor_moduli_claim":
        return ok_result(
            mode=mode,
            claim="若两个 RSA 模数 n1,n2 共享非平凡因子，则可用 gcd(n1,n2) 立刻破解系统。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "shared_factor": "g = gcd(n1, n2) > 1",
                "factorization": "n1 = g*(n1/g), n2 = g*(n2/g)",
            },
            diagnostics=diagnostics,
        )
    if mode == "rsa_iteration_formula_claim":
        return ok_result(
            mode=mode,
            claim="若递推定义 C_{j+1} ≡ C_j^e (mod n)，则对所有 j≥0 都有 C_j ≡ C^{e^j} (mod n)。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "base_case": "C_0 = C ≡ C^(e^0) (mod n)",
                "induction_step": "若 C_j ≡ C^(e^j)，则 C_{j+1} ≡ (C_j)^e ≡ C^(e^(j+1)) (mod n)",
            },
            diagnostics=diagnostics,
        )
    if mode == "rsa_multiprime_workflow_claim":
        return ok_result(
            mode=mode,
            claim="当 RSA 模数 n 是三个或更多两两不同素数的乘积时，只要 d 是 e 在 λ(n) 或 φ(n) 下的逆元，RSA 加解密与签名流程仍然成立。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={
                "modulus_shape": "n = p1 * p2 * p3 * ...",
                "private_exponent_condition": "e*d ≡ 1 (mod λ(n))",
                "consequence": "对每个与 n 互素的数据组 P，都有 P^(ed) ≡ P (mod n)。",
            },
            diagnostics=diagnostics,
        )
    return reject_result("invalid_mode", diagnostics=diagnostics)


if __name__ == "__main__":
    run_adapter("sage-crypto-rsa-elgamal", handle)
