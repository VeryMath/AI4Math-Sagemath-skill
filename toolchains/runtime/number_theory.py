from __future__ import annotations

from math import gcd
from typing import Iterable


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    factor = 3
    while factor * factor <= n:
        if n % factor == 0:
            return False
        factor += 2
    return True


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    if old_r < 0:
        old_r, old_s, old_t = -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def solve_linear_congruence(a: int, b: int, modulus: int) -> tuple[bool, list[int], int]:
    d, x, _ = extended_gcd(a, modulus)
    if b % d != 0:
        return False, [], modulus
    reduced_modulus = modulus // d
    x0 = (x * (b // d)) % modulus
    solutions = sorted({(x0 + k * reduced_modulus) % modulus for k in range(d)})
    return True, solutions, reduced_modulus


def normalize_two_var_solution(x: int, y: int, step_x: int, step_y: int) -> tuple[int, int]:
    guesses = {0}
    for value, step in ((x, step_x), (y, step_y)):
        if step == 0:
            continue
        approx = -value / step
        center = int(round(approx))
        guesses.update(range(center - 4, center + 5))
    best = (x, y)
    best_key = (abs(x) + abs(y), abs(x), abs(y))
    for guess in sorted(guesses):
        candidate = (x + guess * step_x, y + guess * step_y)
        candidate_key = (abs(candidate[0]) + abs(candidate[1]), abs(candidate[0]), abs(candidate[1]))
        if candidate_key < best_key:
            best = candidate
            best_key = candidate_key
    return best


def solve_two_var_linear_diophantine(a: int, b: int, c: int) -> tuple[bool, int, list[int] | None, list[int]]:
    d, x, y = extended_gcd(a, b)
    step = [0 if d == 0 else b // d, 0 if d == 0 else -(a // d)]
    if d == 0:
        return False, 0, None, step
    if c % d != 0:
        return False, d, None, step
    scale = c // d
    x *= scale
    y *= scale
    x, y = normalize_two_var_solution(x, y, step[0], step[1])
    return True, d, [x, y], step


def solve_crt(congruences: Iterable[dict[str, int]]) -> tuple[bool, int | None, int | None]:
    x = 0
    modulus = 1
    for entry in congruences:
        residue = int(entry["residue"])
        next_modulus = int(entry["modulus"])
        d, s, _ = extended_gcd(modulus, next_modulus)
        if (residue - x) % d != 0:
            return False, None, None
        lcm = modulus // d * next_modulus
        k = ((residue - x) // d * s) % (next_modulus // d)
        x = (x + modulus * k) % lcm
        modulus = lcm
    return True, x, modulus


def multiplicative_order(a: int, modulus: int) -> int | None:
    if modulus <= 1 or gcd(a, modulus) != 1:
        return None
    value = a % modulus
    order = 1
    while value != 1:
        value = (value * a) % modulus
        order += 1
        if order > modulus * 2:
            return None
    return order


def euler_phi(n: int) -> int:
    if n <= 0:
        raise ValueError("n must be positive")
    result = n
    factor = 2
    remainder = n
    while factor * factor <= remainder:
        if remainder % factor == 0:
            while remainder % factor == 0:
                remainder //= factor
            result -= result // factor
        factor += 1
    if remainder > 1:
        result -= result // remainder
    return result


def prime_factorization(n: int) -> list[list[int]]:
    if n <= 0:
        raise ValueError("n must be positive")
    remainder = n
    factor = 2
    factors: list[list[int]] = []
    while factor * factor <= remainder:
        exponent = 0
        while remainder % factor == 0:
            remainder //= factor
            exponent += 1
        if exponent:
            factors.append([factor, exponent])
        factor += 1 if factor == 2 else 2
    if remainder > 1:
        factors.append([remainder, 1])
    return factors


def totient_from_factorization(factors: list[list[int]]) -> int:
    value = 1
    for prime, exponent in factors:
        value *= (prime - 1) * prime ** (exponent - 1)
    return value


def divisor_count_from_factorization(factors: list[list[int]]) -> int:
    value = 1
    for _, exponent in factors:
        value *= exponent + 1
    return value


def divisor_sum_from_factorization(factors: list[list[int]]) -> int:
    value = 1
    for prime, exponent in factors:
        value *= (prime ** (exponent + 1) - 1) // (prime - 1)
    return value


def primitive_roots(modulus: int) -> list[int]:
    phi = euler_phi(modulus)
    roots: list[int] = []
    for candidate in range(2, modulus):
        if gcd(candidate, modulus) != 1:
            continue
        if multiplicative_order(candidate, modulus) == phi:
            roots.append(candidate)
    return roots


def mod_inverse(a: int, modulus: int) -> int | None:
    if modulus <= 1:
        return None
    d, x, _ = extended_gcd(a, modulus)
    if d != 1:
        return None
    return x % modulus


def legendre_symbol(a: int, p: int) -> int | None:
    if p < 3 or p % 2 == 0 or not is_prime(p):
        return None
    a %= p
    if a == 0:
        return 0
    value = pow(a, (p - 1) // 2, p)
    return -1 if value == p - 1 else value


def square_roots_mod_prime(a: int, p: int) -> list[int]:
    target = a % p
    roots = [x for x in range(p) if (x * x - target) % p == 0]
    return sorted(roots)


def square_roots_mod_odd_squarefree(a: int, modulus: int) -> list[int]:
    if modulus <= 0 or modulus % 2 == 0:
        raise ValueError("modulus must be a positive odd integer")
    factors = prime_factorization(modulus)
    if any(exponent != 1 for _, exponent in factors):
        raise ValueError("modulus must be squarefree")
    if len(factors) == 1:
        return square_roots_mod_prime(a, factors[0][0])

    partial_roots = square_roots_mod_prime(a, factors[0][0])
    if not partial_roots:
        return []
    combinations = [(root, factors[0][0]) for root in partial_roots]

    for prime, _ in factors[1:]:
        next_roots = square_roots_mod_prime(a, prime)
        if not next_roots:
            return []
        combined: list[tuple[int, int]] = []
        for residue, partial_modulus in combinations:
            for root in next_roots:
                ok, solution, lcm = solve_crt(
                    [
                        {"residue": residue, "modulus": partial_modulus},
                        {"residue": root, "modulus": prime},
                    ]
                )
                if ok and solution is not None and lcm is not None:
                    combined.append((solution % lcm, lcm))
        seen: set[tuple[int, int]] = set()
        combinations = []
        for entry in combined:
            if entry in seen:
                continue
            seen.add(entry)
            combinations.append(entry)

    return sorted({residue % modulus for residue, _ in combinations})


def quadratic_residues(modulus: int) -> list[int]:
    return sorted({(x * x) % modulus for x in range(modulus)})


def lcg_sequence(a: int, c: int, modulus: int, seed: int, terms: int) -> tuple[list[int], int | None]:
    if modulus <= 0 or terms <= 0:
        raise ValueError("invalid generator payload")
    value = seed % modulus
    seen = {value: 0}
    sequence: list[int] = []
    period: int | None = None
    for index in range(terms):
        value = (a * value + c) % modulus
        sequence.append(value)
        if period is None and value in seen:
            period = index + 1 - seen[value]
        seen.setdefault(value, index + 1)
    return sequence, period


def middle_square_sequence(seed: int, width: int, terms: int) -> tuple[list[int], int | None]:
    if width <= 0 or terms <= 0:
        raise ValueError("invalid generator payload")
    value = seed
    seen = {value: 0}
    sequence: list[int] = []
    period: int | None = None
    for index in range(terms):
        squared = str(value * value).zfill(width * 2)
        start = (len(squared) - width) // 2
        value = int(squared[start : start + width])
        sequence.append(value)
        if period is None and value in seen:
            period = index + 1 - seen[value]
        seen.setdefault(value, index + 1)
    return sequence, period


def fibonacci_mod_sequence(modulus: int, x0: int, x1: int, terms: int) -> tuple[list[int], int | None]:
    if modulus <= 0 or terms <= 0:
        raise ValueError("invalid generator payload")
    previous = x0 % modulus
    current = x1 % modulus
    seen = {(previous, current): 0}
    sequence: list[int] = []
    period: int | None = None
    for index in range(terms):
        nxt = (previous + current) % modulus
        sequence.append(nxt)
        previous, current = current, nxt
        state = (previous, current)
        if period is None and state in seen:
            period = index + 1 - seen[state]
        seen.setdefault(state, index + 1)
    return sequence, period


def continued_fraction_rational(numerator: int, denominator: int) -> list[int]:
    if denominator == 0:
        raise ZeroDivisionError("denominator cannot be zero")
    parts: list[int] = []
    num = numerator
    den = denominator
    while den != 0:
        q = num // den
        parts.append(q)
        num, den = den, num - q * den
    if len(parts) > 1 and parts[-1] == 1:
        parts = parts[:-2] + [parts[-2] + 1]
    return parts


def convergents(parts: list[int]) -> list[list[int]]:
    p_nm2, p_nm1 = 0, 1
    q_nm2, q_nm1 = 1, 0
    result: list[list[int]] = []
    for a in parts:
        p = a * p_nm1 + p_nm2
        q = a * q_nm1 + q_nm2
        result.append([p, q])
        p_nm2, p_nm1 = p_nm1, p
        q_nm2, q_nm1 = q_nm1, q
    return result


def best_rational_approximation_for_bound(parts: list[int], max_denominator: int) -> list[int] | None:
    best: list[int] | None = None
    for numerator, denominator in convergents(parts):
        if denominator <= max_denominator:
            best = [numerator, denominator]
        else:
            break
    return best


def e_continued_fraction_terms(term_count: int) -> list[int]:
    if term_count <= 0:
        return []
    parts = [2]
    k = 1
    while len(parts) < term_count:
        parts.extend([1, 2 * k, 1])
        k += 1
    return parts[:term_count]


def elgamal_encrypt_numeric(message: int, prime: int, generator: int, public_component: int, k: int) -> list[int]:
    gamma = pow(generator, k, prime)
    delta = (message * pow(public_component, k, prime)) % prime
    return [gamma, delta]


def elgamal_decrypt_numeric(gamma: int, delta: int, prime: int, private_key: int) -> int | None:
    shared_secret = pow(gamma, private_key, prime)
    inverse = mod_inverse(shared_secret, prime)
    if inverse is None:
        return None
    return (delta * inverse) % prime
