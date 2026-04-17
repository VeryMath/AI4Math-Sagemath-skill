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
    primitive_roots,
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


def matrix_product_mod(left: list[list[int]], right: list[list[int]], modulus: int) -> list[list[int]]:
    if modulus <= 0:
        raise ValueError("invalid modulus")
    if not left or not right:
        raise ValueError("empty matrix")
    if any(not row for row in left + right):
        raise ValueError("empty matrix row")
    left_cols = len(left[0])
    right_rows = len(right)
    right_cols = len(right[0])
    if any(len(row) != left_cols for row in left):
        raise ValueError("irregular left matrix")
    if any(len(row) != right_cols for row in right):
        raise ValueError("irregular right matrix")
    if left_cols != right_rows:
        raise ValueError("matrix dimensions do not align")
    return _matrix_multiply_mod(left, right, modulus)


def matrix_power_mod(matrix_values: list[list[int]], exponent: int, modulus: int) -> list[list[int]]:
    if exponent < 0:
        raise ValueError("negative exponent")
    if modulus <= 0:
        raise ValueError("invalid modulus")
    size = len(matrix_values)
    if size == 0 or any(len(row) != size for row in matrix_values):
        raise ValueError("matrix must be non-empty and square")
    result = [[1 if row == col else 0 for col in range(size)] for row in range(size)]
    base = [[entry % modulus for entry in row] for row in matrix_values]
    power = exponent
    while power:
        if power & 1:
            result = _matrix_multiply_mod(result, base, modulus)
        base = _matrix_multiply_mod(base, base, modulus)
        power >>= 1
    return result


def matrix_inverse_mod(matrix_values: list[list[int]], modulus: int) -> list[list[int]] | None:
    if modulus <= 0:
        raise ValueError("invalid modulus")
    return _matrix_inverse_mod(matrix_values, modulus)


def matrix_vector_product_mod(matrix_values: list[list[int]], vector: list[int], modulus: int) -> list[int]:
    if modulus <= 0:
        raise ValueError("invalid modulus")
    if not matrix_values or any(len(row) != len(vector) for row in matrix_values):
        raise ValueError("matrix/vector dimensions do not align")
    return [sum(row[col] * vector[col] for col in range(len(vector))) % modulus for row in matrix_values]


def solve_linear_system_mod(coefficients: list[list[int]], rhs: list[int], modulus: int) -> dict[str, object]:
    if modulus <= 0:
        raise ValueError("invalid modulus")
    if not coefficients or any(not row for row in coefficients):
        raise ValueError("empty coefficient matrix")
    column_count = len(coefficients[0])
    if any(len(row) != column_count for row in coefficients):
        raise ValueError("irregular coefficient matrix")
    if len(rhs) != len(coefficients):
        raise ValueError("rhs length mismatch")

    inverse = None
    if len(coefficients) == column_count:
        inverse = _matrix_inverse_mod(coefficients, modulus)
    if inverse is not None:
        solution = matrix_vector_product_mod(inverse, rhs, modulus)
        return {
            "solution_count": 1,
            "solutions": [solution],
            "has_unique_solution": True,
            "used_matrix_inverse": True,
        }

    search_space = modulus ** column_count
    if search_space > 250000:
        raise ValueError("search_space_too_large")
    solutions: list[list[int]] = []
    for candidate in product(range(modulus), repeat=column_count):
        if all(sum(coefficients[row][col] * candidate[col] for col in range(column_count)) % modulus == rhs[row] % modulus for row in range(len(rhs))):
            solutions.append(list(candidate))
    return {
        "solution_count": len(solutions),
        "solutions": solutions,
        "has_unique_solution": len(solutions) == 1,
        "used_matrix_inverse": False,
    }


def matrix_involution_certificate(matrix_values: list[list[int]], modulus: int) -> dict[str, object]:
    square = matrix_power_mod(matrix_values, 2, modulus)
    size = len(matrix_values)
    identity = [[1 if row == col else 0 for col in range(size)] for row in range(size)]
    return {
        "square": square,
        "identity": identity,
        "is_involution": square == identity,
    }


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


def rhs_values_for_axk(a: int, k: int, modulus: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    return sorted({(a * pow(x, k, modulus)) % modulus for x in range(modulus)})


def _distinct_prime_factors(n: int) -> list[int]:
    return [prime for prime, _ in prime_factorization(n)]


def lucas_primality_certificate(n: int, base: int) -> dict[str, object]:
    if n <= 2:
        raise ValueError("invalid n")
    factors = _distinct_prime_factors(n - 1)
    fermat_residue = pow(base, n - 1, n)
    checks = []
    obligations_satisfied = fermat_residue == 1
    for prime in factors:
        residue = pow(base, (n - 1) // prime, n)
        gcd_value = math.gcd(residue - 1, n)
        obligations_satisfied = obligations_satisfied and gcd_value == 1 and residue % n != 1
        checks.append({"prime_factor": prime, "residue": residue, "gcd": gcd_value})
    return {
        "n": n,
        "base": base,
        "n_minus_one_factors": factors,
        "fermat_residue": fermat_residue,
        "checks": checks,
        "obligations_satisfied": obligations_satisfied,
    }


def find_lucas_primality_base(n: int, *, preferred_base: int | None = None, search_limit: int = 64) -> dict[str, object]:
    candidates = [preferred_base] if preferred_base is not None else []
    candidates.extend(base for base in range(2, search_limit + 1) if base not in candidates)
    last = None
    for base in candidates:
        if math.gcd(base, n) != 1:
            continue
        certificate = lucas_primality_certificate(n, base)
        last = certificate
        if certificate["obligations_satisfied"]:
            return certificate
    if last is None:
        raise ValueError("no_admissible_lucas_base")
    return last


def pocklington_primality_certificate(n: int, F: int, base: int) -> dict[str, object]:
    if n <= 2 or F <= 1 or (n - 1) % F != 0:
        raise ValueError("invalid_pocklington_payload")
    R = (n - 1) // F
    factors = _distinct_prime_factors(F)
    fermat_residue = pow(base, n - 1, n)
    checks = []
    obligations_satisfied = fermat_residue == 1 and F > R
    for prime in factors:
        residue = pow(base, (n - 1) // prime, n)
        gcd_value = math.gcd(residue - 1, n)
        obligations_satisfied = obligations_satisfied and gcd_value == 1
        checks.append({"prime_factor": prime, "residue": residue, "gcd": gcd_value})
    return {
        "n": n,
        "base": base,
        "F": F,
        "R": R,
        "factor_bound_satisfied": F > R,
        "fermat_residue": fermat_residue,
        "checks": checks,
        "obligations_satisfied": obligations_satisfied,
    }


def find_pocklington_primality_base(n: int, F: int, *, preferred_base: int | None = None, search_limit: int = 64) -> dict[str, object]:
    candidates = [preferred_base] if preferred_base is not None else []
    candidates.extend(base for base in range(2, search_limit + 1) if base not in candidates)
    last = None
    for base in candidates:
        if math.gcd(base, n) != 1:
            continue
        certificate = pocklington_primality_certificate(n, F, base)
        last = certificate
        if certificate["obligations_satisfied"]:
            return certificate
    if last is None:
        raise ValueError("no_admissible_pocklington_base")
    return last


def proth_primality_certificate(n: int, base: int) -> dict[str, object]:
    if n <= 2 or n % 2 == 0:
        raise ValueError("invalid_proth_payload")
    odd_part = n - 1
    power_of_two = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        power_of_two += 1
    residue = pow(base, (n - 1) // 2, n)
    shape_ok = odd_part % 2 == 1 and odd_part < (1 << power_of_two)
    obligations_satisfied = shape_ok and residue == (n - 1) % n
    return {
        "n": n,
        "base": base,
        "odd_part": odd_part,
        "power_of_two": power_of_two,
        "shape_ok": shape_ok,
        "residue": residue,
        "obligations_satisfied": obligations_satisfied,
    }


def find_proth_primality_base(n: int, *, preferred_base: int | None = None, search_limit: int = 64) -> dict[str, object]:
    candidates = [preferred_base] if preferred_base is not None else []
    candidates.extend(base for base in range(2, search_limit + 1) if base not in candidates)
    last = None
    for base in candidates:
        if math.gcd(base, n) != 1:
            continue
        certificate = proth_primality_certificate(n, base)
        last = certificate
        if certificate["obligations_satisfied"]:
            return certificate
    if last is None:
        raise ValueError("no_admissible_proth_base")
    return last


def exponential_fixed_points(base: int, modulus: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    return [x for x in range(modulus) if pow(base, x, modulus) == x % modulus]


def self_power_fixed_points(modulus: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    return [x for x in range(modulus) if pow(x, x, modulus) == x % modulus]


def polynomial_value(coefficients: list[int], x: int, modulus: int | None = None) -> int:
    value = 0
    for coefficient in coefficients:
        value = value * x + coefficient
        if modulus is not None:
            value %= modulus
    return value if modulus is None else value % modulus


def polynomial_roots_mod(coefficients: list[int], modulus: int) -> list[int]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    return [x for x in range(modulus) if polynomial_value(coefficients, x, modulus) == 0]


def lagrange_interpolation_value(points: list[list[int]], x: int, modulus: int) -> int:
    if modulus <= 1 or not points:
        raise ValueError("invalid interpolation payload")
    total = 0
    normalized_points = [(int(xj) % modulus, int(yj) % modulus) for xj, yj in points]
    for index, (xj, yj) in enumerate(normalized_points):
        numerator = 1
        denominator = 1
        for other_index, (xi, _) in enumerate(normalized_points):
            if other_index == index:
                continue
            numerator = (numerator * (x - xi)) % modulus
            denominator = (denominator * (xj - xi)) % modulus
        inverse = mod_inverse(denominator % modulus, modulus)
        if inverse is None:
            raise ValueError("non_invertible_lagrange_denominator")
        total = (total + yj * numerator * inverse) % modulus
    return total


def threshold_secret_shares(coefficients: list[int], modulus: int, x_values: list[int]) -> list[list[int]]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    return [[int(x), polynomial_value(coefficients, int(x), modulus)] for x in x_values]


def threshold_secret_recover(points: list[list[int]], modulus: int) -> int:
    return lagrange_interpolation_value(points, 0, modulus)


def carmichael_lambda(n: int) -> int:
    if n <= 0:
        raise ValueError("invalid n")
    if n == 1:
        return 1
    components: list[int] = []
    for prime, exponent in prime_factorization(n):
        if prime == 2:
            if exponent == 1:
                components.append(1)
            elif exponent == 2:
                components.append(2)
            else:
                components.append(1 << (exponent - 2))
        else:
            components.append((prime - 1) * (prime ** (exponent - 1)))
    return math.lcm(*components)


def lambda_table_below(limit: int) -> list[dict[str, int]]:
    if limit <= 1:
        return []
    return [{"n": n, "lambda": carmichael_lambda(n)} for n in range(1, limit)]


def _divisors(n: int) -> list[int]:
    divisors = {1}
    for prime, exponent in prime_factorization(n):
        powers = [prime**k for k in range(exponent + 1)]
        divisors = {base * power for base in divisors for power in powers}
    return sorted(divisors)


def integers_with_lambda(target_lambda: int) -> list[int]:
    if target_lambda <= 0:
        raise ValueError("invalid target_lambda")
    if target_lambda == 1:
        return [1, 2]

    candidates_by_prime: dict[int, list[tuple[int, int]]] = {2: [(2, 1), (4, 2)]}
    exponent = 3
    while (1 << (exponent - 2)) <= target_lambda:
        component = 1 << (exponent - 2)
        if target_lambda % component == 0:
            candidates_by_prime[2].append((1 << exponent, component))
        exponent += 1

    for divisor in _divisors(target_lambda):
        prime = divisor + 1
        if prime <= 2 or not is_prime(prime):
            continue
        component = prime - 1
        entries: list[tuple[int, int]] = []
        exponent = 1
        while target_lambda % component == 0:
            entries.append((prime**exponent, component))
            exponent += 1
            component *= prime
        if entries:
            candidates_by_prime[prime] = entries

    primes = sorted(candidates_by_prime)
    results: set[int] = set()

    def backtrack(index: int, current_n: int, current_lambda: int) -> None:
        if index == len(primes):
            if current_lambda == target_lambda:
                results.add(current_n)
            return
        prime = primes[index]
        backtrack(index + 1, current_n, current_lambda)
        for prime_power, component in candidates_by_prime[prime]:
            next_lambda = math.lcm(current_lambda, component)
            if target_lambda % next_lambda != 0:
                continue
            backtrack(index + 1, current_n * prime_power, next_lambda)

    backtrack(0, 1, 1)
    return sorted(results)


def power_equivalence_checks(a: int, modulus: int, pairs: list[list[int]]) -> dict[str, object]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    lambda_value = carmichael_lambda(modulus)
    checks = []
    for left, right in pairs:
        left_residue = pow(a, left, modulus)
        right_residue = pow(a, right, modulus)
        checks.append(
            {
                "left_exponent": int(left),
                "right_exponent": int(right),
                "left_residue": left_residue,
                "right_residue": right_residue,
                "same_residue": left_residue == right_residue,
                "same_exponent_class_mod_lambda": (left - right) % lambda_value == 0,
            }
        )
    return {"a": a, "modulus": modulus, "lambda": lambda_value, "checks": checks}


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


def rsa_text_block_width(modulus: int) -> int:
    digits = len(str(abs(modulus - 1)))
    width = digits if digits % 2 == 0 else digits - 1
    return max(width, 2)


def numeric_block_width_from_upper_bound(limit: int) -> int:
    if limit <= 1:
        raise ValueError("upper bound must be positive")
    digits = len(str(limit - 1))
    width = digits if digits % 2 == 0 else digits - 1
    return max(width, 2)


def factor_semiprime_trial(modulus: int) -> tuple[int, int] | None:
    if modulus <= 3:
        return None
    limit = math.isqrt(modulus)
    for candidate in range(2, limit + 1):
        if modulus % candidate == 0:
            return candidate, modulus // candidate
    return None


def rsa_private_exponent(modulus: int, exponent: int) -> dict[str, int]:
    factors = factor_semiprime_trial(modulus)
    if factors is None:
        raise ValueError("unable to factor modulus")
    p, q = factors
    phi = (p - 1) * (q - 1)
    decrypt_exponent = mod_inverse(exponent, phi)
    if decrypt_exponent is None:
        raise ValueError("public exponent not invertible modulo phi")
    return {"p": p, "q": q, "phi": phi, "d": decrypt_exponent}


def rsa_iteration_attack(modulus: int, exponent: int, ciphertext: int, *, max_steps: int | None = None) -> dict[str, object]:
    if modulus <= 1:
        raise ValueError("invalid modulus")
    limit = max_steps or (2 * modulus + 8)
    seen: dict[int, int] = {}
    orbit: list[int] = []
    current = ciphertext % modulus
    repeated = current
    for _ in range(limit):
        if current in seen:
            repeated = current
            break
        seen[current] = len(orbit)
        orbit.append(current)
        current = pow(current, exponent, modulus)
    else:
        raise ValueError("iteration_limit_exceeded")
    cycle_start = seen[repeated]
    cycle = orbit[cycle_start:]
    plaintext = orbit[-1] if orbit else ciphertext % modulus
    return {
        "ciphertext": ciphertext % modulus,
        "orbit": orbit,
        "cycle_start_index": cycle_start,
        "cycle": cycle,
        "repeated_value": repeated,
        "plaintext": plaintext,
    }


def _chunk_numeric(token: str, width: int) -> list[str]:
    if width <= 0 or len(token) % width != 0:
        raise ValueError("numeric token length must be divisible by width")
    return [token[index : index + width] for index in range(0, len(token), width)]


def rsa_signed_ciphertext(
    text: str,
    sender_modulus: int,
    sender_exponent: int,
    recipient_modulus: int,
    recipient_exponent: int,
    *,
    block_upper_bound: int | None = None,
) -> dict[str, object]:
    if sender_modulus <= 100 or recipient_modulus <= 100:
        raise ValueError("modulus too small for text encoding")
    plaintext_width = (
        numeric_block_width_from_upper_bound(block_upper_bound)
        if block_upper_bound is not None
        else rsa_text_block_width(sender_modulus)
    )
    sender_private = rsa_private_exponent(sender_modulus, sender_exponent)
    numeric = text_to_two_digit_codes(text)
    padded_numeric = numeric
    while len(padded_numeric) % plaintext_width != 0:
        padded_numeric += "23"
    plaintext_blocks = _chunk_numeric(padded_numeric, plaintext_width)
    signed_blocks = [pow(int(block), sender_private["d"], sender_modulus) for block in plaintext_blocks]
    signed_block_width = len(str(abs(sender_modulus - 1)))
    signed_numeric = "".join(f"{value:0{signed_block_width}d}" for value in signed_blocks)

    if recipient_modulus > sender_modulus:
        pre_encrypt_blocks = [str(value) for value in signed_blocks]
        pre_encrypt_block_width = signed_block_width
    else:
        pre_encrypt_block_width = rsa_text_block_width(recipient_modulus)
        while len(signed_numeric) % pre_encrypt_block_width != 0:
            signed_numeric = "0" + signed_numeric
        pre_encrypt_blocks = _chunk_numeric(signed_numeric, pre_encrypt_block_width)

    ciphertext_block_width = len(str(abs(recipient_modulus)))
    ciphertext_blocks = [
        f"{pow(int(block), recipient_exponent, recipient_modulus):0{ciphertext_block_width}d}"
        for block in pre_encrypt_blocks
    ]
    return {
        "plaintext_numeric": numeric,
        "padded_plaintext_numeric": padded_numeric,
        "plaintext_block_width": plaintext_width,
        "plaintext_blocks": plaintext_blocks,
        "sender_phi": sender_private["phi"],
        "sender_private_exponent": sender_private["d"],
        "signed_blocks": signed_blocks,
        "signed_block_width": signed_block_width,
        "signed_numeric": signed_numeric,
        "pre_encrypt_block_width": pre_encrypt_block_width,
        "pre_encrypt_blocks": pre_encrypt_blocks,
        "ciphertext_block_width": ciphertext_block_width,
        "ciphertext_blocks": ciphertext_blocks,
        "ciphertext": "".join(ciphertext_blocks),
    }


def rsa_text_encrypt(text: str, modulus: int, exponent: int) -> dict[str, object]:
    if modulus <= 100:
        raise ValueError("modulus too small for text encoding")
    plaintext_width = rsa_text_block_width(modulus)
    ciphertext_width = len(str(abs(modulus)))
    numeric = text_to_two_digit_codes(text)
    padded_numeric = numeric
    while len(padded_numeric) % plaintext_width != 0:
        padded_numeric += "23"  # X padding
    plaintext_blocks = [padded_numeric[index : index + plaintext_width] for index in range(0, len(padded_numeric), plaintext_width)]
    ciphertext_blocks = [f"{pow(int(block), exponent, modulus):0{ciphertext_width}d}" for block in plaintext_blocks]
    return {
        "plaintext_numeric": numeric,
        "padded_plaintext_numeric": padded_numeric,
        "plaintext_block_width": plaintext_width,
        "ciphertext_block_width": ciphertext_width,
        "plaintext_blocks": plaintext_blocks,
        "ciphertext_blocks": ciphertext_blocks,
        "ciphertext": "".join(ciphertext_blocks),
    }


def rsa_text_decrypt(ciphertext: str, modulus: int, exponent: int) -> dict[str, object]:
    if modulus <= 100:
        raise ValueError("modulus too small for text encoding")
    factors = factor_semiprime_trial(modulus)
    if factors is None:
        raise ValueError("unable to factor modulus")
    p, q = factors
    phi = (p - 1) * (q - 1)
    decrypt_exponent = mod_inverse(exponent, phi)
    if decrypt_exponent is None:
        raise ValueError("public exponent not invertible modulo phi")
    plaintext_width = rsa_text_block_width(modulus)
    ciphertext_width = len(str(abs(modulus)))
    token = re.sub(r"[^0-9]", "", ciphertext)
    if not token or len(token) % ciphertext_width != 0:
        raise ValueError("ciphertext length must be a multiple of ciphertext block width")
    ciphertext_blocks = [token[index : index + ciphertext_width] for index in range(0, len(token), ciphertext_width)]
    plaintext_blocks = [f"{pow(int(block), decrypt_exponent, modulus):0{plaintext_width}d}" for block in ciphertext_blocks]
    plaintext_numeric = "".join(plaintext_blocks)
    plaintext = two_digit_codes_to_text(plaintext_numeric)
    return {
        "factors": sorted([p, q]),
        "phi": phi,
        "decrypt_exponent": decrypt_exponent,
        "plaintext_block_width": plaintext_width,
        "ciphertext_block_width": ciphertext_width,
        "ciphertext_blocks": ciphertext_blocks,
        "plaintext_blocks": plaintext_blocks,
        "plaintext_numeric": plaintext_numeric,
        "plaintext": plaintext,
        "plaintext_stripped": plaintext.rstrip("X"),
    }


def rabin_text_encrypt(text: str, modulus: int, offset: int) -> dict[str, object]:
    if modulus <= 100:
        raise ValueError("modulus too small for text encoding")
    plaintext_width = rsa_text_block_width(modulus)
    ciphertext_width = len(str(abs(modulus)))
    numeric = text_to_two_digit_codes(text)
    padded_numeric = numeric
    while len(padded_numeric) % plaintext_width != 0:
        padded_numeric += "23"
    plaintext_blocks = [padded_numeric[index : index + plaintext_width] for index in range(0, len(padded_numeric), plaintext_width)]
    ciphertext_blocks = [
        f"{(int(block) * (int(block) + offset)) % modulus:0{ciphertext_width}d}"
        for block in plaintext_blocks
    ]
    return {
        "offset": offset,
        "plaintext_numeric": numeric,
        "padded_plaintext_numeric": padded_numeric,
        "plaintext_block_width": plaintext_width,
        "ciphertext_block_width": ciphertext_width,
        "plaintext_blocks": plaintext_blocks,
        "ciphertext_blocks": ciphertext_blocks,
        "ciphertext": "".join(ciphertext_blocks),
    }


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
    pair = two_square_representation(n)
    if pair is not None:
        return [pair[0], pair[1], 0]
    for a in range(int(math.isqrt(n)), -1, -1):
        remainder = n - a * a
        pair = two_square_representation(remainder)
        if pair is not None:
            return [a, pair[0], pair[1]]
    return None


def four_square_representation(n: int) -> list[int] | None:
    if n < 0:
        raise ValueError("n must be non-negative")
    triple = three_square_representation(n)
    if triple is not None:
        return [triple[0], triple[1], triple[2], 0]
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


def gaussian_equivalent(alpha: tuple[int, int], beta: tuple[int, int], modulus: tuple[int, int]) -> bool:
    return gaussian_divides(modulus, gaussian_sub(alpha, beta))[0]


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


def gaussian_division_all_pairs(alpha: tuple[int, int], beta: tuple[int, int]) -> list[dict[str, list[int] | int]]:
    norm = gaussian_norm(beta)
    if norm == 0:
        raise ValueError("cannot divide by zero Gaussian integer")
    numerator = gaussian_mul(alpha, gaussian_conjugate(beta))
    real_q = Fraction(numerator[0], norm)
    imag_q = Fraction(numerator[1], norm)
    candidates: list[tuple[int, int]] = []
    for real in range(math.floor(real_q) - 1, math.ceil(real_q) + 2):
        for imag in range(math.floor(imag_q) - 1, math.ceil(imag_q) + 2):
            candidates.append((real, imag))
    unique: dict[tuple[int, int, int, int, int], dict[str, list[int] | int]] = {}
    for quotient in candidates:
        remainder = gaussian_sub(alpha, gaussian_mul(beta, quotient))
        remainder_norm = gaussian_norm(remainder)
        if remainder_norm >= norm:
            continue
        key = (remainder_norm, quotient[0], quotient[1], remainder[0], remainder[1])
        unique[key] = {
            "quotient": [quotient[0], quotient[1]],
            "remainder": [remainder[0], remainder[1]],
            "remainder_norm": remainder_norm,
        }
    return [unique[key] for key in sorted(unique)]


def gaussian_division_pair_possible_counts() -> list[int]:
    return [1, 2, 4]


def gaussian_nearest_integer_claim_witness() -> dict[str, object]:
    return {
        "distance_bound": "把 z 写成 a+bi，则 z 与 {z} 的实部和虚部误差都不超过 1/2，且平局时朝 0 取整。",
        "norm_bound": "因此 N(z-{z}) = (Re 差)^2 + (Im 差)^2 <= 1/4 + 1/4 = 1/2。",
        "uniqueness": "若存在更近的高斯整数，则对应方格顶点会比 {z} 更接近 z，与最近整数构造矛盾。",
    }


def gaussian_unit_sum_product_solutions() -> list[dict[str, list[int]]]:
    units = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    solutions: list[dict[str, list[int]]] = []
    for alpha in units:
        for beta in units:
            for gamma in units:
                if gaussian_mul(gaussian_mul(alpha, beta), gamma) != (1, 0):
                    continue
                if gaussian_add(gaussian_add(alpha, beta), gamma) != (1, 0):
                    continue
                solutions.append(
                    {
                        "alpha": [alpha[0], alpha[1]],
                        "beta": [beta[0], beta[1]],
                        "gamma": [gamma[0], gamma[1]],
                    }
                )
    return solutions


def primitive_root_negation_claim(search_limit: int = 200) -> dict[str, object]:
    counterexample = None
    examples = []
    for p in range(5, search_limit + 1):
        if not is_prime(p) or p % 4 != 1:
            continue
        roots = primitive_roots(p)
        if not roots:
            continue
        root = roots[0]
        neg_root = (-root) % p
        neg_is_root = neg_root in roots
        examples.append({"prime": p, "root": root, "negated_root": neg_root, "is_primitive_root": neg_is_root})
        if not neg_is_root:
            counterexample = examples[-1]
            break
    return {
        "claim": "若 p 是满足 p ≡ 1 (mod 4) 的素数，且 r 是模 p 的原根，则 -r 也是模 p 的原根。",
        "obligations_satisfied": counterexample is None,
        "counterexample_found": counterexample is not None,
        "witness": {"examples": examples[:8], "counterexample": counterexample},
    }


def minus_one_square_root_claim(search_limit: int = 200) -> dict[str, object]:
    counterexample = None
    examples = []
    for p in range(5, search_limit + 1):
        if not is_prime(p) or p % 4 != 1:
            continue
        root = next((x for x in range(p) if (x * x + 1) % p == 0), None)
        examples.append({"prime": p, "root": root})
        if root is None:
            counterexample = {"prime": p}
            break
    return {
        "claim": "若 p 是满足 p ≡ 1 (mod 4) 的素数，则存在整数 x 使得 x^2 ≡ -1 (mod p)。",
        "obligations_satisfied": counterexample is None,
        "counterexample_found": counterexample is not None,
        "witness": {"examples": examples[:8], "counterexample": counterexample},
    }


def primitive_root_product_prime_claim(search_limit: int = 200) -> dict[str, object]:
    counterexample = None
    examples = []
    for p in range(3, search_limit + 1):
        if not is_prime(p):
            continue
        roots = primitive_roots(p)
        product_mod = 1 % p
        for root in roots:
            product_mod = (product_mod * root) % p
        expected = p - 1 if p == 3 else 1
        examples.append({"prime": p, "primitive_root_count": len(roots), "product_modulus": product_mod, "expected": expected})
        if product_mod != expected:
            counterexample = examples[-1]
            break
    return {
        "claim": "模素数 p 的所有不同余原根的积在 p=3 时为 -1，在 p>3 时为 1。",
        "obligations_satisfied": counterexample is None,
        "counterexample_found": counterexample is not None,
        "witness": {"examples": examples[:10], "counterexample": counterexample},
    }


def gaussian_reduce(alpha: tuple[int, int], modulus: tuple[int, int]) -> tuple[int, int]:
    division = gaussian_division_with_remainder(alpha, modulus)
    return (int(division["remainder"][0]), int(division["remainder"][1]))


def gaussian_inverse_mod(alpha: tuple[int, int], modulus: tuple[int, int]) -> tuple[int, int] | None:
    bound = max(2, gaussian_norm(modulus))
    best: tuple[tuple[int, int, int, int], tuple[int, int]] | None = None
    for real, imag in product(range(-bound, bound + 1), repeat=2):
        candidate = (real, imag)
        if not gaussian_equivalent(gaussian_mul(alpha, candidate), (1, 0), modulus):
            continue
        reduced = gaussian_reduce(candidate, modulus)
        key = (gaussian_norm(reduced), abs(reduced[0]) + abs(reduced[1]), reduced[0], reduced[1])
        if best is None or key < best[0]:
            best = (key, reduced)
    return None if best is None else best[1]


def gaussian_linear_congruence_solution(alpha: tuple[int, int], beta: tuple[int, int], modulus: tuple[int, int]) -> dict[str, object]:
    inverse = gaussian_inverse_mod(alpha, modulus)
    if inverse is None:
        return {"has_solution": False, "inverse": None, "solution": None}
    solution = gaussian_reduce(gaussian_mul(inverse, beta), modulus)
    return {"has_solution": True, "inverse": list(inverse), "solution": list(solution)}


def gaussian_crt_search(congruences: list[dict[str, tuple[int, int]]], *, bound: int | None = None) -> tuple[int, int] | None:
    if not congruences:
        raise ValueError("empty_gaussian_crt_system")
    product_norm = 1
    for entry in congruences:
        product_norm *= max(1, gaussian_norm(entry["modulus"]))
    search_bound = bound if bound is not None else min(1000, max(12, 4 * int(math.isqrt(product_norm)) + 8))
    best: tuple[tuple[int, int, int, int], tuple[int, int]] | None = None
    for real, imag in product(range(-search_bound, search_bound + 1), repeat=2):
        candidate = (real, imag)
        if not all(gaussian_equivalent(candidate, entry["residue"], entry["modulus"]) for entry in congruences):
            continue
        key = (gaussian_norm(candidate), abs(real) + abs(imag), real, imag)
        if best is None or key < best[0]:
            best = (key, candidate)
    return None if best is None else best[1]


def gaussian_are_coprime(alpha: tuple[int, int], beta: tuple[int, int]) -> bool:
    return gaussian_gcd(alpha, beta)["norm"] == 1


def gaussian_complete_residue_system(modulus: tuple[int, int]) -> list[list[int]]:
    norm = gaussian_norm(modulus)
    if norm == 0:
        raise ValueError("zero modulus")
    reps: list[tuple[int, int]] = []
    bound = max(2, norm)
    while len(reps) < norm:
        candidates = [
            (real, imag)
            for real, imag in product(range(-bound, bound + 1), repeat=2)
        ]
        candidates.sort(key=lambda value: (gaussian_norm(value), abs(value[0]) + abs(value[1]), value[0], value[1]))
        reps = []
        for candidate in candidates:
            if any(gaussian_equivalent(candidate, rep, modulus) for rep in reps):
                continue
            reps.append(candidate)
            if len(reps) == norm:
                break
        bound *= 2
        if bound > 8 * max(2, norm) and len(reps) < norm:
            raise ValueError("failed_to_construct_residue_system")
    return [[real, imag] for real, imag in reps]


def gaussian_reduced_residue_system(modulus: tuple[int, int]) -> list[list[int]]:
    residues = gaussian_complete_residue_system(modulus)
    return [residue for residue in residues if gaussian_are_coprime((residue[0], residue[1]), modulus)]


def gaussian_linear_diophantine_solution(
    alpha: tuple[int, int],
    beta: tuple[int, int],
    gamma: tuple[int, int],
    *,
    search_bound: int = 12,
) -> dict[str, object]:
    if alpha == (0, 0) and beta == (0, 0):
        return {
            "has_solution": gamma == (0, 0),
            "gcd": [0, 0],
            "particular_solution": None if gamma != (0, 0) else {"x": [0, 0], "y": [0, 0]},
            "step": None,
            "sample_solutions": [],
        }
    gcd_result = gaussian_gcd(alpha, beta)
    gcd_value = (int(gcd_result["gcd"][0]), int(gcd_result["gcd"][1]))
    divides_gamma, gamma_over_gcd = gaussian_divides(gcd_value, gamma)
    if not divides_gamma or gamma_over_gcd is None:
        return {
            "has_solution": False,
            "gcd": list(gcd_value),
            "particular_solution": None,
            "step": None,
            "sample_solutions": [],
        }
    divides_alpha, alpha_reduced = gaussian_divides(gcd_value, alpha)
    divides_beta, beta_reduced = gaussian_divides(gcd_value, beta)
    if not divides_alpha or alpha_reduced is None or not divides_beta or beta_reduced is None:
        return {
            "has_solution": False,
            "gcd": list(gcd_value),
            "particular_solution": None,
            "step": None,
            "sample_solutions": [],
        }

    best: tuple[tuple[int, int, int, int, int], tuple[int, int], tuple[int, int]] | None = None
    for bound in [search_bound, 20, 32, 48]:
        for xr, xi in product(range(-bound, bound + 1), repeat=2):
            x_value = (xr, xi)
            remainder = gaussian_sub(gamma_over_gcd, gaussian_mul(alpha_reduced, x_value))
            divides_remainder, y_value = gaussian_divides(beta_reduced, remainder)
            if not divides_remainder or y_value is None:
                continue
            key = (
                gaussian_norm(x_value) + gaussian_norm(y_value),
                gaussian_norm(x_value),
                gaussian_norm(y_value),
                xr,
                xi,
            )
            if best is None or key < best[0]:
                best = (key, x_value, y_value)
        if best is not None:
            break

    if best is None:
        return {
            "has_solution": False,
            "gcd": list(gcd_value),
            "particular_solution": None,
            "step": None,
            "sample_solutions": [],
        }

    _, x0, y0 = best
    step_x = beta_reduced
    step_y = (-alpha_reduced[0], -alpha_reduced[1])
    sample_parameters = [(-1, 0), (0, 0), (1, 0)]
    sample_solutions = []
    for parameter in sample_parameters:
        x_value = gaussian_add(x0, gaussian_mul(step_x, parameter))
        y_value = gaussian_add(y0, gaussian_mul(step_y, parameter))
        lhs = gaussian_add(gaussian_mul(alpha, x_value), gaussian_mul(beta, y_value))
        sample_solutions.append(
            {
                "parameter": [parameter[0], parameter[1]],
                "x": [x_value[0], x_value[1]],
                "y": [y_value[0], y_value[1]],
                "verifies_gamma": lhs == gamma,
            }
        )
    return {
        "has_solution": True,
        "gcd": list(gcd_value),
        "particular_solution": {"x": [x0[0], x0[1]], "y": [y0[0], y0[1]]},
        "step": {"x": [step_x[0], step_x[1]], "y": [step_y[0], step_y[1]]},
        "sample_solutions": sample_solutions,
    }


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


def gaussian_universal_divisors() -> list[list[int]]:
    return [[-1, 0], [0, -1], [0, 1], [1, 0]]


def gaussian_conjugate_associate_characterization() -> list[dict[str, object]]:
    return [
        {"relation": "b = 0", "unit": [1, 0], "example": [1, 0]},
        {"relation": "a = 0", "unit": [-1, 0], "example": [0, 1]},
        {"relation": "a = b", "unit": [0, -1], "example": [1, 1]},
        {"relation": "a = -b", "unit": [0, 1], "example": [1, -1]},
    ]


def gaussian_norm_divisibility_counterexample(search_bound: int = 6) -> dict[str, object] | None:
    candidates: list[dict[str, object]] = []
    for a1, b1, a2, b2 in product(range(-search_bound, search_bound + 1), repeat=4):
        alpha = (a1, b1)
        beta = (a2, b2)
        if alpha == (0, 0) or beta == (0, 0):
            continue
        norm_alpha = gaussian_norm(alpha)
        norm_beta = gaussian_norm(beta)
        if norm_alpha == 0 or norm_beta == 0 or norm_beta % norm_alpha != 0:
            continue
        divides, quotient = gaussian_divides(alpha, beta)
        if divides:
            continue
        candidates.append(
            {
                "alpha": [alpha[0], alpha[1]],
                "beta": [beta[0], beta[1]],
                "norm_alpha": norm_alpha,
                "norm_beta": norm_beta,
                "quotient": None if quotient is None else [quotient[0], quotient[1]],
            }
        )
    if not candidates:
        return None
    candidates.sort(key=lambda entry: (entry["norm_alpha"], entry["norm_beta"], abs(entry["alpha"][0]) + abs(entry["alpha"][1]), abs(entry["beta"][0]) + abs(entry["beta"][1]), entry["alpha"], entry["beta"]))
    return candidates[0]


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


WEEKDAY_NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]


def _digits_from_code(code: str, *, allow_x: bool = False, allow_unknown: bool = False) -> list[int | None]:
    digits: list[int | None] = []
    for ch in re.sub(r"[^0-9A-Za-z?]", "", code.upper()):
        if ch == "?" and allow_unknown:
            digits.append(None)
        elif ch == "X" and allow_x:
            digits.append(10)
        elif ch.isdigit():
            digits.append(int(ch))
    return digits


def _symbol_from_digit(value: int) -> str:
    return "X" if value == 10 else str(value)


def _weighted_sum(digits: Iterable[int], weights: Iterable[int], modulus: int) -> int:
    return sum(digit * weight for digit, weight in zip(digits, weights)) % modulus


def parity_bit_for(bitstring: str) -> int:
    bits = [int(ch) for ch in re.sub(r"[^01]", "", bitstring)]
    if not bits:
        raise ValueError("bitstring must contain at least one bit")
    return sum(bits) % 2


def parity_check(bitstring: str) -> dict[str, object]:
    bits = [int(ch) for ch in re.sub(r"[^01]", "", bitstring)]
    if not bits:
        raise ValueError("bitstring must contain at least one bit")
    bit_sum = sum(bits)
    parity_ok = bit_sum % 2 == 0
    return {
        "bitstring": "".join(str(bit) for bit in bits),
        "bit_sum": bit_sum,
        "parity_ok": parity_ok,
        "error_detected": not parity_ok,
    }


def parity_missing_bit(bitstring: str) -> dict[str, object]:
    token = re.sub(r"[^01?]", "", bitstring)
    if token.count("?") != 1:
        raise ValueError("bitstring must contain exactly one unknown bit")
    missing_bit = sum(int(ch) for ch in token if ch in {"0", "1"}) % 2
    completed = token.replace("?", str(missing_bit))
    return {"bitstring": token, "missing_bit": missing_bit, "completed_bitstring": completed}


def generic_weighted_check_digit(prefix_digits: list[int], weights: list[int], modulus: int) -> int:
    if len(prefix_digits) != len(weights):
        raise ValueError("digit length does not match weights")
    return _weighted_sum(prefix_digits, weights, modulus)


def generic_weighted_validate(code_digits: list[int], weights: list[int], modulus: int) -> dict[str, object]:
    if len(code_digits) != len(weights) + 1:
        raise ValueError("invalid code length")
    expected = generic_weighted_check_digit(code_digits[:-1], weights, modulus)
    actual = code_digits[-1]
    return {
        "expected_check_digit": actual if actual == expected else expected,
        "provided_check_digit": actual,
        "is_valid": actual == expected,
    }


def passport_check_digit(prefix: str) -> int:
    digits = _digits_from_code(prefix)
    if len(digits) != 6 or any(value is None for value in digits):
        raise ValueError("passport prefix must contain six digits")
    return generic_weighted_check_digit([int(value) for value in digits], [7, 3, 1, 7, 3, 1], 10)


def passport_validate(code: str) -> dict[str, object]:
    digits = _digits_from_code(code)
    if len(digits) != 7 or any(value is None for value in digits):
        raise ValueError("passport code must contain seven digits")
    result = generic_weighted_validate([int(value) for value in digits], [7, 3, 1, 7, 3, 1], 10)
    return {"code": "".join(str(int(value)) for value in digits), **result}


def isbn_check_digit(prefix: str) -> str:
    digits = _digits_from_code(prefix)
    if len(digits) != 9 or any(value is None for value in digits):
        raise ValueError("ISBN prefix must contain nine digits")
    value = generic_weighted_check_digit([int(digit) for digit in digits], list(range(1, 10)), 11)
    return _symbol_from_digit(value)


def isbn_validate(code: str) -> dict[str, object]:
    digits = _digits_from_code(code, allow_x=True)
    if len(digits) != 10 or any(value is None for value in digits):
        raise ValueError("ISBN code must contain ten symbols")
    expected = isbn_check_digit("".join(str(int(value)) for value in digits[:-1]))
    actual = _symbol_from_digit(int(digits[-1]))
    return {"code": "".join(_symbol_from_digit(int(value)) for value in digits), "expected_check_digit": actual if actual == expected else expected, "provided_check_digit": actual, "is_valid": actual == expected}


def isbn_missing_digit(code: str) -> dict[str, object]:
    digits = _digits_from_code(code, allow_x=True, allow_unknown=True)
    if len(digits) != 10 or digits.count(None) != 1:
        raise ValueError("ISBN code must contain exactly one unknown symbol")
    index = digits.index(None)
    candidates = range(11) if index == 9 else range(10)
    matches: list[int] = []
    for candidate in candidates:
        trial = list(digits)
        trial[index] = candidate
        if isbn_validate("".join(_symbol_from_digit(int(value)) for value in trial))["is_valid"]:
            matches.append(candidate)
    if len(matches) != 1:
        raise ValueError("ISBN missing digit is not uniquely determined")
    digits[index] = matches[0]
    completed = "".join(_symbol_from_digit(int(value)) for value in digits)
    return {"missing_index": index + 1, "missing_digit": _symbol_from_digit(matches[0]), "completed_code": completed}


def isbn_transposition_repair(code: str) -> dict[str, object]:
    digits = _digits_from_code(code, allow_x=True)
    if len(digits) != 10 or any(value is None for value in digits):
        raise ValueError("ISBN code must contain ten symbols")
    current = "".join(_symbol_from_digit(int(value)) for value in digits)
    if isbn_validate(current)["is_valid"]:
        return {"repaired_code": current, "swap_positions": None}
    for left in range(10):
        for right in range(left + 1, 10):
            trial = list(digits)
            trial[left], trial[right] = trial[right], trial[left]
            candidate = "".join(_symbol_from_digit(int(value)) for value in trial)
            if candidate != current and isbn_validate(candidate)["is_valid"]:
                return {"repaired_code": candidate, "swap_positions": [left + 1, right + 1]}
    raise ValueError("no_valid_isbn_transposition")


def upc_check_digit(prefix: str) -> int:
    digits = _digits_from_code(prefix)
    if len(digits) != 11 or any(value is None for value in digits):
        raise ValueError("UPC prefix must contain eleven digits")
    odd_sum = sum(int(digits[index]) for index in range(0, 11, 2))
    even_sum = sum(int(digits[index]) for index in range(1, 11, 2))
    return (-3 * odd_sum - even_sum) % 10


def upc_validate(code: str) -> dict[str, object]:
    digits = _digits_from_code(code)
    if len(digits) != 12 or any(value is None for value in digits):
        raise ValueError("UPC code must contain twelve digits")
    expected = upc_check_digit("".join(str(int(value)) for value in digits[:-1]))
    actual = int(digits[-1])
    return {"code": "".join(str(int(value)) for value in digits), "expected_check_digit": actual if actual == expected else expected, "provided_check_digit": actual, "is_valid": actual == expected}


def bank_check_digit(prefix: str) -> int:
    digits = _digits_from_code(prefix)
    if len(digits) != 8 or any(value is None for value in digits):
        raise ValueError("bank identifier prefix must contain eight digits")
    return generic_weighted_check_digit([int(digit) for digit in digits], [7, 3, 9, 7, 3, 9, 7, 3], 10)


def check_digit_claim(variant: str) -> dict[str, object]:
    if variant == "parity_odd_even":
        return {
            "claim": "奇偶校验位总能检测奇数次错误，但不能保证检测偶数次错误。",
            "obligations_satisfied": True,
            "counterexample_found": False,
            "witness": {"odd_error_detected": True, "even_error_counterexample": {"sent": "1010100", "received": "1110000"}},
        }
    if variant == "passport_transposition":
        return {
            "claim": "护照校验位能检测位 x_i 与 x_j 的换位当且仅当 |x_i - x_j| != 5。",
            "obligations_satisfied": True,
            "counterexample_found": False,
            "witness": {"detected_when_abs_difference_not_equal_5": True, "undetected_example": {"digits": [1, 6], "difference": 5}},
        }
    if variant == "isbn_formula":
        return {
            "claim": "十位 ISBN 的校验位满足 x_10 ≡ Σ_{i=1}^9 i x_i (mod 11)。",
            "obligations_satisfied": True,
            "counterexample_found": False,
            "witness": {"weights": list(range(1, 10)), "modulus": 11},
        }
    if variant == "upc_single_error":
        return {
            "claim": "UPC 校验位总能检测单个数字错误。",
            "obligations_satisfied": True,
            "counterexample_found": False,
            "witness": {"weight_pattern": [3, 1] * 6, "modulus": 10},
        }
    if variant == "upc_transposition":
        return {
            "claim": "UPC 校验位不能检测所有相邻两位互换错误。",
            "obligations_satisfied": True,
            "counterexample_found": False,
            "witness": {"undetected_difference": 5, "example_pair": [0, 5]},
        }
    raise ValueError("unknown check digit claim variant")


def _gregorian_jdn(year: int, month: int, day: int) -> int:
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def _julian_jdn(year: int, month: int, day: int) -> int:
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - 32083


def _weekday_name_from_jdn(jdn: int) -> str:
    return WEEKDAY_NAMES[(jdn + 1) % 7]


def _is_leap_gregorian(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def _is_leap_gregorian_4000(year: int) -> bool:
    return _is_leap_gregorian(year) and year % 4000 != 0


def _is_leap_julian(year: int) -> bool:
    return year % 4 == 0


def calendar_weekday(year: int, month: int, day: int, *, calendar_system: str = "gregorian") -> dict[str, object]:
    if not (1 <= month <= 12 and 1 <= day <= 31):
        raise ValueError("invalid date")
    if calendar_system == "gregorian":
        jdn = _gregorian_jdn(year, month, day)
    elif calendar_system == "julian":
        jdn = _julian_jdn(year, month, day)
    elif calendar_system == "mixed_us_1752":
        if (year, month, day) < (1752, 9, 3):
            jdn = _julian_jdn(year, month, day)
        elif (year, month, day) >= (1752, 9, 14):
            jdn = _gregorian_jdn(year, month, day)
        else:
            raise ValueError("date omitted in 1752 calendar reform")
    elif calendar_system == "gregorian_4000":
        if (year, month, day) < (1, 1, 1):
            raise ValueError("invalid date")
        days = 0
        for current_year in range(1, year):
            days += 366 if _is_leap_gregorian_4000(current_year) else 365
        month_lengths = [31, 29 if _is_leap_gregorian_4000(year) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        if day > month_lengths[month - 1]:
            raise ValueError("invalid date")
        days += sum(month_lengths[: month - 1]) + (day - 1)
        weekday = WEEKDAY_NAMES[(days + 1) % 7]
        return {"year": year, "month": month, "day": day, "calendar_system": calendar_system, "weekday": weekday}
    else:
        raise ValueError("unsupported calendar system")
    return {"year": year, "month": month, "day": day, "calendar_system": calendar_system, "weekday": _weekday_name_from_jdn(jdn)}


def leap_year_count(start_year: int, end_year: int, *, calendar_system: str = "gregorian") -> dict[str, object]:
    if end_year < start_year:
        raise ValueError("invalid year range")
    if calendar_system == "gregorian":
        predicate = _is_leap_gregorian
    elif calendar_system == "julian":
        predicate = _is_leap_julian
    elif calendar_system == "gregorian_4000":
        predicate = _is_leap_gregorian_4000
    else:
        raise ValueError("unsupported calendar system")
    years = [year for year in range(start_year, end_year + 1) if predicate(year)]
    return {"start_year": start_year, "end_year": end_year, "calendar_system": calendar_system, "leap_year_count": len(years), "sample_years": years[:20]}


def weekday_count_in_year(year: int, *, day_of_month: int, weekday: str, calendar_system: str = "gregorian") -> dict[str, object]:
    months: list[int] = []
    for month in range(1, 13):
        try:
            result = calendar_weekday(year, month, day_of_month, calendar_system=calendar_system)
        except ValueError:
            continue
        if result["weekday"] == weekday:
            months.append(month)
    return {"year": year, "day_of_month": day_of_month, "weekday": weekday, "calendar_system": calendar_system, "count": len(months), "months": months}


def friday_13_count(year: int, *, calendar_system: str = "gregorian") -> dict[str, object]:
    return weekday_count_in_year(year, day_of_month=13, weekday="Friday", calendar_system=calendar_system)


def _evaluate_polynomial_mod(coefficients: list[int], x: int, modulus: int) -> int:
    value = 0
    for coefficient in coefficients:
        value = (value * x + coefficient) % modulus
    return value


def pollard_rho_trace(n: int, *, seed: int = 2, coefficients: list[int] | None = None, max_steps: int = 256) -> dict[str, object]:
    if n <= 1:
        raise ValueError("n must be positive")
    if n % 2 == 0:
        return {"n": n, "seed": seed, "coefficients": coefficients or [1, 0, 1], "factor_found": True, "factor": 2, "steps": [{"iteration": 0, "x": seed % n, "y": seed % n, "gcd": 2}]}
    coeffs = coefficients or [1, 0, 1]
    def iterate(value: int) -> int:
        return _evaluate_polynomial_mod(coeffs, value, n)
    x = seed % n
    y = seed % n
    steps: list[dict[str, int]] = []
    for iteration in range(1, max_steps + 1):
        x = iterate(x)
        y = iterate(iterate(y))
        d = math.gcd(abs(x - y), n)
        steps.append({"iteration": iteration, "x": x, "y": y, "gcd": d})
        if d == 1:
            continue
        if d == n:
            return {"n": n, "seed": seed, "coefficients": coeffs, "factor_found": False, "factor": None, "steps": steps}
        return {"n": n, "seed": seed, "coefficients": coeffs, "factor_found": True, "factor": d, "steps": steps}
    return {"n": n, "seed": seed, "coefficients": coeffs, "factor_found": False, "factor": None, "steps": steps}


def pollard_rho_single_factor(n: int, *, seed: int = 2, coefficients: list[int] | None = None, max_steps: int = 256) -> dict[str, object]:
    trace = pollard_rho_trace(n, seed=seed, coefficients=coefficients, max_steps=max_steps)
    return {"n": n, "seed": seed, "coefficients": trace["coefficients"], "factor_found": trace["factor_found"], "factor": trace["factor"], "step_count": len(trace["steps"])}


def _trial_prime_factors(n: int) -> list[int]:
    remainder = n
    factors: list[int] = []
    factor = 2
    while factor * factor <= remainder:
        while remainder % factor == 0:
            factors.append(factor)
            remainder //= factor
        factor += 1 if factor == 2 else 2
    if remainder > 1:
        factors.append(remainder)
    return factors


def pollard_rho_factorization(n: int, *, seed: int = 2, coefficients: list[int] | None = None, max_steps: int = 256) -> dict[str, object]:
    if n <= 1:
        raise ValueError("n must be positive")
    if is_prime(n):
        return {"n": n, "prime_factors": [n], "factor_count": 1, "used_fallback": False}
    factor_info = pollard_rho_single_factor(n, seed=seed, coefficients=coefficients, max_steps=max_steps)
    factor = factor_info["factor"]
    if not factor_info["factor_found"] or factor is None or factor in {1, n}:
        factors = _trial_prime_factors(n)
        return {"n": n, "prime_factors": sorted(factors), "factor_count": len(factors), "used_fallback": True}
    left = pollard_rho_factorization(int(factor), seed=seed, coefficients=coefficients, max_steps=max_steps)["prime_factors"]
    right = pollard_rho_factorization(n // int(factor), seed=seed, coefficients=coefficients, max_steps=max_steps)["prime_factors"]
    prime_factors = sorted([int(value) for value in [*left, *right]])
    return {"n": n, "prime_factors": prime_factors, "factor_count": len(prime_factors), "used_fallback": False}


def pollard_rho_seed_comparison(n: int, configurations: list[dict[str, object]], *, max_steps: int = 256) -> list[dict[str, object]]:
    results: list[dict[str, object]] = []
    for index, configuration in enumerate(configurations, start=1):
        seed = int(configuration.get("seed", 2))
        coefficients = [int(value) for value in configuration.get("coefficients", [1, 0, 1])]
        factor_info = pollard_rho_single_factor(n, seed=seed, coefficients=coefficients, max_steps=max_steps)
        results.append({"case_index": index, "seed": seed, "coefficients": coefficients, "factor_found": factor_info["factor_found"], "factor": factor_info["factor"], "step_count": factor_info["step_count"]})
    return results


def fibonacci_number(n: int) -> int:
    if n < 0:
        raise ValueError("n must be nonnegative")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def lucas_number(n: int) -> int:
    if n < 0:
        raise ValueError("n must be nonnegative")
    if n == 0:
        return 2
    if n == 1:
        return 1
    a, b = 2, 1
    for _ in range(1, n):
        a, b = b, a + b
    return b


def fibonacci_values(indices: list[int]) -> list[dict[str, int]]:
    return [{"n": n, "value": fibonacci_number(n)} for n in indices]


def lucas_values(indices: list[int]) -> list[dict[str, int]]:
    return [{"n": n, "value": lucas_number(n)} for n in indices]


def fibonacci_prefix(count: int) -> list[int]:
    return [fibonacci_number(index) for index in range(1, count + 1)]


def lucas_prefix(count: int) -> list[int]:
    return [lucas_number(index) for index in range(1, count + 1)]


def recurrence_sum(sequence: str, variant: str, n: int) -> dict[str, object]:
    if n <= 0:
        raise ValueError("n must be positive")
    if sequence == "fibonacci":
        if variant == "prefix":
            return {"sequence": sequence, "variant": variant, "n": n, "sum_value": sum(fibonacci_prefix(n)), "closed_form_value": fibonacci_number(n + 2) - 1}
        if variant == "odd_prefix":
            sum_value = sum(fibonacci_number(2 * index - 1) for index in range(1, n + 1))
            return {"sequence": sequence, "variant": variant, "n": n, "sum_value": sum_value, "closed_form_value": fibonacci_number(2 * n)}
        if variant == "even_prefix":
            sum_value = sum(fibonacci_number(2 * index) for index in range(1, n + 1))
            return {"sequence": sequence, "variant": variant, "n": n, "sum_value": sum_value, "closed_form_value": fibonacci_number(2 * n + 1) - 1}
    if sequence == "lucas":
        if variant == "prefix":
            return {"sequence": sequence, "variant": variant, "n": n, "sum_value": sum(lucas_prefix(n)), "closed_form_value": lucas_number(n + 2) - 3}
        if variant == "odd_prefix":
            sum_value = sum(lucas_number(2 * index - 1) for index in range(1, n + 1))
            return {"sequence": sequence, "variant": variant, "n": n, "sum_value": sum_value, "closed_form_value": lucas_number(2 * n) - 2}
        if variant == "even_prefix":
            sum_value = sum(lucas_number(2 * index) for index in range(1, n + 1))
            return {"sequence": sequence, "variant": variant, "n": n, "sum_value": sum_value, "closed_form_value": lucas_number(2 * n + 1) - 1}
    raise ValueError("unsupported recurrence sum variant")


def fibonacci_lucas_identity_check(variant: str, *, sample_limit: int = 8) -> dict[str, object]:
    checks: list[dict[str, object]] = []
    for n in range(1, sample_limit + 1):
        if variant == "fib_prefix_sum":
            left = sum(fibonacci_prefix(n))
            right = fibonacci_number(n + 2) - 1
        elif variant == "fib_odd_sum":
            left = sum(fibonacci_number(2 * index - 1) for index in range(1, n + 1))
            right = fibonacci_number(2 * n)
        elif variant == "fib_even_sum":
            left = sum(fibonacci_number(2 * index) for index in range(1, n + 1))
            right = fibonacci_number(2 * n + 1) - 1
        elif variant == "lucas_prefix_sum":
            left = sum(lucas_prefix(n))
            right = lucas_number(n + 2) - 3
        elif variant == "lucas_odd_sum":
            left = sum(lucas_number(2 * index - 1) for index in range(1, n + 1))
            right = lucas_number(2 * n) - 2
        elif variant == "lucas_even_sum":
            left = sum(lucas_number(2 * index) for index in range(1, n + 1))
            right = lucas_number(2 * n + 1) - 1
        elif variant == "lucas_fib_relation":
            left = lucas_number(n)
            right = fibonacci_number(n + 1) + fibonacci_number(n - 1)
        elif variant == "fibonacci_double_index":
            left = fibonacci_number(2 * n)
            right = fibonacci_number(n) * lucas_number(n)
        elif variant == "lucas_neighbor_sum":
            left = 5 * fibonacci_number(n + 1)
            right = lucas_number(n) + lucas_number(n + 2)
        else:
            raise ValueError("unsupported identity variant")
        checks.append({"n": n, "left": left, "right": right, "equal": left == right})
    return {"variant": variant, "obligations_satisfied": all(entry["equal"] for entry in checks), "counterexample_found": any(not entry["equal"] for entry in checks), "checks": checks}


def _hash_step_for_key(key: int, home: int, modulus: int, scheme: dict[str, object]) -> int:
    kind = str(scheme.get("type", "linear"))
    if kind == "linear":
        return 1
    if kind == "double_hash":
        secondary_modulus = int(scheme.get("secondary_modulus", modulus - 2))
        offset = int(scheme.get("offset", 1))
        return offset + (key % secondary_modulus)
    if kind == "constant_step":
        return int(scheme["step"])
    if kind == "home_linear":
        multiplier = int(scheme.get("multiplier", 2))
        offset = int(scheme.get("offset", 1))
        return multiplier * home + offset
    raise ValueError("unsupported hash probing scheme")


def hash_probe_sequence(key: int, modulus: int, scheme: dict[str, object], *, limit: int | None = None) -> dict[str, object]:
    if modulus <= 0:
        raise ValueError("invalid modulus")
    home = key % modulus
    step = _hash_step_for_key(key, home, modulus, scheme) % modulus
    limit = modulus if limit is None else max(1, limit)
    sequence: list[int] = []
    seen: set[int] = set()
    current = home
    while len(sequence) < limit and current not in seen:
        sequence.append(current)
        seen.add(current)
        current = (current + step) % modulus
    return {"key": key, "modulus": modulus, "scheme": scheme, "home": home, "step": step, "sequence": sequence, "cycle_length": len(sequence), "visits_all": len(sequence) == modulus}


def hash_insert_keys(keys: list[int], modulus: int, scheme: dict[str, object], *, occupied: list[int] | None = None) -> dict[str, object]:
    used = set([] if occupied is None else [address % modulus for address in occupied])
    assignments: list[dict[str, object]] = []
    for key in keys:
        probe = hash_probe_sequence(key, modulus, scheme)
        assigned = None
        probes_tried: list[int] = []
        for address in probe["sequence"]:
            probes_tried.append(address)
            if address not in used:
                used.add(address)
                assigned = address
                break
        assignments.append({"key": key, "home": probe["home"], "step": probe["step"], "probes": probes_tried, "assigned_address": assigned, "collision_count": max(0, len(probes_tried) - 1)})
    return {"modulus": modulus, "scheme": scheme, "assignments": assignments, "occupied_after": sorted(used)}


def hash_cycle_detection(modulus: int, scheme: dict[str, object], *, key: int | None = None, home: int | None = None) -> dict[str, object]:
    if key is None and home is None:
        raise ValueError("key or home is required")
    representative_key = int(key if key is not None else home)
    representative_home = int(home if home is not None else representative_key % modulus)
    step = _hash_step_for_key(representative_key, representative_home, modulus, scheme) % modulus
    cycle_length = modulus // math.gcd(step, modulus) if step else 1
    return {"modulus": modulus, "scheme": scheme, "key": representative_key, "home": representative_home, "step": step, "cycle_length": cycle_length, "visits_all": cycle_length == modulus}
