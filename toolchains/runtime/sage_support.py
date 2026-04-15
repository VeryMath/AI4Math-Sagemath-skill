from __future__ import annotations

from math import lcm
from typing import Any


try:  # pragma: no cover - import availability depends on runtime
    from sage.all import (
        Integers,
        QQ,
        Zmod,
        continued_fraction,
        crt,
        discrete_log,
        euler_phi,
        factor,
        kronecker,
        matrix,
        next_prime,
        prime_pi,
        prime_range,
        primitive_root,
        xgcd,
    )

    SAGE_NATIVE_AVAILABLE = True
except Exception:  # pragma: no cover - import availability depends on runtime
    Integers = None
    QQ = None
    Zmod = None
    continued_fraction = None
    crt = None
    discrete_log = None
    euler_phi = None
    factor = None
    kronecker = None
    matrix = None
    next_prime = None
    prime_pi = None
    prime_range = None
    primitive_root = None
    xgcd = None
    SAGE_NATIVE_AVAILABLE = False


def runtime_diagnostics(diagnostics: dict[str, Any], *, using_sage: bool) -> dict[str, Any]:
    return {
        **diagnostics,
        "engine": "sage-native" if using_sage else "python-reference",
        "declared_runtime": "sage_package" if using_sage else "sage_contract",
        "sage_import_available": SAGE_NATIVE_AVAILABLE,
    }


def sage_xgcd(a: int, b: int) -> tuple[int, int, int] | None:
    if not SAGE_NATIVE_AVAILABLE or xgcd is None:
        return None
    d, x, y = xgcd(a, b)
    return int(d), int(x), int(y)


def sage_crt_system(congruences: list[dict[str, int]]) -> tuple[bool, int | None, int | None] | None:
    if not SAGE_NATIVE_AVAILABLE or crt is None:
        return None
    residues = [int(entry["residue"]) for entry in congruences]
    moduli = [int(entry["modulus"]) for entry in congruences]
    try:
        solution = int(crt(residues, moduli))
    except ValueError:
        return False, None, None
    modulus = 1
    for value in moduli:
        modulus = lcm(modulus, value)
    return True, solution % modulus, modulus


def sage_continued_fraction_rational(numerator: int, denominator: int) -> dict[str, Any] | None:
    if not SAGE_NATIVE_AVAILABLE or QQ is None or continued_fraction is None:
        return None
    cf = continued_fraction(QQ(numerator) / QQ(denominator))
    partial_quotients = [int(value) for value in cf]
    convergent_rows = [[int(conv.numerator()), int(conv.denominator())] for conv in cf.convergents()]
    return {"partial_quotients": partial_quotients, "convergents": convergent_rows}


def sage_inverse_mod(a: int, modulus: int) -> int | None:
    if not SAGE_NATIVE_AVAILABLE or Integers is None:
        return None
    try:
        return int(Integers(modulus)(a).inverse_of_unit())
    except Exception:
        return None


def sage_inverse_mod_checked(a: int, modulus: int) -> tuple[bool, int | None]:
    if not SAGE_NATIVE_AVAILABLE or Integers is None:
        return False, None
    try:
        return True, int(Integers(modulus)(a).inverse_of_unit())
    except Exception:
        return True, None


def sage_matrix_inverse_mod(entries: list[list[int]], modulus: int) -> list[list[int]] | None:
    if not SAGE_NATIVE_AVAILABLE or matrix is None or Zmod is None:
        return None
    try:
        inverse = matrix(Zmod(modulus), entries).inverse()
    except Exception:
        return None
    return [[int(value) for value in row] for row in inverse.rows()]


def sage_factorization(n: int) -> list[list[int]] | None:
    if not SAGE_NATIVE_AVAILABLE or factor is None:
        return None
    return [[int(prime), int(exponent)] for prime, exponent in factor(n)]


def sage_next_prime_after(n: int) -> int | None:
    if not SAGE_NATIVE_AVAILABLE or next_prime is None:
        return None
    try:
        return int(next_prime(n))
    except Exception:
        return None


def sage_prime_pi(n: int) -> int | None:
    if not SAGE_NATIVE_AVAILABLE or prime_pi is None:
        return None
    try:
        return int(prime_pi(n))
    except Exception:
        return None


def sage_primes_between(
    lower: int,
    upper: int,
    *,
    include_lower: bool = False,
    include_upper: bool = False,
) -> list[int] | None:
    if not SAGE_NATIVE_AVAILABLE or prime_range is None:
        return None
    try:
        start = lower if include_lower else lower + 1
        stop = upper + 1 if include_upper else upper
        if stop <= start:
            return []
        return [int(value) for value in prime_range(start, stop)]
    except Exception:
        return None


def sage_totient(n: int) -> int | None:
    if not SAGE_NATIVE_AVAILABLE or euler_phi is None:
        return None
    return int(euler_phi(n))


def sage_kronecker(a: int, modulus: int) -> int | None:
    if not SAGE_NATIVE_AVAILABLE or kronecker is None:
        return None
    return int(kronecker(a, modulus))


def sage_square_roots(a: int, modulus: int) -> list[int] | None:
    if not SAGE_NATIVE_AVAILABLE or Integers is None:
        return None
    try:
        return sorted(int(value) for value in Integers(modulus)(a).sqrt(all=True))
    except Exception:
        return None


def sage_multiplicative_order(element: int, modulus: int) -> int | None:
    if not SAGE_NATIVE_AVAILABLE or Integers is None:
        return None
    try:
        return int(Integers(modulus)(element).multiplicative_order())
    except Exception:
        return None


def sage_discrete_log(target: int, base: int, modulus: int) -> int | None:
    if not SAGE_NATIVE_AVAILABLE or Integers is None or discrete_log is None:
        return None
    try:
        ring = Integers(modulus)
        return int(discrete_log(ring(target), ring(base)))
    except Exception:
        return None


def sage_primitive_root(modulus: int) -> int | None:
    if not SAGE_NATIVE_AVAILABLE or primitive_root is None:
        return None
    try:
        return int(primitive_root(modulus))
    except Exception:
        return None


def sage_primitive_root_checked(modulus: int) -> tuple[bool, int | None]:
    if not SAGE_NATIVE_AVAILABLE or primitive_root is None:
        return False, None
    try:
        return True, int(primitive_root(modulus))
    except Exception:
        return True, None


def sage_all_primitive_roots(modulus: int) -> list[int] | None:
    if not SAGE_NATIVE_AVAILABLE or Integers is None:
        return None
    phi = sage_totient(modulus)
    if phi is None:
        return None
    try:
        roots = []
        for candidate in range(1, modulus):
            if sage_multiplicative_order(candidate, modulus) == phi:
                roots.append(candidate)
        return roots
    except Exception:
        return None
