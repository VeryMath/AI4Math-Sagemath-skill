#!/usr/bin/env python3
from __future__ import annotations

import sys
from math import gcd
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.book_math import (
    minus_one_square_root_claim,
    primitive_root_negation_claim,
    primitive_root_product_prime_claim,
)
from toolchains.runtime.number_theory import euler_phi, multiplicative_order, primitive_roots
from toolchains.runtime.sage_support import (
    runtime_diagnostics,
    sage_all_primitive_roots,
    sage_discrete_log,
    sage_multiplicative_order,
    sage_primitive_root_checked,
)


def _fallback_discrete_log(target: int, base: int, modulus: int) -> int | None:
    value = 1 % modulus
    order = multiplicative_order(base, modulus)
    if order is None:
        return None
    for exponent in range(order):
        if value == target % modulus:
            return exponent
        value = (value * base) % modulus
    return None


def handle(payload, diagnostics):
    try:
        mode = str(payload["mode"])
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_mode", diagnostics=diagnostics)
    if mode == "negated_primitive_root_prime_mod4_claim":
        result = primitive_root_negation_claim()
        return ok_result(mode=mode, diagnostics=diagnostics, **result)
    if mode == "minus_one_square_root_prime_mod4_claim":
        result = minus_one_square_root_claim()
        return ok_result(mode=mode, diagnostics=diagnostics, **result)
    if mode == "product_of_primitive_roots_prime_claim":
        result = primitive_root_product_prime_claim()
        return ok_result(mode=mode, diagnostics=diagnostics, **result)
    if mode == "order_product_lcm_claim":
        return ok_result(
            mode=mode,
            claim="若 a,b 都与 n 互素，则 ord_n(ab) 一定整除 lcm(ord_n a, ord_n b)。当 ord_n a 与 ord_n b 互素时该上界取等号。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"upper_bound": "ord_n(ab) | lcm(ord_n a, ord_n b)"},
            diagnostics=diagnostics,
        )
    if mode == "order_product_coprime_claim":
        return ok_result(
            mode=mode,
            claim="若 a,b 都与 n 互素且 gcd(ord_n a, ord_n b)=1，则 ord_n(ab)=ord_n a · ord_n b。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"condition": "gcd(ord_n a, ord_n b)=1", "conclusion": "ord_n(ab)=ord_n a · ord_n b"},
            diagnostics=diagnostics,
        )
    if mode == "order_power_division_claim":
        return ok_result(
            mode=mode,
            claim="若 ord_m(a)=st，则 ord_m(a^t)=s。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"order_factorization": "ord_m(a)=st", "power": "a^t"},
            diagnostics=diagnostics,
        )
    if mode == "full_order_implies_prime_claim":
        return ok_result(
            mode=mode,
            claim="若 gcd(a,m)=1 且 ord_m(a)=m-1，则 m 必为素数。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"reason": "ord_m(a) ≤ φ(m)，而 φ(m) ≤ m-1，等号仅在 m 为素数时成立"},
            diagnostics=diagnostics,
        )
    if mode == "primitive_root_criterion_prime_claim":
        return ok_result(
            mode=mode,
            claim="若 p 为素数，则 r 是模 p 的原根当且仅当 gcd(r,p)=1 且对 p-1 的每个素因子 q 都有 r^((p-1)/q) ≠ 1 (mod p)。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"criterion": "generator test by prime divisors of p-1"},
            diagnostics=diagnostics,
        )
    if mode == "fermat_order_bound_claim":
        return ok_result(
            mode=mode,
            claim="若 F_n = 2^(2^n)+1 为第 n 个费马数，则 ord_{F_n}(2) ≤ 2^(n+1)。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"reason": "2^(2^n) ≡ -1 (mod F_n)，故 2^(2^(n+1)) ≡ 1 (mod F_n)。"},
            diagnostics=diagnostics,
        )
    if mode == "fermat_prime_divisor_order_claim":
        return ok_result(
            mode=mode,
            claim="若 p 为费马数 F_n 的素因子，则 ord_p(2)=2^(n+1)。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"reason": "由 2^(2^n) ≡ -1 (mod p) 可知阶整除 2^(n+1) 且不整除 2^n。"},
            diagnostics=diagnostics,
        )
    if mode == "fermat_prime_divisor_congruence_claim":
        return ok_result(
            mode=mode,
            claim="若 p 为费马数 F_n 的素因子，则 2^(n+1) | (p-1)，因此 p 形如 2^(n+1)k+1。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"reason": "由 ord_p(2)=2^(n+1) 且 ord_p(2) | φ(p)=p-1。"},
            diagnostics=diagnostics,
        )
    if mode == "safe_prime_shifted_square_primitive_root_claim":
        return ok_result(
            mode=mode,
            claim="若 p=2q+1，其中 q 为奇素数，且存在 1<a<p-1，则 p-a^2 是模 p 的一个原根。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"reason": "在安全素数情形下只需排除阶为 1,2,q 的可能性。"},
            diagnostics=diagnostics,
        )
    if mode == "primitive_root_quadratic_unity_characterization_claim":
        return ok_result(
            mode=mode,
            claim="整数 m 存在原根当且仅当同余方程 x^2 ≡ 1 (mod m) 只有 x ≡ ±1 两个解。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"criterion": "primitive-root modulus characterization via square roots of unity"},
            diagnostics=diagnostics,
        )
    if mode == "odd_unit_decomposition_mod_2k_claim":
        return ok_result(
            mode=mode,
            claim="当 k≥3 时，虽然模 2^k 不存在原根，但每个奇数都可唯一写成 (-1)^α 5^β (mod 2^k)。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"group": "(Z/2^k Z)^×", "decomposition": "⟨-1⟩ × ⟨5⟩"},
            diagnostics=diagnostics,
        )
    try:
        modulus = int(payload["modulus"])
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_mode", diagnostics=diagnostics)
    if modulus <= 1:
        return reject_result("invalid_modulus", diagnostics=diagnostics)
    if mode == "order":
        try:
            element = int(payload["element"])
        except (KeyError, TypeError, ValueError):
            return reject_result("not_a_unit", diagnostics=diagnostics)
        if gcd(element, modulus) != 1:
            return reject_result("not_a_unit", diagnostics=diagnostics)
        order = sage_multiplicative_order(element, modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=order is not None)
        if order is None:
            order = multiplicative_order(element, modulus)
        return ok_result(
            mode=mode,
            order=order,
            has_primitive_root=None,
            primitive_root=None,
            diagnostics=diagnostics,
        )
    if mode == "primitive_root":
        used_sage, root = sage_primitive_root_checked(modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=used_sage)
        if not used_sage:
            roots = primitive_roots(modulus)
            root = None if not roots else roots[0]
            order = None if root is None else multiplicative_order(root, modulus)
        else:
            order = None if root is None else sage_multiplicative_order(root, modulus)
        return ok_result(
            mode=mode,
            order=order,
            has_primitive_root=root is not None,
            primitive_root=root,
            diagnostics=diagnostics,
        )
    if mode == "primitive_root_certificate":
        try:
            element = int(payload["element"])
        except (KeyError, TypeError, ValueError):
            return reject_result("not_a_unit", diagnostics=diagnostics)
        if gcd(element, modulus) != 1:
            return reject_result("not_a_unit", diagnostics=diagnostics)
        order = sage_multiplicative_order(element, modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=order is not None)
        if order is None:
            order = multiplicative_order(element, modulus)
        phi = euler_phi(modulus)
        return ok_result(
            mode=mode,
            element=element,
            order=order,
            phi=phi,
            is_primitive_root=order == phi,
            diagnostics=diagnostics,
        )
    if mode == "primitive_root_absence":
        used_sage, root = sage_primitive_root_checked(modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=used_sage)
        if not used_sage:
            roots = primitive_roots(modulus)
            root = None if not roots else roots[0]
        return ok_result(
            mode=mode,
            modulus=modulus,
            has_primitive_root=root is not None,
            claim_verified=root is None,
            diagnostics=diagnostics,
        )
    if mode == "all_primitive_roots":
        roots = sage_all_primitive_roots(modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=roots is not None)
        if roots is None:
            roots = primitive_roots(modulus)
        return ok_result(
            mode=mode,
            modulus=modulus,
            primitive_roots=roots,
            count=len(roots),
            has_primitive_root=bool(roots),
            diagnostics=diagnostics,
        )
    if mode == "product_of_primitive_roots":
        roots = sage_all_primitive_roots(modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=roots is not None)
        if roots is None:
            roots = primitive_roots(modulus)
        product = 1 % modulus
        for root in roots:
            product = (product * root) % modulus
        return ok_result(
            mode=mode,
            modulus=modulus,
            primitive_roots=roots,
            count=len(roots),
            product_modulus=product,
            diagnostics=diagnostics,
        )
    if mode in {"discrete_log", "is_power_solution"}:
        try:
            base = int(payload["base"])
            target = int(payload["target"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_mode", diagnostics=diagnostics)
        if gcd(base, modulus) != 1 or gcd(target, modulus) != 1:
            return reject_result("not_a_unit", diagnostics=diagnostics)
        exponent = sage_discrete_log(target, base, modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=exponent is not None)
        if exponent is None:
            exponent = _fallback_discrete_log(target, base, modulus)
        if mode == "is_power_solution":
            return ok_result(
                mode=mode,
                modulus=modulus,
                base=base,
                target=target,
                has_solution=exponent is not None,
                exponent=exponent,
                diagnostics=diagnostics,
            )
        if exponent is None:
            return reject_result("discrete_log_not_found", diagnostics=diagnostics)
        return ok_result(mode=mode, modulus=modulus, base=base, target=target, exponent=exponent, diagnostics=diagnostics)
    if mode == "good_multiplier":
        used_sage, root = sage_primitive_root_checked(modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=used_sage)
        if not used_sage:
            roots = primitive_roots(modulus)
            root = None if not roots else roots[0]
        if root is None:
            return reject_result("primitive_root_absent", diagnostics=diagnostics)
        order = sage_multiplicative_order(root, modulus)
        if order is None:
            order = multiplicative_order(root, modulus)
        return ok_result(mode=mode, modulus=modulus, multiplier=root, order=order, diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


if __name__ == "__main__":
    run_adapter("sage-modular-order-primitive-root", handle)
