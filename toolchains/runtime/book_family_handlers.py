from __future__ import annotations

from typing import Any

from toolchains.runtime.book_math import (
    affine_bruteforce,
    affine_transform,
    all_pythagorean_triples_up_to,
    autokey_decrypt,
    autokey_encrypt,
    best_pm1_strides,
    binary_quadratic_solutions,
    cable_design,
    caesar_bruteforce,
    caesar_transform,
    conic_solutions_x2_plus_dy2_eq_z2,
    convert_base,
    crack_affine,
    crack_caesar,
    divisibility_results,
    english_score,
    exponential_fixed_points,
    expansion_to_fraction,
    factorial_product_mod,
    first_twin_prime_after,
    first_consecutive_composites,
    frequency_profile,
    gaussian_associates,
    gaussian_division_with_remainder,
    gaussian_divides,
    gaussian_divisor_count,
    gaussian_factorization,
    gaussian_gcd,
    gaussian_lattice,
    gaussian_norm,
    gaussian_pow,
    hill_fixed_points,
    hill_transform,
    index_table,
    int_to_base,
    is_carmichael_number,
    is_euler_pseudoprime,
    is_fermat_pseudoprime,
    is_gaussian_prime,
    is_prime_plus_power_two,
    moduli_for_congruence,
    pairwise_congruence_results,
    p_adic_valuation,
    part_of_pythagorean_triple,
    pell_minimal_solution,
    pell_solutions_for_rhs,
    pm1_index,
    recover_hill_key,
    prime_arithmetic_progression,
    prime_classification,
    prime_count_up_to,
    prime_tuple_search,
    primes_between,
    primitive_pythagorean_triples_up_to,
    radix_arithmetic,
    rational_expansion,
    recover_vigenere_key,
    smallest_prime_ap_difference,
    smallest_prime_between,
    smallest_prime_plus_power_two_counterexample,
    solve_axk_eq_c_mod_m,
    solve_quadratic_congruence,
    self_power_fixed_points,
    terminating_base_condition,
    twin_primes_below,
    two_square_representation,
    two_square_representations,
    vernam_transform_bits,
    verify_prime_progression,
    vigenere_transform,
    verify_goldbach_up_to,
    goldbach_pair,
    goldbach_partition_count,
    goldbach_three_primes,
    admissible_values_for_axk_eq_rhs,
    discrete_log_bruteforce,
    three_square_representation,
    four_square_representation,
)
from toolchains.runtime.generic_skill_runner import ok_result, reject_result
from toolchains.runtime.number_theory import extended_gcd, is_prime, mod_inverse
from toolchains.runtime.sage_support import (
    runtime_diagnostics,
    sage_discrete_log,
    sage_inverse_mod_checked,
    sage_matrix_inverse_mod,
    sage_next_prime_after,
    sage_prime_pi,
    sage_primes_between,
)


def _with_runtime(diagnostics: dict[str, Any]) -> dict[str, Any]:
    return {**diagnostics, "engine": "python-reference", "declared_runtime": "sage_contract"}


def _read_int(payload: dict[str, Any], key: str) -> int:
    return int(payload[key])


def _matrix_inverse_mod(matrix: list[list[int]], modulus: int) -> list[list[int]] | None:
    size = len(matrix)
    if size == 0 or any(len(row) != size for row in matrix):
        raise ValueError("matrix must be non-empty and square")
    working = [
        [entry % modulus for entry in row] + [1 if idx == row_index else 0 for idx in range(size)]
        for row_index, row in enumerate(matrix)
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


def handle_modular_inverse_cancellation(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    mode = str(payload.get("mode", "inverse"))
    try:
        modulus = _read_int(payload, "modulus")
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_modular_inverse_payload", diagnostics=diagnostics)
    if modulus <= 1:
        return reject_result("invalid_modulus", diagnostics=diagnostics)
    if mode == "inverse_table":
        try:
            start = int(payload.get("start", 1))
            end = _read_int(payload, "end")
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_modular_inverse_payload", diagnostics=diagnostics)
        invertibles = []
        used_sage = False
        for value in range(start, end + 1):
            used_sage, inverse = sage_inverse_mod_checked(value, modulus)
            if inverse is None:
                inverse = mod_inverse(value, modulus)
            if inverse is not None:
                invertibles.append({"a": value, "inverse": inverse})
        diagnostics = runtime_diagnostics(diagnostics, using_sage=used_sage)
        return ok_result(
            mode=mode,
            modulus=modulus,
            invertibles=invertibles,
            claim=f"1 到 {end} 中所有与 {modulus} 互素的整数都有模 {modulus} 的逆",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"invertibles": invertibles},
            diagnostics=diagnostics,
        )
    if mode == "matrix_inverse":
        try:
            matrix = [[int(entry) for entry in row] for row in payload["matrix"]]
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_matrix_inverse_payload", diagnostics=diagnostics)
        inverse_matrix = sage_matrix_inverse_mod(matrix, modulus)
        using_sage = inverse_matrix is not None
        if inverse_matrix is None:
            inverse_matrix = _matrix_inverse_mod(matrix, modulus)
        if inverse_matrix is None:
            return reject_result("matrix_not_invertible_modulus", diagnostics=diagnostics)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=using_sage)
        return ok_result(mode=mode, modulus=modulus, matrix=matrix, inverse=inverse_matrix, diagnostics=diagnostics)
    try:
        a = _read_int(payload, "a")
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_modular_inverse_payload", diagnostics=diagnostics)
    gcd_value, _, _ = extended_gcd(a, modulus)
    if mode in {"inverse", "inverse_exists"}:
        using_sage, inverse = sage_inverse_mod_checked(a, modulus)
        if inverse is None:
            inverse = mod_inverse(a, modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=using_sage)
        claim = f"{a} 在模 {modulus} 下 {'可逆' if inverse is not None else '不可逆'}"
        return ok_result(
            mode=mode,
            gcd=gcd_value,
            exists=inverse is not None,
            inverse=inverse,
            claim=claim,
            obligations_satisfied=inverse is not None,
            counterexample_found=False,
            witness=None if inverse is None else {"inverse": inverse},
            diagnostics=diagnostics,
        )
    if mode == "cancellation":
        try:
            left = _read_int(payload, "left")
            right = _read_int(payload, "right")
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_cancellation_payload", diagnostics=diagnostics)
        using_sage, _ = sage_inverse_mod_checked(a, modulus)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=using_sage)
        cancellable = gcd_value == 1 and left % modulus == right % modulus
        return ok_result(
            mode=mode,
            gcd=gcd_value,
            can_cancel=gcd_value == 1,
            cancellation_preserves_equivalence=cancellable,
            claim=f"{a} 在模 {modulus} 下{'可以' if gcd_value == 1 else '不可以'}约消",
            obligations_satisfied=gcd_value == 1,
            counterexample_found=False,
            witness={"reduced_left": left % modulus, "reduced_right": right % modulus},
            diagnostics=diagnostics,
        )
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_prime_search_and_count(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    mode = str(payload.get("mode", "is_prime_list"))
    try:
        if mode == "is_prime_list":
            values = [int(value) for value in payload["values"]]
            return ok_result(mode=mode, results=prime_classification(values), diagnostics=_with_runtime(diagnostics))

        if mode == "prime_count":
            n = _read_int(payload, "n")
            count = sage_prime_pi(n)
            diagnostics = runtime_diagnostics(diagnostics, using_sage=count is not None)
            if count is None:
                count = prime_count_up_to(n)
            return ok_result(mode=mode, n=n, prime_count=count, diagnostics=diagnostics)

        if mode == "smallest_prime_between":
            lower = _read_int(payload, "lower")
            upper = _read_int(payload, "upper")
            primes = sage_primes_between(lower, upper)
            diagnostics = runtime_diagnostics(diagnostics, using_sage=primes is not None)
            if primes is None:
                primes = primes_between(lower, upper)
            return ok_result(
                mode=mode,
                lower=lower,
                upper=upper,
                smallest_prime=None if not primes else primes[0],
                primes=primes,
                diagnostics=diagnostics,
            )

        if mode == "next_prime":
            n = _read_int(payload, "n")
            next_value = sage_next_prime_after(n)
            diagnostics = runtime_diagnostics(diagnostics, using_sage=next_value is not None)
            if next_value is None:
                candidate = n + 1
                while not is_prime(candidate):
                    candidate += 1
                next_value = candidate
            return ok_result(mode=mode, n=n, next_prime=next_value, diagnostics=diagnostics)

        if mode == "goldbach_pair":
            n = _read_int(payload, "n")
            pair = goldbach_pair(n)
            if pair is None:
                return reject_result("goldbach_pair_not_found", diagnostics=_with_runtime(diagnostics))
            return ok_result(mode=mode, n=n, pair=pair, diagnostics=_with_runtime(diagnostics))

        if mode == "goldbach_three_primes":
            n = _read_int(payload, "n")
            triple = goldbach_three_primes(n)
            if triple is None:
                return reject_result("goldbach_triple_not_found", diagnostics=_with_runtime(diagnostics))
            return ok_result(mode=mode, n=n, triple=triple, diagnostics=_with_runtime(diagnostics))

        if mode == "goldbach_count":
            n = _read_int(payload, "n")
            return ok_result(mode=mode, n=n, count=goldbach_partition_count(n), diagnostics=_with_runtime(diagnostics))

        if mode == "goldbach_verify_up_to":
            limit = _read_int(payload, "limit")
            failures = verify_goldbach_up_to(limit)
            return ok_result(mode=mode, limit=limit, failures=failures, verified=not failures, diagnostics=_with_runtime(diagnostics))

        if mode == "prime_ap_from_start":
            start = _read_int(payload, "start")
            length = _read_int(payload, "length")
            sequence = prime_arithmetic_progression(start, length)
            if sequence is None:
                return reject_result("prime_ap_not_found", diagnostics=_with_runtime(diagnostics))
            difference = sequence[1] - sequence[0] if len(sequence) >= 2 else 0
            return ok_result(mode=mode, start=start, length=length, difference=difference, progression=sequence, diagnostics=_with_runtime(diagnostics))

        if mode == "prime_ap_min_diff":
            length = _read_int(payload, "length")
            result = smallest_prime_ap_difference(length)
            if result is None:
                return reject_result("prime_ap_not_found", diagnostics=_with_runtime(diagnostics))
            return ok_result(mode=mode, length=length, difference=result["difference"], progression=result["progression"], diagnostics=_with_runtime(diagnostics))

        if mode == "twin_primes_below":
            limit = _read_int(payload, "limit")
            return ok_result(mode=mode, limit=limit, twins=twin_primes_below(limit), diagnostics=_with_runtime(diagnostics))

        if mode == "first_twin_prime_after":
            start_after = _read_int(payload, "start_after")
            return ok_result(mode=mode, start_after=start_after, pair=first_twin_prime_after(start_after), diagnostics=_with_runtime(diagnostics))

        if mode == "verify_prime_progression":
            start = _read_int(payload, "start")
            difference = _read_int(payload, "difference")
            length = _read_int(payload, "length")
            return ok_result(mode=mode, diagnostics=_with_runtime(diagnostics), **verify_prime_progression(start, difference, length))

        if mode == "prime_plus_power_counterexample":
            n = _read_int(payload, "n")
            result = is_prime_plus_power_two(n)
            return ok_result(mode=mode, diagnostics=_with_runtime(diagnostics), **result)

        if mode == "smallest_prime_plus_power_counterexample_after":
            start_after = _read_int(payload, "start_after")
            result = smallest_prime_plus_power_two_counterexample(start_after)
            return ok_result(mode=mode, start_after=start_after, diagnostics=_with_runtime(diagnostics), **result)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_prime_search_payload", diagnostics=_with_runtime(diagnostics))
    return reject_result("invalid_mode", diagnostics=_with_runtime(diagnostics))


def handle_index_arithmetic_discrete_log(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "build_index_table"))
    try:
        modulus = _read_int(payload, "modulus")
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_index_payload", diagnostics=diagnostics)
    if modulus <= 1:
        return reject_result("invalid_modulus", diagnostics=diagnostics)
    try:
        if mode == "build_index_table":
            base = _read_int(payload, "base")
            return ok_result(mode=mode, modulus=modulus, base=base, table=index_table(modulus, base), diagnostics=diagnostics)
        if mode == "primitive_root_from_index":
            base = _read_int(payload, "base")
            table = index_table(modulus, base)
            return ok_result(mode=mode, modulus=modulus, base=base, table=table, unit_count=len(table), diagnostics=diagnostics)
        if mode == "discrete_log":
            base = _read_int(payload, "base")
            target = _read_int(payload, "target")
            exponent = sage_discrete_log(target, base, modulus)
            diagnostics = runtime_diagnostics(diagnostics, using_sage=exponent is not None)
            if exponent is None:
                exponent = discrete_log_bruteforce(target, base, modulus)
            if exponent is None:
                return ok_result(
                    mode=mode,
                    modulus=modulus,
                    base=base,
                    target=target,
                    exponent=None,
                    has_solution=False,
                    reason="discrete_log_not_found",
                    diagnostics=diagnostics,
                )
            return ok_result(
                mode=mode,
                modulus=modulus,
                base=base,
                target=target,
                exponent=exponent,
                has_solution=True,
                diagnostics=diagnostics,
            )
        if mode == "solve_by_index":
            a = _read_int(payload, "a")
            k = _read_int(payload, "k")
            c = _read_int(payload, "c")
            return ok_result(mode=mode, modulus=modulus, a=a, k=k, c=c, solutions=solve_axk_eq_c_mod_m(a, k, c, modulus), diagnostics=diagnostics)
        if mode == "power_residue_by_index":
            k = _read_int(payload, "k")
            rhs = _read_int(payload, "rhs")
            return ok_result(mode=mode, modulus=modulus, k=k, rhs=rhs, admissible_values=admissible_values_for_axk_eq_rhs(modulus, k, rhs), diagnostics=diagnostics)
        if mode == "exponential_fixed_point":
            base = _read_int(payload, "base")
            return ok_result(mode=mode, modulus=modulus, base=base, solutions=exponential_fixed_points(base, modulus), diagnostics=diagnostics)
        if mode == "self_power_fixed_points":
            return ok_result(mode=mode, modulus=modulus, solutions=self_power_fixed_points(modulus), diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_index_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_base_conversion_radix_arithmetic(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "convert"))
    try:
        if mode == "convert":
            result = convert_base(str(payload["value"]), _read_int(payload, "source_base"), _read_int(payload, "target_base"))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "batch_convert":
            conversions = payload["conversions"]
            results = [
                convert_base(str(entry["value"]), int(entry["source_base"]), int(entry["target_base"]))
                for entry in conversions
            ]
            return ok_result(mode=mode, conversions=results, diagnostics=diagnostics)
        if mode == "arithmetic":
            result = radix_arithmetic(_read_int(payload, "base"), str(payload["lhs"]), str(payload["rhs"]), str(payload["operator"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_radix_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_radix_expansion_rational(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "fraction_to_expansion"))
    try:
        if mode == "fraction_to_expansion":
            result = rational_expansion(_read_int(payload, "numerator"), _read_int(payload, "denominator"), _read_int(payload, "base"))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "expansion_to_fraction":
            fraction = expansion_to_fraction(
                integer_part=str(payload.get("integer_part", "0")),
                nonrepeating=str(payload.get("nonrepeating", "")),
                repeating=str(payload.get("repeating", "")),
                base=_read_int(payload, "base"),
            )
            return ok_result(mode=mode, fraction=fraction, diagnostics=diagnostics)
        if mode == "finite_expansion_condition":
            result = terminating_base_condition(_read_int(payload, "numerator"), _read_int(payload, "denominator"))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return reject_result("invalid_radix_expansion_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_prime_pattern_search(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "prime_tuple"))
    try:
        if mode == "consecutive_composites":
            block = first_consecutive_composites(_read_int(payload, "count"))
            return ok_result(mode=mode, block=block, diagnostics=diagnostics)
        if mode == "prime_tuple":
            offsets = [int(value) for value in payload["offsets"]]
            tuples = prime_tuple_search(offsets, _read_int(payload, "count"))
            return ok_result(mode=mode, offsets=offsets, tuples=tuples, diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_prime_pattern_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_congruence_predicate_arithmetic(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "pairwise_congruence"))
    try:
        if mode == "pairwise_congruence":
            modulus = _read_int(payload, "modulus")
            pairs = [[int(a), int(b)] for a, b in payload["pairs"]]
            results = pairwise_congruence_results(modulus, pairs)
            return ok_result(mode=mode, modulus=modulus, results=results, diagnostics=diagnostics)
        if mode == "moduli_for_congruence":
            a = _read_int(payload, "a")
            b = _read_int(payload, "b")
            return ok_result(mode=mode, a=a, b=b, moduli=moduli_for_congruence(a, b), diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_congruence_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_p_adic_valuation_divisibility(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "valuation"))
    try:
        if mode == "valuation":
            prime = _read_int(payload, "prime")
            values = [int(value) for value in payload["values"]]
            return ok_result(
                mode=mode,
                prime=prime,
                valuations=[{"value": value, "valuation": p_adic_valuation(value, prime)} for value in values],
                diagnostics=diagnostics,
            )
        if mode == "divisibility_check":
            divisor = _read_int(payload, "divisor")
            values = [int(value) for value in payload["values"]]
            return ok_result(mode=mode, divisor=divisor, results=divisibility_results(divisor, values), diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_valuation_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_factorial_residue_wilson_fermat(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "factorial_residue"))
    try:
        if mode == "factorial_residue":
            modulus = _read_int(payload, "modulus")
            terms = [{"kind": str(entry.get("kind", "integer")), "value": int(entry["value"])} for entry in payload["terms"]]
            residue = factorial_product_mod(terms, modulus)
            return ok_result(mode=mode, modulus=modulus, residue=residue, diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_factorial_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_pseudoprime_carmichael(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "fermat_pseudoprime"))
    try:
        n = _read_int(payload, "n")
        if mode == "fermat_pseudoprime":
            base = _read_int(payload, "base")
            return ok_result(mode=mode, n=n, base=base, is_pseudoprime=is_fermat_pseudoprime(n, base), diagnostics=diagnostics)
        if mode == "euler_pseudoprime":
            base = _read_int(payload, "base")
            return ok_result(mode=mode, n=n, base=base, is_pseudoprime=is_euler_pseudoprime(n, base), diagnostics=diagnostics)
        if mode == "carmichael":
            return ok_result(mode=mode, n=n, is_carmichael=is_carmichael_number(n), diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_pseudoprime_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_classical_cipher_analysis(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "caesar_encrypt"))
    try:
        if mode == "language_score":
            text = str(payload["text"])
            return ok_result(mode=mode, text=text, score=english_score(text), diagnostics=diagnostics)
        if mode == "frequency_profile":
            text = str(payload["text"])
            return ok_result(mode=mode, profile=frequency_profile(text), diagnostics=diagnostics)
        if mode == "caesar_encrypt":
            text = str(payload["plaintext"])
            shift = _read_int(payload, "shift")
            return ok_result(mode=mode, ciphertext=caesar_transform(text, shift), diagnostics=diagnostics)
        if mode == "caesar_decrypt":
            text = str(payload["ciphertext"])
            shift = _read_int(payload, "shift")
            return ok_result(mode=mode, plaintext=caesar_transform(text, shift, decrypt=True), diagnostics=diagnostics)
        if mode == "shift_bruteforce":
            text = str(payload["ciphertext"])
            limit = int(payload.get("limit", 5))
            candidates = caesar_bruteforce(text, limit=limit)
            best = candidates[0] if candidates else None
            return ok_result(
                mode=mode,
                ciphertext=text,
                candidates=candidates,
                shift=None if best is None else best["shift"],
                plaintext=None if best is None else best["plaintext"],
                score=None if best is None else best["score"],
                diagnostics=diagnostics,
            )
        if mode == "caesar_crack":
            result = crack_caesar(str(payload["ciphertext"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "affine_encrypt":
            return ok_result(
                mode=mode,
                ciphertext=affine_transform(str(payload["plaintext"]), _read_int(payload, "a"), _read_int(payload, "b")),
                diagnostics=diagnostics,
            )
        if mode == "affine_decrypt":
            return ok_result(
                mode=mode,
                plaintext=affine_transform(str(payload["ciphertext"]), _read_int(payload, "a"), _read_int(payload, "b"), decrypt=True),
                diagnostics=diagnostics,
            )
        if mode == "affine_inverse_key":
            a = _read_int(payload, "a")
            b = _read_int(payload, "b")
            modulus = _read_int(payload, "modulus")
            inverse = mod_inverse(a, modulus)
            if inverse is None:
                return reject_result("invalid_affine_key", diagnostics=diagnostics)
            return ok_result(
                mode=mode,
                a=a,
                b=b,
                modulus=modulus,
                inverse_a=inverse,
                decrypt_multiplier=inverse,
                decrypt_shift=(-inverse * b) % modulus,
                diagnostics=diagnostics,
            )
        if mode == "affine_bruteforce":
            text = str(payload["ciphertext"])
            limit = int(payload.get("limit", 5))
            candidates = affine_bruteforce(text, limit=limit)
            best = candidates[0] if candidates else None
            return ok_result(
                mode=mode,
                ciphertext=text,
                candidates=candidates,
                a=None if best is None else best["a"],
                b=None if best is None else best["b"],
                plaintext=None if best is None else best["plaintext"],
                score=None if best is None else best["score"],
                diagnostics=diagnostics,
            )
        if mode == "affine_crack":
            result = crack_affine(str(payload["ciphertext"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "vigenere_encrypt":
            return ok_result(mode=mode, ciphertext=vigenere_transform(str(payload["plaintext"]), str(payload["key"])), diagnostics=diagnostics)
        if mode == "vigenere_decrypt":
            return ok_result(mode=mode, plaintext=vigenere_transform(str(payload["ciphertext"]), str(payload["key"]), decrypt=True), diagnostics=diagnostics)
        if mode == "vigenere_key_recovery":
            result = recover_vigenere_key(str(payload["ciphertext"]), max_key_length=int(payload.get("max_key_length", 12)))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "vernam_encrypt":
            plaintext_bits = str(payload["plaintext_bits"])
            keystream_bits = str(payload["keystream_bits"])
            return ok_result(
                mode=mode,
                plaintext_bits=plaintext_bits,
                keystream_bits=keystream_bits,
                ciphertext_bits=vernam_transform_bits(plaintext_bits, keystream_bits),
                diagnostics=diagnostics,
            )
        if mode == "vernam_decrypt":
            ciphertext_bits = str(payload["ciphertext_bits"])
            keystream_bits = str(payload["keystream_bits"])
            return ok_result(
                mode=mode,
                ciphertext_bits=ciphertext_bits,
                keystream_bits=keystream_bits,
                plaintext_bits=vernam_transform_bits(ciphertext_bits, keystream_bits),
                diagnostics=diagnostics,
            )
        if mode == "autokey_encrypt":
            result = autokey_encrypt(str(payload["plaintext"]), str(payload["seed"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "autokey_decrypt":
            result = autokey_decrypt(str(payload["ciphertext"]), str(payload["seed"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "hill_encrypt":
            result = hill_transform(
                str(payload["plaintext"]),
                [[int(entry) for entry in row] for row in payload["matrix"]],
                decrypt=False,
            )
            return ok_result(mode=mode, plaintext=str(payload["plaintext"]), diagnostics=diagnostics, **result)
        if mode == "hill_decrypt":
            result = hill_transform(
                str(payload["ciphertext"]),
                [[int(entry) for entry in row] for row in payload["matrix"]],
                decrypt=True,
            )
            return ok_result(mode=mode, ciphertext=str(payload["ciphertext"]), diagnostics=diagnostics, **result)
        if mode == "hill_key_recovery":
            result = recover_hill_key(
                [str(block) for block in payload["plaintext_blocks"]],
                [str(block) for block in payload["ciphertext_blocks"]],
            )
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "hill_fixed_points":
            result = hill_fixed_points([[int(entry) for entry in row] for row in payload["matrix"]])
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_classical_cipher_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_pm1_index_cable_design(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "max_pm1_index"))
    try:
        modulus = _read_int(payload, "modulus")
        if mode == "max_pm1_index":
            result = best_pm1_strides(modulus)
            return ok_result(mode=mode, modulus=modulus, diagnostics=diagnostics, **result)
        if mode == "stride_pm1_index":
            stride = _read_int(payload, "stride")
            return ok_result(mode=mode, modulus=modulus, stride=stride, pm1_index=pm1_index(modulus, stride), diagnostics=diagnostics)
        if mode == "cable_design":
            return ok_result(mode=mode, diagnostics=diagnostics, **cable_design(modulus))
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_pm1_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_quadratic_congruence_polynomial(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    try:
        a = _read_int(payload, "a")
        b = _read_int(payload, "b")
        c = _read_int(payload, "c")
        modulus = _read_int(payload, "modulus")
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_quadratic_congruence_payload", diagnostics=diagnostics)
    if modulus <= 0:
        return reject_result("invalid_modulus", diagnostics=diagnostics)
    return ok_result(
        a=a,
        b=b,
        c=c,
        modulus=modulus,
        solutions=solve_quadratic_congruence(a, b, c, modulus),
        diagnostics=diagnostics,
    )


def handle_pythagorean_triples(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "triples_up_to"))
    try:
        if mode == "triples_up_to":
            bound = _read_int(payload, "bound")
            primitive_only = bool(payload.get("primitive_only", False))
            triples = primitive_pythagorean_triples_up_to(bound) if primitive_only else all_pythagorean_triples_up_to(bound)
            return ok_result(mode=mode, bound=bound, primitive_only=primitive_only, triples=triples, diagnostics=diagnostics)
        if mode == "part_of_triple":
            n = _read_int(payload, "n")
            return ok_result(mode=mode, n=n, is_part=part_of_pythagorean_triple(n), diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_pythagorean_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_sum_of_squares_classification(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "two_square_representation"))
    try:
        n = _read_int(payload, "n")
        if n < 0:
            return reject_result("invalid_sum_of_squares_payload", diagnostics=diagnostics)
        if mode == "two_square_representation":
            representation = two_square_representation(n)
            return ok_result(mode=mode, n=n, has_representation=representation is not None, representation=representation, diagnostics=diagnostics)
        if mode == "two_square_test":
            representation = two_square_representation(n)
            return ok_result(mode=mode, n=n, is_sum_of_two_squares=representation is not None, representation=representation, diagnostics=diagnostics)
        if mode == "two_square_count":
            representations = two_square_representations(n)
            return ok_result(mode=mode, n=n, representation_count=len(representations), representations=representations, diagnostics=diagnostics)
        if mode == "three_square_representation":
            representation = three_square_representation(n)
            return ok_result(mode=mode, n=n, has_representation=representation is not None, representation=representation, diagnostics=diagnostics)
        if mode == "four_square_representation":
            representation = four_square_representation(n)
            return ok_result(mode=mode, n=n, has_representation=representation is not None, representation=representation, diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_sum_of_squares_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_sum_of_squares_pell(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "pell_minimal"))
    try:
        if mode == "pell_minimal":
            d = _read_int(payload, "d")
            return ok_result(mode=mode, d=d, minimal_solution=pell_minimal_solution(d), diagnostics=diagnostics)
        if mode == "pell_minimal_rhs":
            d = _read_int(payload, "d")
            rhs = _read_int(payload, "rhs")
            solutions = pell_solutions_for_rhs(d, rhs, count=1)
            return ok_result(mode=mode, d=d, rhs=rhs, minimal_solution=None if not solutions else solutions[0], diagnostics=diagnostics)
        if mode == "pell_has_solution":
            d = _read_int(payload, "d")
            rhs = _read_int(payload, "rhs")
            solutions = pell_solutions_for_rhs(d, rhs, count=1)
            return ok_result(mode=mode, d=d, rhs=rhs, has_solution=bool(solutions), witness=None if not solutions else solutions[0], diagnostics=diagnostics)
        if mode == "pell_first_solutions":
            d = _read_int(payload, "d")
            rhs = _read_int(payload, "rhs")
            count = _read_int(payload, "count")
            return ok_result(mode=mode, d=d, rhs=rhs, count=count, solutions=pell_solutions_for_rhs(d, rhs, count=count), diagnostics=diagnostics)
        if mode == "binary_quadratic_search":
            a = _read_int(payload, "a")
            b = _read_int(payload, "b")
            c = _read_int(payload, "c")
            relation = str(payload.get("relation", "plus"))
            return ok_result(
                mode=mode,
                a=a,
                b=b,
                c=c,
                relation=relation,
                solutions=binary_quadratic_solutions(a, b, c, relation=relation),
                diagnostics=diagnostics,
            )
        if mode == "conic_search":
            d = _read_int(payload, "d")
            bound = _read_int(payload, "bound")
            return ok_result(mode=mode, d=d, bound=bound, solutions=conic_solutions_x2_plus_dy2_eq_z2(d, bound), diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_pell_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_gaussian_integer_arithmetic(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "simplify"))
    try:
        if mode == "simplify":
            expressions = payload["expressions"]
            results = []
            for entry in expressions:
                value = (1, 0)
                factors = entry.get("factors")
                if factors:
                    factor_trace = []
                    for factor in factors:
                        base = (int(factor["real"]), int(factor["imag"]))
                        exponent = int(factor.get("exponent", 1))
                        factor_value = gaussian_pow(base, exponent)
                        value = (
                            value[0] * factor_value[0] - value[1] * factor_value[1],
                            value[0] * factor_value[1] + value[1] * factor_value[0],
                        )
                        factor_trace.append([base[0], base[1], exponent])
                    results.append({"input": factor_trace, "value": list(value)})
                    continue
                base = (int(entry["real"]), int(entry["imag"]))
                exponent = int(entry.get("exponent", 1))
                results.append({"input": [base[0], base[1], exponent], "value": list(gaussian_pow(base, exponent))})
            return ok_result(mode=mode, expressions=results, diagnostics=diagnostics)
        if mode == "divisibility_cases":
            cases = []
            for entry in payload["cases"]:
                alpha = (int(entry["alpha"][0]), int(entry["alpha"][1]))
                beta = (int(entry["beta"][0]), int(entry["beta"][1]))
                divides, quotient = gaussian_divides(alpha, beta)
                cases.append({"alpha": list(alpha), "beta": list(beta), "divides": divides, "quotient": None if quotient is None else list(quotient)})
            return ok_result(mode=mode, cases=cases, diagnostics=diagnostics)
        if mode == "divisible_lattice":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            return ok_result(mode=mode, alpha=list(alpha), basis=gaussian_lattice(alpha), diagnostics=diagnostics)
        if mode == "associates":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            return ok_result(mode=mode, alpha=list(alpha), associates=gaussian_associates(alpha), diagnostics=diagnostics)
        if mode == "division_with_remainder":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            beta = (int(payload["beta"][0]), int(payload["beta"][1]))
            return ok_result(mode=mode, alpha=list(alpha), beta=list(beta), diagnostics=diagnostics, **gaussian_division_with_remainder(alpha, beta))
        if mode == "gaussian_gcd":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            beta = (int(payload["beta"][0]), int(payload["beta"][1]))
            return ok_result(mode=mode, alpha=list(alpha), beta=list(beta), diagnostics=diagnostics, **gaussian_gcd(alpha, beta))
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_gaussian_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_gaussian_factorization(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "factorize"))
    try:
        alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
        if mode == "factorize":
            return ok_result(mode=mode, alpha=list(alpha), norm=gaussian_norm(alpha), factors=gaussian_factorization(alpha), diagnostics=diagnostics)
        if mode == "divisor_count":
            return ok_result(
                mode=mode,
                alpha=list(alpha),
                norm=gaussian_norm(alpha),
                factors=gaussian_factorization(alpha),
                divisor_count=gaussian_divisor_count(alpha),
                diagnostics=diagnostics,
            )
        if mode == "prime_test":
            return ok_result(
                mode=mode,
                alpha=list(alpha),
                norm=gaussian_norm(alpha),
                is_gaussian_prime=is_gaussian_prime(alpha),
                associates=gaussian_associates(alpha),
                diagnostics=diagnostics,
            )
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_gaussian_factorization_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)
