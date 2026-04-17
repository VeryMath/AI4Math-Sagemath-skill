#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.book_math import jacobi_symbol
from toolchains.runtime.number_theory import (
    prime_factorization,
    quadratic_residues,
)
from toolchains.runtime.sage_support import runtime_diagnostics, sage_kronecker, sage_square_roots
from toolchains.runtime.number_theory import legendre_symbol, square_roots_mod_odd_squarefree, square_roots_mod_prime


def handle(payload, diagnostics):
    mode = payload.get("mode")
    if mode == "legendre":
        try:
            a = int(payload["a"])
            prime = int(payload["prime"])
        except (KeyError, TypeError, ValueError):
            return reject_result("non_odd_prime", diagnostics=diagnostics)
        validated_symbol = legendre_symbol(a, prime)
        if validated_symbol is None:
            return reject_result("non_odd_prime", diagnostics=diagnostics)
        symbol = sage_kronecker(a, prime)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=symbol is not None)
        if symbol is None:
            symbol = validated_symbol
        return ok_result(mode=mode, symbol=symbol, is_residue=symbol != -1, roots=None, residues=None, diagnostics=diagnostics)
    if mode == "sqrt_mod_prime":
        try:
            a = int(payload["a"])
            prime = int(payload["prime"])
        except (KeyError, TypeError, ValueError):
            return reject_result("non_odd_prime", diagnostics=diagnostics)
        validated_symbol = legendre_symbol(a, prime)
        if validated_symbol is None:
            return reject_result("non_odd_prime", diagnostics=diagnostics)
        symbol = sage_kronecker(a, prime)
        roots = sage_square_roots(a, prime)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=symbol is not None and roots is not None)
        if symbol is None:
            symbol = validated_symbol
        if roots is None:
            roots = square_roots_mod_prime(a, prime)
        return ok_result(mode=mode, symbol=symbol, is_residue=bool(roots), roots=roots, residues=None, diagnostics=diagnostics)
    if mode == "sqrt_modulus":
        try:
            a = int(payload["a"])
            modulus = int(payload["modulus"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_modulus", diagnostics=diagnostics)
        if modulus <= 0 or modulus % 2 == 0:
            return reject_result("invalid_modulus", diagnostics=diagnostics)
        roots = sage_square_roots(a, modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=roots is not None)
        if roots is None:
            try:
                roots = square_roots_mod_odd_squarefree(a, modulus)
            except ValueError:
                return reject_result("unsupported_modulus_structure", diagnostics=diagnostics)
        return ok_result(
            mode=mode,
            modulus=modulus,
            factorization=prime_factorization(modulus),
            is_residue=bool(roots),
            roots=roots,
            residues=None,
            symbol=None,
            diagnostics=diagnostics,
        )
    if mode == "jacobi":
        try:
            a = int(payload["a"])
            modulus = int(payload["modulus"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_modulus", diagnostics=diagnostics)
        symbol = sage_kronecker(a, modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=symbol is not None)
        if symbol is None:
            symbol = jacobi_symbol(a, modulus)
        if symbol is None:
            return reject_result("invalid_modulus", diagnostics=diagnostics)
        return ok_result(mode=mode, symbol=symbol, modulus=modulus, diagnostics=diagnostics)
    if mode == "criterion_mod_8":
        try:
            prime = int(payload["prime"])
        except (KeyError, TypeError, ValueError):
            return reject_result("non_odd_prime", diagnostics=diagnostics)
        validated_symbol = legendre_symbol(2, prime)
        if validated_symbol is None:
            return reject_result("non_odd_prime", diagnostics=diagnostics)
        symbol = sage_kronecker(2, prime)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=symbol is not None)
        if symbol is None:
            symbol = validated_symbol
        return ok_result(
            mode=mode,
            prime=prime,
            residue_class_mod_8=prime % 8,
            symbol=symbol,
            is_residue=symbol != -1,
            criterion="(2/p)=1 iff p ≡ ±1 (mod 8)",
            diagnostics=diagnostics,
        )
    if mode == "residue_list":
        try:
            modulus = int(payload["modulus"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_modulus", diagnostics=diagnostics)
        if modulus <= 0:
            return reject_result("invalid_modulus", diagnostics=diagnostics)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=False)
        return ok_result(mode=mode, symbol=None, is_residue=None, roots=None, residues=quadratic_residues(modulus), diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


if __name__ == "__main__":
    run_adapter("sage-quadratic-residue", handle)
