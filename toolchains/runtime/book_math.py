from __future__ import annotations

import math
import re
from collections import Counter
from fractions import Fraction
from itertools import product
from string import ascii_uppercase
from typing import Iterable

from toolchains.runtime.number_theory import (
    continued_fraction_rational,
    convergents,
    euler_phi,
    extended_gcd,
    is_prime,
    mod_inverse,
    multiplicative_order,
    prime_factorization,
)


ALPHABET = ascii_uppercase
ALPHABET_INDEX = {ch: idx for idx, ch in enumerate(ALPHABET)}
ENGLISH_FREQUENCIES = {
    "E": 12.7,
    "T": 9.1,
    "A": 8.2,
    "O": 7.5,
    "I": 7.0,
    "N": 6.7,
    "S": 6.3,
    "H": 6.1,
    "R": 6.0,
    "D": 4.3,
    "L": 4.0,
    "C": 2.8,
    "U": 2.8,
    "M": 2.4,
    "W": 2.4,
    "F": 2.2,
    "G": 2.0,
    "Y": 2.0,
    "P": 1.9,
    "B": 1.5,
    "V": 1.0,
    "K": 0.8,
    "J": 0.15,
    "X": 0.15,
    "Q": 0.1,
    "Z": 0.07,
}


def normalize_text_token(text: str) -> str:
    return re.sub(r"[^0-9A-Z]", "", text.upper())


def base_to_int(value: str, base: int) -> int:
    if not (2 <= base <= 36):
        raise ValueError("base out of range")
    token = normalize_text_token(value)
    if not token:
        raise ValueError("empty digit token")
    total = 0
    for ch in token:
        digit = int(ch, 36)
        if digit >= base:
            raise ValueError("digit out of range for base")
        total = total * base + digit
    return total


def int_to_base(value: int, base: int) -> str:
    if not (2 <= base <= 36):
        raise ValueError("base out of range")
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    remainder = abs(value)
    digits: list[str] = []
    while remainder:
        remainder, digit = divmod(remainder, base)
        digits.append(ALPHABET[digit] if digit >= 10 else str(digit))
    return sign + "".join(reversed(digits))


def convert_base(value: str, source_base: int, target_base: int) -> dict[str, int | str]:
    decimal_value = base_to_int(value, source_base)
    return {
        "source_base": source_base,
        "target_base": target_base,
        "source_value": normalize_text_token(value),
        "decimal_value": decimal_value,
        "converted_value": int_to_base(decimal_value, target_base),
    }


def radix_arithmetic(base: int, lhs: str, rhs: str, operator: str) -> dict[str, int | str]:
    left = base_to_int(lhs, base)
    right = base_to_int(rhs, base)
    if operator == "+":
        result = left + right
    elif operator == "-":
        result = left - right
    elif operator == "*":
        result = left * right
    else:
        raise ValueError("unsupported operator")
    return {
        "base": base,
        "lhs": normalize_text_token(lhs),
        "rhs": normalize_text_token(rhs),
        "operator": operator,
        "decimal_result": result,
        "result": int_to_base(result, base),
    }


def rational_expansion(numerator: int, denominator: int, base: int) -> dict[str, object]:
    if denominator == 0:
        raise ZeroDivisionError("denominator cannot be zero")
    if base <= 1:
        raise ValueError("base must be at least 2")
    sign = "-" if numerator * denominator < 0 else ""
    numerator = abs(numerator)
    denominator = abs(denominator)
    integer_part, remainder = divmod(numerator, denominator)
    digits: list[str] = []
    seen: dict[int, int] = {}
    repeat_start: int | None = None
    while remainder and remainder not in seen:
        seen[remainder] = len(digits)
        remainder *= base
        digit, remainder = divmod(remainder, denominator)
        digits.append(int_to_base(digit, base))
    if remainder:
        repeat_start = seen[remainder]
    nonrepeating_digits = digits if repeat_start is None else digits[:repeat_start]
    repeating_digits = [] if repeat_start is None else digits[repeat_start:]
    return {
        "sign": sign,
        "integer_part": int_to_base(integer_part, base),
        "nonrepeating": "".join(nonrepeating_digits),
        "repeating": "".join(repeating_digits),
        "is_terminating": repeat_start is None,
    }


def expansion_to_fraction(*, integer_part: str, nonrepeating: str, repeating: str, base: int) -> list[int]:
    if base <= 1:
        raise ValueError("base must be at least 2")
    integer_value = base_to_int(integer_part or "0", base)
    nonrepeat_len = len(nonrepeating)
    repeat_len = len(repeating)
    nonrepeat_value = base_to_int(nonrepeating or "0", base) if nonrepeating else 0
    if repeat_len == 0:
        denominator = base**nonrepeat_len
        numerator = integer_value * denominator + nonrepeat_value
        frac = Fraction(numerator, denominator)
        return [frac.numerator, frac.denominator]
    repeat_value = base_to_int(repeating, base)
    denominator = (base**nonrepeat_len) * (base**repeat_len - 1)
    numerator = integer_value * denominator
    numerator += nonrepeat_value * (base**repeat_len - 1) + repeat_value
    frac = Fraction(numerator, denominator)
    return [frac.numerator, frac.denominator]


def terminating_base_condition(numerator: int, denominator: int) -> dict[str, object]:
    frac = Fraction(numerator, denominator)
    factors = prime_factorization(frac.denominator)
    return {
        "reduced_fraction": [frac.numerator, frac.denominator],
        "required_prime_factors": [prime for prime, _ in factors],
    }


def first_consecutive_composites(count: int) -> list[int]:
    if count <= 0:
        raise ValueError("count must be positive")
    start = 4
    while True:
        block = list(range(start, start + count))
        if all(not is_prime(value) for value in block):
            return block
        start += 1


def prime_tuple_search(offsets: list[int], count: int) -> list[list[int]]:
    if count <= 0:
        raise ValueError("count must be positive")
    offsets = sorted(offsets)
    found: list[list[int]] = []
    candidate = 2
    while len(found) < count:
        tuple_values = [candidate + offset for offset in offsets]
        if all(value > 1 and is_prime(value) for value in tuple_values):
            found.append(tuple_values)
        candidate += 1
    return found


def prime_classification(values: list[int]) -> list[dict[str, object]]:
    return [{"value": value, "is_prime": is_prime(value)} for value in values]


def primes_between(lower: int, upper: int, *, include_lower: bool = False, include_upper: bool = False) -> list[int]:
    start = lower if include_lower else lower + 1
    stop = upper if include_upper else upper - 1
    if stop < start:
        return []
    return [value for value in range(max(2, start), stop + 1) if is_prime(value)]


def smallest_prime_between(lower: int, upper: int) -> int | None:
    values = primes_between(lower, upper)
    return None if not values else values[0]


def twin_primes_below(limit: int) -> list[list[int]]:
    if limit < 5:
        return []
    primes = primes_between(1, limit, include_lower=False, include_upper=False)
    pairs: list[list[int]] = []
    for left, right in zip(primes, primes[1:]):
        if right - left == 2:
            pairs.append([left, right])
    return pairs


def first_twin_prime_after(start_after: int) -> list[int]:
    left = max(3, start_after + 1)
    if left % 2 == 0:
        left += 1
    while True:
        if is_prime(left) and is_prime(left + 2):
            return [left, left + 2]
        left += 2


def prime_count_up_to(n: int) -> int:
    if n < 2:
        return 0
    return sum(1 for value in range(2, n + 1) if is_prime(value))


def goldbach_pair(n: int) -> list[int] | None:
    if n <= 2 or n % 2 == 1:
        return None
    for left in range(2, n // 2 + 1):
        if is_prime(left) and is_prime(n - left):
            return [left, n - left]
    return None


def goldbach_three_primes(n: int) -> list[int] | None:
    if n <= 5 or n % 2 == 0:
        return None
    for first in range(2, n - 3):
        if not is_prime(first):
            continue
        pair = goldbach_pair(n - first)
        if pair is not None:
            return [first, pair[0], pair[1]]
    return None


def goldbach_partition_count(n: int) -> int:
    if n <= 2 or n % 2 == 1:
        return 0
    total = 0
    for left in range(2, n // 2 + 1):
        if is_prime(left) and is_prime(n - left):
            total += 1
    return total


def verify_goldbach_up_to(limit: int) -> list[int]:
    if limit < 4:
        return []
    failures: list[int] = []
    for value in range(4, limit + 1, 2):
        if goldbach_pair(value) is None:
            failures.append(value)
    return failures


def prime_arithmetic_progression(start: int, length: int, *, difference: int | None = None, max_diff: int = 20000) -> list[int] | None:
    if length <= 0:
        raise ValueError("length must be positive")
    if start < 2:
        raise ValueError("start must be at least 2")
    if difference is not None:
        if difference <= 0:
            raise ValueError("difference must be positive")
        sequence = [start + index * difference for index in range(length)]
        return sequence if all(is_prime(value) for value in sequence) else None
    step = 2 if start % 2 else 1
    for candidate_diff in range(step, max_diff + 1, step):
        sequence = [start + index * candidate_diff for index in range(length)]
        if all(is_prime(value) for value in sequence):
            return sequence
    return None


def smallest_prime_ap_difference(length: int, *, max_start: int = 5000, max_diff: int = 2000) -> dict[str, object] | None:
    if length <= 1:
        raise ValueError("length must be at least 2")
    starts = [value for value in range(2, max_start + 1) if is_prime(value)]
    for difference in range(1, max_diff + 1):
        if length >= 3 and difference % 2 == 1:
            continue
        for start in starts:
            sequence = [start + index * difference for index in range(length)]
            if all(is_prime(value) for value in sequence):
                return {"difference": difference, "progression": sequence}
    return None


def verify_prime_progression(start: int, difference: int, length: int) -> dict[str, object]:
    if length <= 0:
        raise ValueError("length must be positive")
    if difference <= 0:
        raise ValueError("difference must be positive")
    progression = [start + index * difference for index in range(length)]
    statuses = [{"value": value, "is_prime": is_prime(value)} for value in progression]
    return {
        "start": start,
        "difference": difference,
        "length": length,
        "progression": progression,
        "all_prime": all(row["is_prime"] for row in statuses),
        "statuses": statuses,
    }


def is_prime_plus_power_two(n: int) -> dict[str, object]:
    if n <= 2:
        return {"n": n, "has_representation": False, "witness": None}
    exponent = 0
    power = 1
    while power < n:
        prime_candidate = n - power
        if prime_candidate > 1 and is_prime(prime_candidate):
            return {
                "n": n,
                "has_representation": True,
                "witness": {"prime": prime_candidate, "power": power, "exponent": exponent},
            }
        exponent += 1
        power <<= 1
    return {"n": n, "has_representation": False, "witness": None}


def smallest_prime_plus_power_two_counterexample(start_after: int) -> dict[str, object]:
    candidate = max(7, start_after + 1)
    if candidate % 2 == 0:
        candidate += 1
    while True:
        result = is_prime_plus_power_two(candidate)
        if not result["has_representation"]:
            return {"counterexample": candidate}
        candidate += 2


def pairwise_congruence_results(modulus: int, pairs: list[list[int]]) -> list[dict[str, object]]:
    if modulus <= 0:
        raise ValueError("invalid modulus")
    results: list[dict[str, object]] = []
    for a, b in pairs:
        results.append(
            {
                "a": a,
                "b": b,
                "is_congruent": (a - b) % modulus == 0,
                "difference_modulus": (a - b) % modulus,
            }
        )
    return results


def moduli_for_congruence(a: int, b: int) -> list[int]:
    difference = abs(a - b)
    if difference == 0:
        return []
    divisors: list[int] = []
    for divisor in range(1, int(math.isqrt(difference)) + 1):
        if difference % divisor != 0:
            continue
        divisors.append(divisor)
        other = difference // divisor
        if other != divisor:
            divisors.append(other)
    return sorted(divisors)


def p_adic_valuation(n: int, prime: int) -> int:
    if prime <= 1 or not is_prime(prime):
        raise ValueError("prime must be prime")
    if n == 0:
        raise ValueError("valuation undefined for zero")
    value = abs(n)
    exponent = 0
    while value % prime == 0:
        value //= prime
        exponent += 1
    return exponent


def divisibility_results(divisor: int, values: list[int]) -> list[dict[str, object]]:
    if divisor == 0:
        raise ValueError("divisor cannot be zero")
    return [
        {
            "value": value,
            "is_divisible": value % divisor == 0,
            "quotient": None if value % divisor else value // divisor,
        }
        for value in values
    ]


def factorial_product_mod(terms: list[dict[str, int]], modulus: int) -> int:
    if modulus <= 0:
        raise ValueError("invalid modulus")
    result = 1
    for term in terms:
        if term.get("kind") == "factorial":
            n = int(term["value"])
            for value in range(1, n + 1):
                result = (result * value) % modulus
        else:
            result = (result * int(term["value"])) % modulus
    return result


def is_fermat_pseudoprime(n: int, base: int) -> bool:
    if n < 2 or is_prime(n) or math.gcd(n, base) != 1:
        return False
    return pow(base, n - 1, n) == 1


def is_euler_pseudoprime(n: int, base: int) -> bool:
    if n < 3 or n % 2 == 0 or is_prime(n) or math.gcd(n, base) != 1:
        return False
    jacobi = jacobi_symbol(base, n)
    if jacobi is None:
        return False
    target = jacobi % n
    return pow(base, (n - 1) // 2, n) == target


def jacobi_symbol(a: int, n: int) -> int | None:
    if n <= 0 or n % 2 == 0:
        return None
    a %= n
    result = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in {3, 5}:
                result = -result
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            result = -result
        a %= n
    return result if n == 1 else 0


def is_carmichael_number(n: int) -> bool:
    if n < 2 or is_prime(n):
        return False
    factors = prime_factorization(n)
    if any(exponent > 1 for _, exponent in factors):
        return False
    return all((n - 1) % (prime - 1) == 0 for prime, _ in factors)


def caesar_transform(text: str, shift: int, *, decrypt: bool = False) -> str:
    offset = (-shift) if decrypt else shift
    output: list[str] = []
    for char in text:
        upper = char.upper()
        if upper not in ALPHABET_INDEX:
            output.append(char)
            continue
        idx = (ALPHABET_INDEX[upper] + offset) % 26
        mapped = ALPHABET[idx]
        output.append(mapped if char.isupper() else mapped.lower())
    return "".join(output)


def affine_transform(text: str, a: int, b: int, *, decrypt: bool = False) -> str:
    if math.gcd(a, 26) != 1:
        raise ValueError("a must be invertible mod 26")
    inverse = mod_inverse(a, 26)
    assert inverse is not None
    output: list[str] = []
    for char in text:
        upper = char.upper()
        if upper not in ALPHABET_INDEX:
            output.append(char)
            continue
        idx = ALPHABET_INDEX[upper]
        mapped_idx = (inverse * (idx - b)) % 26 if decrypt else (a * idx + b) % 26
        mapped = ALPHABET[mapped_idx]
        output.append(mapped if char.isupper() else mapped.lower())
    return "".join(output)


def vigenere_transform(text: str, key: str, *, decrypt: bool = False) -> str:
    clean_key = normalize_text_token(key)
    if not clean_key:
        raise ValueError("empty key")
    output: list[str] = []
    key_index = 0
    for char in text:
        upper = char.upper()
        if upper not in ALPHABET_INDEX:
            output.append(char)
            continue
        shift = ALPHABET_INDEX[clean_key[key_index % len(clean_key)]]
        if decrypt:
            shift = -shift
        idx = (ALPHABET_INDEX[upper] + shift) % 26
        mapped = ALPHABET[idx]
        output.append(mapped if char.isupper() else mapped.lower())
        key_index += 1
    return "".join(output)


def vernam_transform_bits(bitstring: str, keystream: str) -> str:
    clean_bits = re.sub(r"[^01]", "", bitstring)
    clean_key = re.sub(r"[^01]", "", keystream)
    if not clean_bits or len(clean_bits) != len(clean_key):
        raise ValueError("bitstring and keystream must have equal positive length")
    return "".join("1" if left != right else "0" for left, right in zip(clean_bits, clean_key))


def autokey_encrypt(text: str, seed: str) -> dict[str, object]:
    token = normalize_text_token(text)
    seed_token = normalize_text_token(seed)
    if not token or len(seed_token) != 1:
        raise ValueError("autokey requires one seed letter and non-empty plaintext")
    keystream = seed_token + token[:-1]
    ciphertext = []
    for plain_char, key_char in zip(token, keystream):
        idx = (ALPHABET_INDEX[plain_char] + ALPHABET_INDEX[key_char]) % 26
        ciphertext.append(ALPHABET[idx])
    return {"plaintext": token, "seed": seed_token, "keystream": keystream, "ciphertext": "".join(ciphertext)}


def autokey_decrypt(ciphertext: str, seed: str) -> dict[str, object]:
    token = normalize_text_token(ciphertext)
    seed_token = normalize_text_token(seed)
    if not token or len(seed_token) != 1:
        raise ValueError("autokey requires one seed letter and non-empty ciphertext")
    plaintext_chars: list[str] = []
    key_char = seed_token[0]
    keystream_chars = [key_char]
    for cipher_char in token:
        idx = (ALPHABET_INDEX[cipher_char] - ALPHABET_INDEX[key_char]) % 26
        plain_char = ALPHABET[idx]
        plaintext_chars.append(plain_char)
        key_char = plain_char
        keystream_chars.append(key_char)
    return {
        "ciphertext": token,
        "seed": seed_token,
        "keystream": "".join(keystream_chars[:-1]),
        "plaintext": "".join(plaintext_chars),
    }


def _matrix_inverse_mod(matrix_values: list[list[int]], modulus: int) -> list[list[int]] | None:
    size = len(matrix_values)
    if size == 0 or any(len(row) != size for row in matrix_values):
        raise ValueError("matrix must be non-empty and square")
    working = [
        [entry % modulus for entry in row] + [1 if row_index == idx else 0 for idx in range(size)]
        for row_index, row in enumerate(matrix_values)
    ]
    for column in range(size):
        pivot_row = None
        pivot_inverse = None
        for row_index in range(column, size):
            inverse = mod_inverse(working[row_index][column], modulus)
            if inverse is not None:
                pivot_row = row_index
                pivot_inverse = inverse
                break
        if pivot_row is None or pivot_inverse is None:
            return None
        if pivot_row != column:
            working[column], working[pivot_row] = working[pivot_row], working[column]
        working[column] = [(value * pivot_inverse) % modulus for value in working[column]]
        for row_index in range(size):
            if row_index == column:
                continue
            factor = working[row_index][column] % modulus
            if factor == 0:
                continue
            working[row_index] = [
                (working[row_index][idx] - factor * working[column][idx]) % modulus
                for idx in range(2 * size)
            ]
    return [row[size:] for row in working]


def _matrix_multiply_mod(left: list[list[int]], right: list[list[int]], modulus: int) -> list[list[int]]:
    rows = len(left)
    shared = len(right)
    cols = len(right[0])
    return [
        [sum(left[row][k] * right[k][col] for k in range(shared)) % modulus for col in range(cols)]
        for row in range(rows)
    ]


def _text_blocks(text: str, size: int) -> list[str]:
    token = normalize_text_token(text)
    if not token:
        raise ValueError("empty text")
    while len(token) % size != 0:
        token += "X"
    return [token[index : index + size] for index in range(0, len(token), size)]


def _block_to_vector(block: str) -> list[int]:
    return [ALPHABET_INDEX[ch] for ch in block]


def _vector_to_block(vector: list[int]) -> str:
    return "".join(ALPHABET[value % 26] for value in vector)


def hill_transform(text: str, matrix_values: list[list[int]], *, decrypt: bool = False) -> dict[str, object]:
    size = len(matrix_values)
    if size == 0 or any(len(row) != size for row in matrix_values):
        raise ValueError("matrix must be square")
    working_matrix = _matrix_inverse_mod(matrix_values, 26) if decrypt else [[entry % 26 for entry in row] for row in matrix_values]
    if working_matrix is None:
        raise ValueError("matrix not invertible mod 26")
    blocks = _text_blocks(text, size)
    transformed_blocks = []
    for block in blocks:
        vector = _block_to_vector(block)
        mapped = [sum(working_matrix[row][col] * vector[col] for col in range(size)) % 26 for row in range(size)]
        transformed_blocks.append(_vector_to_block(mapped))
    return {
        "matrix": [[entry % 26 for entry in row] for row in matrix_values],
        "block_size": size,
        "blocks": blocks,
        "result_blocks": transformed_blocks,
        "ciphertext" if not decrypt else "plaintext": "".join(transformed_blocks),
    }


def recover_hill_key(plaintext_blocks: list[str], ciphertext_blocks: list[str]) -> dict[str, object]:
    if len(plaintext_blocks) != len(ciphertext_blocks) or not plaintext_blocks:
        raise ValueError("plaintext/ciphertext block lists must have equal positive length")
    size = len(plaintext_blocks[0])
    if len(plaintext_blocks) != size:
        raise ValueError("need exactly n linearly independent blocks to recover an n x n key")
    if any(len(block) != size for block in plaintext_blocks + ciphertext_blocks):
        raise ValueError("all blocks must have the same size")
    plain_matrix = [[ALPHABET_INDEX[plaintext_blocks[col][row]] for col in range(size)] for row in range(size)]
    cipher_matrix = [[ALPHABET_INDEX[ciphertext_blocks[col][row]] for col in range(size)] for row in range(size)]
    inverse_plain = _matrix_inverse_mod(plain_matrix, 26)
    if inverse_plain is None:
        raise ValueError("plaintext block matrix is not invertible mod 26")
    matrix_values = _matrix_multiply_mod(cipher_matrix, inverse_plain, 26)
    return {"matrix": matrix_values, "block_size": size}


def hill_fixed_points(matrix_values: list[list[int]]) -> dict[str, object]:
    size = len(matrix_values)
    if size == 0 or any(len(row) != size for row in matrix_values):
        raise ValueError("matrix must be square")
    fixed_blocks: list[str] = []
    limit = 26**size
    for value in range(limit):
        digits = []
        remainder = value
        for _ in range(size):
            remainder, digit = divmod(remainder, 26)
            digits.append(digit)
        vector = list(reversed(digits))
        mapped = [sum(matrix_values[row][col] * vector[col] for col in range(size)) % 26 for row in range(size)]
        if mapped == vector:
            fixed_blocks.append(_vector_to_block(vector))
    return {"count": len(fixed_blocks), "fixed_blocks": fixed_blocks}


def index_table(modulus: int, base: int) -> list[list[int]]:
    if modulus <= 1 or math.gcd(base, modulus) != 1:
        raise ValueError("invalid modulus/base")
    table: list[list[int]] = []
    seen: set[int] = set()
    value = 1 % modulus
    exponent = 0
    while value not in seen:
        seen.add(value)
        table.append([value, exponent])
        value = (value * base) % modulus
        exponent += 1
    return table


def discrete_log_bruteforce(target: int, base: int, modulus: int) -> int | None:
    if modulus <= 1 or math.gcd(base, modulus) != 1:
        return None
    table = index_table(modulus, base)
    for residue, exponent in table:
        if residue == target % modulus:
            return exponent
    return None


def solve_axk_eq_c_mod_m(a: int, k: int, c: int, modulus: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    return [x for x in range(modulus) if (a * pow(x, k, modulus) - c) % modulus == 0]


def admissible_values_for_axk_eq_rhs(modulus: int, k: int, rhs: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    values = []
    for a in range(1, modulus):
        if solve_axk_eq_c_mod_m(a, k, rhs, modulus):
            values.append(a)
    return values


def exponential_fixed_points(base: int, modulus: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    return [x for x in range(modulus) if pow(base, x, modulus) == x % modulus]


def self_power_fixed_points(modulus: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    return [x for x in range(modulus) if pow(x, x, modulus) == x % modulus]


def text_to_two_digit_codes(text: str) -> str:
    token = re.sub(r"[^A-Z]", "", text.upper())
    return "".join(f"{ALPHABET_INDEX[ch]:02d}" for ch in token)


def two_digit_codes_to_text(digits: str) -> str:
    token = re.sub(r"[^0-9]", "", digits)
    if len(token) % 2 != 0:
        raise ValueError("digit string length must be even")
    letters: list[str] = []
    for index in range(0, len(token), 2):
        value = int(token[index : index + 2])
        if not 0 <= value < 26:
            raise ValueError("digit pair out of alphabet range")
        letters.append(ALPHABET[value])
    return "".join(letters)


def exponentiation_cipher_block_width(prime: int) -> int:
    width = len(str(prime - 1))
    if width % 2 == 1:
        width -= 1
    return max(width, 2)


def exponentiation_cipher_encrypt(text: str, prime: int, exponent: int) -> dict[str, object]:
    if prime <= 2:
        raise ValueError("prime must be at least 3")
    block_width = exponentiation_cipher_block_width(prime)
    numeric = text_to_two_digit_codes(text)
    padded_numeric = numeric
    while len(padded_numeric) % block_width != 0:
        padded_numeric += "23"  # X padding
    plaintext_blocks = [padded_numeric[index : index + block_width] for index in range(0, len(padded_numeric), block_width)]
    ciphertext_blocks = [f"{pow(int(block), exponent, prime):0{block_width}d}" for block in plaintext_blocks]
    return {
        "block_width": block_width,
        "plaintext_numeric": numeric,
        "padded_plaintext_numeric": padded_numeric,
        "plaintext_blocks": plaintext_blocks,
        "ciphertext_blocks": ciphertext_blocks,
        "ciphertext": "".join(ciphertext_blocks),
    }


def exponentiation_cipher_decrypt(ciphertext: str, prime: int, exponent: int) -> dict[str, object]:
    if prime <= 2:
        raise ValueError("prime must be at least 3")
    block_width = exponentiation_cipher_block_width(prime)
    token = re.sub(r"[^0-9]", "", ciphertext)
    if not token or len(token) % block_width != 0:
        raise ValueError("ciphertext length must be a multiple of the block width")
    decrypt_exponent = mod_inverse(exponent, prime - 1)
    if decrypt_exponent is None:
        raise ValueError("encryption exponent is not invertible modulo p-1")
    ciphertext_blocks = [token[index : index + block_width] for index in range(0, len(token), block_width)]
    plaintext_blocks = [f"{pow(int(block), decrypt_exponent, prime):0{block_width}d}" for block in ciphertext_blocks]
    plaintext_numeric = "".join(plaintext_blocks)
    return {
        "block_width": block_width,
        "decrypt_exponent": decrypt_exponent,
        "ciphertext_blocks": ciphertext_blocks,
        "plaintext_blocks": plaintext_blocks,
        "plaintext_numeric": plaintext_numeric,
        "plaintext": two_digit_codes_to_text(plaintext_numeric),
    }


def english_score(text: str) -> float:
    token = normalize_text_token(text)
    if not token:
        return float("-inf")
    counts = Counter(token)
    total = len(token)
    chi_square = 0.0
    for char in ALPHABET:
        observed = counts.get(char, 0)
        expected = ENGLISH_FREQUENCIES[char] * total / 100.0
        if expected:
            chi_square += ((observed - expected) ** 2) / expected
    common_bonus = sum(text.upper().count(word) for word in ["THE", "AND", "ING", "ION", "ED", "TO", "OF"])
    return common_bonus * 10 - chi_square


def crack_caesar(ciphertext: str) -> dict[str, object]:
    candidates = []
    for shift in range(26):
        plaintext = caesar_transform(ciphertext, shift, decrypt=True)
        candidates.append({"shift": shift, "plaintext": plaintext, "score": english_score(plaintext)})
    return max(candidates, key=lambda item: item["score"])


def caesar_bruteforce(ciphertext: str, *, limit: int | None = None) -> list[dict[str, object]]:
    candidates = []
    for shift in range(26):
        plaintext = caesar_transform(ciphertext, shift, decrypt=True)
        candidates.append({"shift": shift, "plaintext": plaintext, "score": english_score(plaintext)})
    candidates.sort(key=lambda item: (-float(item["score"]), item["shift"]))
    return candidates if limit is None else candidates[:limit]


def crack_affine(ciphertext: str) -> dict[str, object]:
    candidates = []
    for a in range(1, 26):
        if math.gcd(a, 26) != 1:
            continue
        for b in range(26):
            plaintext = affine_transform(ciphertext, a, b, decrypt=True)
            candidates.append({"a": a, "b": b, "plaintext": plaintext, "score": english_score(plaintext)})
    return max(candidates, key=lambda item: item["score"])


def affine_bruteforce(ciphertext: str, *, limit: int | None = None) -> list[dict[str, object]]:
    candidates = []
    for a in range(1, 26):
        if math.gcd(a, 26) != 1:
            continue
        for b in range(26):
            plaintext = affine_transform(ciphertext, a, b, decrypt=True)
            candidates.append({"a": a, "b": b, "plaintext": plaintext, "score": english_score(plaintext)})
    candidates.sort(key=lambda item: (-float(item["score"]), item["a"], item["b"]))
    return candidates if limit is None else candidates[:limit]


def frequency_profile(text: str) -> list[list[object]]:
    token = normalize_text_token(text)
    total = len(token) or 1
    counts = Counter(token)
    ranking = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return [[char, count, round(count / total, 4)] for char, count in ranking]


def kasiski_key_length_candidates(ciphertext: str, *, min_size: int = 3, max_size: int = 5, max_key_length: int = 12) -> list[int]:
    token = normalize_text_token(ciphertext)
    distances: Counter[int] = Counter()
    for size in range(min_size, max_size + 1):
        positions: dict[str, list[int]] = {}
        for index in range(0, len(token) - size + 1):
            gram = token[index : index + size]
            positions.setdefault(gram, []).append(index)
        for offsets in positions.values():
            if len(offsets) < 2:
                continue
            for left, right in zip(offsets, offsets[1:]):
                distance = right - left
                for divisor in range(2, min(distance, max_key_length) + 1):
                    if distance % divisor == 0:
                        distances[divisor] += 1
    ranked = [length for length, _ in distances.most_common()]
    if 1 not in ranked:
        ranked.append(1)
    return ranked[: max_key_length or len(ranked)]


def recover_vigenere_key(ciphertext: str, *, max_key_length: int = 12) -> dict[str, object]:
    token = normalize_text_token(ciphertext)
    if len(token) < 4:
        raise ValueError("ciphertext too short")
    candidate_lengths = kasiski_key_length_candidates(token, max_key_length=max_key_length)
    if not candidate_lengths:
        candidate_lengths = list(range(1, min(max_key_length, len(token)) + 1))
    best_result: dict[str, object] | None = None
    for key_length in candidate_lengths:
        key_chars: list[str] = []
        for column_index in range(key_length):
            column = token[column_index::key_length]
            best_shift = 0
            best_score = float("-inf")
            for shift in range(26):
                plaintext_column = caesar_transform(column, shift, decrypt=True)
                score = english_score(plaintext_column)
                if score > best_score:
                    best_shift = shift
                    best_score = score
            key_chars.append(ALPHABET[best_shift])
        key = "".join(key_chars)
        plaintext = vigenere_transform(token, key, decrypt=True)
        score = english_score(plaintext)
        candidate = {
            "key": key,
            "key_length": key_length,
            "plaintext": plaintext,
            "score": score,
            "candidate_key_lengths": candidate_lengths,
        }
        if best_result is None or float(candidate["score"]) > float(best_result["score"]):
            best_result = candidate
    assert best_result is not None
    return best_result


def pm1_index(modulus: int, stride: int) -> int | None:
    if modulus <= 1 or math.gcd(stride, modulus) != 1:
        return None
    value = stride % modulus
    for exponent in range(1, euler_phi(modulus) + 1):
        if value in {1 % modulus, (-1) % modulus}:
            return exponent
        value = (value * stride) % modulus
    return None


def best_pm1_strides(modulus: int) -> dict[str, object]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    best_value = -1
    best_strides: list[int] = []
    for stride in range(1, modulus):
        if math.gcd(stride, modulus) != 1:
            continue
        index = pm1_index(modulus, stride)
        if index is None:
            continue
        if index > best_value:
            best_value = index
            best_strides = [stride]
        elif index == best_value:
            best_strides.append(stride)
    return {"max_pm1_index": best_value, "best_strides": best_strides}


def cable_design(modulus: int) -> dict[str, object]:
    result = best_pm1_strides(modulus)
    stride = result["best_strides"][0]
    mapping = [[position, 1 + ((position - 1) * stride) % modulus] for position in range(1, modulus + 1)]
    return {"modulus": modulus, "stride": stride, "max_pm1_index": result["max_pm1_index"], "mapping": mapping}


def solve_quadratic_congruence(a: int, b: int, c: int, modulus: int) -> list[int]:
    if modulus <= 0:
        raise ValueError("invalid modulus")
    return [x for x in range(modulus) if (a * x * x + b * x + c) % modulus == 0]


def primitive_pythagorean_triples_up_to(bound: int) -> list[list[int]]:
    triples: list[list[int]] = []
    max_m = int(math.isqrt(bound * 2)) + 2
    for m in range(2, max_m + 1):
        for n in range(1, m):
            if (m - n) % 2 == 0 or math.gcd(m, n) != 1:
                continue
            a = m * m - n * n
            b = 2 * m * n
            c = m * m + n * n
            if c > bound:
                continue
            triples.append(sorted([a, b]) + [c])
    return sorted(triples, key=lambda triple: (triple[2], triple[0], triple[1]))


def all_pythagorean_triples_up_to(bound: int) -> list[list[int]]:
    triples: set[tuple[int, int, int]] = set()
    for triple in primitive_pythagorean_triples_up_to(bound):
        multiplier = 1
        while multiplier * triple[2] <= bound:
            a, b, c = [multiplier * value for value in triple]
            triples.add(tuple(sorted([a, b]) + [c]))
            multiplier += 1
    return [list(triple) for triple in sorted(triples, key=lambda item: (item[2], item[0], item[1]))]


def part_of_pythagorean_triple(n: int) -> bool:
    return n > 2


def two_square_representations(n: int) -> list[list[int]]:
    if n < 0:
        raise ValueError("n must be non-negative")
    representations: list[list[int]] = []
    for a in range(int(math.isqrt(n)), -1, -1):
        remainder = n - a * a
        b = int(math.isqrt(remainder))
        if b * b == remainder and b <= a:
            representations.append([a, b])
    return representations


def two_square_representation(n: int) -> list[int] | None:
    representations = two_square_representations(n)
    return None if not representations else representations[0]


def three_square_representation(n: int) -> list[int] | None:
    if n < 0:
        raise ValueError("n must be non-negative")
    for a in range(int(math.isqrt(n)), -1, -1):
        remainder = n - a * a
        pair = two_square_representation(remainder)
        if pair is not None:
            return [a, pair[0], pair[1]]
    return None


def four_square_representation(n: int) -> list[int] | None:
    if n < 0:
        raise ValueError("n must be non-negative")
    for a in range(int(math.isqrt(n)), -1, -1):
        remainder = n - a * a
        triple = three_square_representation(remainder)
        if triple is not None:
            return [a, *triple]
    return None


def gaussian_add(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return (a[0] + b[0], a[1] + b[1])


def gaussian_sub(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return (a[0] - b[0], a[1] - b[1])


def gaussian_mul(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def gaussian_pow(value: tuple[int, int], exponent: int) -> tuple[int, int]:
    result = (1, 0)
    factor = value
    power = exponent
    while power > 0:
        if power % 2 == 1:
            result = gaussian_mul(result, factor)
        factor = gaussian_mul(factor, factor)
        power //= 2
    return result


def gaussian_conjugate(value: tuple[int, int]) -> tuple[int, int]:
    return (value[0], -value[1])


def gaussian_norm(value: tuple[int, int]) -> int:
    return value[0] * value[0] + value[1] * value[1]


def gaussian_divides(alpha: tuple[int, int], beta: tuple[int, int]) -> tuple[bool, tuple[int, int] | None]:
    norm = gaussian_norm(alpha)
    if norm == 0:
        return False, None
    product_value = gaussian_mul(beta, gaussian_conjugate(alpha))
    if product_value[0] % norm != 0 or product_value[1] % norm != 0:
        return False, None
    return True, (product_value[0] // norm, product_value[1] // norm)


def _nearest_integer_half_toward_zero(value: Fraction) -> int:
    lower = math.floor(value)
    upper = math.ceil(value)
    lower_distance = value - lower
    upper_distance = upper - value
    if lower_distance < upper_distance:
        return lower
    if upper_distance < lower_distance:
        return upper
    return int(value)


def gaussian_division_with_remainder(alpha: tuple[int, int], beta: tuple[int, int]) -> dict[str, list[int]]:
    norm = gaussian_norm(beta)
    if norm == 0:
        raise ValueError("cannot divide by zero Gaussian integer")
    numerator = gaussian_mul(alpha, gaussian_conjugate(beta))
    real_q = Fraction(numerator[0], norm)
    imag_q = Fraction(numerator[1], norm)
    quotient = (_nearest_integer_half_toward_zero(real_q), _nearest_integer_half_toward_zero(imag_q))
    remainder = gaussian_sub(alpha, gaussian_mul(beta, quotient))
    return {"quotient": list(quotient), "remainder": list(remainder), "remainder_norm": gaussian_norm(remainder)}


def gaussian_gcd(alpha: tuple[int, int], beta: tuple[int, int]) -> dict[str, object]:
    a = alpha
    b = beta
    steps: list[dict[str, object]] = []
    while b != (0, 0):
        division = gaussian_division_with_remainder(a, b)
        steps.append(
            {
                "dividend": list(a),
                "divisor": list(b),
                "quotient": division["quotient"],
                "remainder": division["remainder"],
            }
        )
        a, b = b, (division["remainder"][0], division["remainder"][1])
    return {"gcd": list(a), "norm": gaussian_norm(a), "steps": steps}


def gaussian_lattice(alpha: tuple[int, int]) -> list[list[int]]:
    a, b = alpha
    return [[a, -b], [b, a]]


def is_gaussian_unit(value: tuple[int, int]) -> bool:
    return gaussian_norm(value) == 1


def is_gaussian_prime(value: tuple[int, int]) -> bool:
    a, b = value
    if a == 0 and b == 0:
        return False
    if a == 0 or b == 0:
        p = abs(a or b)
        return is_prime(p) and p % 4 == 3
    return is_prime(gaussian_norm(value))


def gaussian_associates(value: tuple[int, int]) -> list[list[int]]:
    a, b = value
    associates = {(a, b), (-a, -b), (-b, a), (b, -a)}
    return [list(item) for item in sorted(associates)]


def canonical_gaussian_associate(value: tuple[int, int]) -> tuple[int, int]:
    candidates = [tuple(entry) for entry in gaussian_associates(value)]
    return min(candidates, key=lambda pair: (abs(pair[0]) + abs(pair[1]), -pair[0], -pair[1]))


def gaussian_factorization(value: tuple[int, int]) -> list[list[int]]:
    remainder = value
    factors: list[list[int]] = []
    while not is_gaussian_unit(remainder) and not is_gaussian_prime(remainder):
        norm = gaussian_norm(remainder)
        found = False
        bound = int(math.isqrt(norm)) + 1
        for a, b in product(range(-bound, bound + 1), repeat=2):
            candidate = (a, b)
            if candidate == (0, 0) or is_gaussian_unit(candidate):
                continue
            if not is_gaussian_prime(candidate):
                continue
            divides, quotient = gaussian_divides(candidate, remainder)
            if divides and quotient is not None:
                factors.append([candidate[0], candidate[1]])
                remainder = quotient
                found = True
                break
        if not found:
            break
    factors.append([remainder[0], remainder[1]])
    return factors


def gaussian_divisor_count(value: tuple[int, int]) -> int:
    factors = [
        canonical_gaussian_associate((entry[0], entry[1]))
        for entry in gaussian_factorization(value)
        if gaussian_norm((entry[0], entry[1])) != 1
    ]
    exponent_counts = Counter(factors)
    total = 4
    for exponent in exponent_counts.values():
        total *= exponent + 1
    return total


def pell_minimal_solution(d: int) -> list[int] | None:
    if d <= 0 or int(math.isqrt(d)) ** 2 == d:
        return None
    m = 0
    denom = 1
    a0 = int(math.isqrt(d))
    a = a0
    num1, num = 1, a
    den1, den = 0, 1
    while num * num - d * den * den != 1:
        m = denom * a - m
        denom = (d - m * m) // denom
        a = (a0 + m) // denom
        num1, num = num, a * num + num1
        den1, den = den, a * den + den1
    return [num, den]


def pell_solutions_for_rhs(d: int, rhs: int, *, count: int | None = None, y_limit: int = 50000) -> list[list[int]]:
    if d <= 0 or int(math.isqrt(d)) ** 2 == d:
        return []
    solutions: list[list[int]] = []
    for y in range(1, y_limit + 1):
        x2 = d * y * y + rhs
        if x2 <= 0:
            continue
        x = int(math.isqrt(x2))
        if x * x == x2:
            solutions.append([x, y])
            if count is not None and len(solutions) >= count:
                break
    return solutions


def binary_quadratic_solutions(a: int, b: int, c: int, *, relation: str, positive_only: bool = True) -> list[list[int]]:
    if a <= 0 or b <= 0:
        raise ValueError("a and b must be positive")
    solutions: set[tuple[int, int]] = set()
    x_start = 1 if positive_only else 0
    y_start = 1 if positive_only else 0
    if relation == "plus":
        x_bound = int(math.isqrt(max(c, 0) // a if c >= 0 else 0)) + 1
        y_bound = int(math.isqrt(max(c, 0) // b if c >= 0 else 0)) + 1
    elif relation == "difference":
        x_bound = max(200, int(math.isqrt(abs(c) + a * b * 200)) + 1)
        y_bound = x_bound
    else:
        raise ValueError("invalid relation")
    for x in range(x_start, x_bound + 1):
        for y in range(y_start, y_bound + 1):
            value = a * x * x + b * y * y if relation == "plus" else a * x * x - b * y * y
            if value == c:
                solutions.add((x, y))
    return [list(solution) for solution in sorted(solutions)]


def conic_solutions_x2_plus_dy2_eq_z2(d: int, bound: int) -> list[list[int]]:
    solutions: set[tuple[int, int, int]] = set()
    for x in range(1, bound + 1):
        for y in range(1, bound + 1):
            z2 = x * x + d * y * y
            z = int(math.isqrt(z2))
            if z * z == z2 and z <= bound:
                solutions.add((x, y, z))
    return [list(item) for item in sorted(solutions, key=lambda triple: (triple[2], triple[0], triple[1]))]
