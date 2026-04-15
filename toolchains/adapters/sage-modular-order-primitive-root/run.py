#!/usr/bin/env python3
from __future__ import annotations

import sys
from math import gcd
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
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
