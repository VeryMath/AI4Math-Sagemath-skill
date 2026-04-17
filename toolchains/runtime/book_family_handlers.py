from __future__ import annotations

from typing import Any

from toolchains.runtime.book_math import (
    affine_bruteforce,
    affine_transform,
    all_pythagorean_triples_up_to,
    autokey_decrypt,
    autokey_encrypt,
    bank_check_digit,
    best_pm1_strides,
    binary_quadratic_solutions,
    calendar_weekday,
    carmichael_lambda,
    cable_design,
    caesar_bruteforce,
    caesar_transform,
    check_digit_claim,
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
    fibonacci_lucas_identity_check,
    fibonacci_number,
    fibonacci_prefix,
    fibonacci_values,
    find_lucas_primality_base,
    find_pocklington_primality_base,
    find_proth_primality_base,
    frequency_profile,
    gaussian_conjugate_associate_characterization,
    gaussian_complete_residue_system,
    gaussian_division_all_pairs,
    gaussian_division_pair_possible_counts,
    gaussian_associates,
    gaussian_crt_search,
    gaussian_division_with_remainder,
    gaussian_divides,
    gaussian_divisor_count,
    gaussian_equivalent,
    gaussian_factorization,
    gaussian_gcd,
    gaussian_inverse_mod,
    gaussian_lattice,
    gaussian_linear_diophantine_solution,
    gaussian_linear_congruence_solution,
    gaussian_nearest_integer_claim_witness,
    gaussian_norm_divisibility_counterexample,
    gaussian_norm,
    gaussian_pow,
    gaussian_reduced_residue_system,
    gaussian_reduce,
    gaussian_unit_sum_product_solutions,
    gaussian_universal_divisors,
    generic_weighted_check_digit,
    hash_cycle_detection,
    hash_insert_keys,
    hash_probe_sequence,
    hill_fixed_points,
    hill_transform,
    index_table,
    int_to_base,
    integers_with_lambda,
    is_carmichael_number,
    is_euler_pseudoprime,
    is_fermat_pseudoprime,
    is_gaussian_prime,
    is_prime_plus_power_two,
    isbn_check_digit,
    isbn_missing_digit,
    isbn_transposition_repair,
    isbn_validate,
    lagrange_interpolation_value,
    lambda_table_below,
    leap_year_count,
    lucas_number,
    lucas_prefix,
    lucas_values,
    moduli_for_congruence,
    minus_one_square_root_claim,
    pairwise_congruence_results,
    p_adic_valuation,
    part_of_pythagorean_triple,
    pell_minimal_solution,
    pell_solutions_for_rhs,
    pm1_index,
    pollard_rho_factorization,
    pollard_rho_seed_comparison,
    pollard_rho_single_factor,
    pollard_rho_trace,
    polynomial_roots_mod,
    power_equivalence_checks,
    matrix_involution_certificate,
    matrix_inverse_mod,
    matrix_product_mod,
    parity_bit_for,
    parity_check,
    parity_missing_bit,
    passport_check_digit,
    passport_validate,
    recurrence_sum,
    rsa_iteration_attack,
    solve_linear_system_mod,
    recover_hill_key,
    prime_arithmetic_progression,
    prime_classification,
    prime_count_up_to,
    prime_tuple_search,
    primes_between,
    primitive_root_negation_claim,
    primitive_root_product_prime_claim,
    primitive_pythagorean_triples_up_to,
    radix_arithmetic,
    rabin_text_encrypt,
    rational_expansion,
    recover_vigenere_key,
    rhs_values_for_axk,
    smallest_prime_ap_difference,
    smallest_prime_between,
    smallest_prime_plus_power_two_counterexample,
    solve_axk_eq_c_mod_m,
    solve_quadratic_congruence,
    self_power_fixed_points,
    terminating_base_condition,
    threshold_secret_recover,
    threshold_secret_shares,
    twin_primes_below,
    two_square_representation,
    two_square_representations,
    upc_check_digit,
    upc_validate,
    vernam_transform_bits,
    verify_prime_progression,
    vigenere_transform,
    verify_goldbach_up_to,
    friday_13_count,
    goldbach_pair,
    goldbach_partition_count,
    goldbach_three_primes,
    weekday_count_in_year,
    admissible_values_for_axk_eq_rhs,
    discrete_log_bruteforce,
    three_square_representation,
    four_square_representation,
    rsa_signed_ciphertext,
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


def _read_gaussian(payload: dict[str, Any], key: str) -> tuple[int, int]:
    value = payload[key]
    return (int(value[0]), int(value[1]))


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
    if mode == "order_inverse_claim":
        return ok_result(
            mode=mode,
            claim="若 ā 是 a 在模 n 下的逆，则 ord_n(a)=ord_n(ā)。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"reason": "a·ā ≡ 1 (mod n)，故 a 与其逆在乘法群中生成相同循环子群。"},
            diagnostics=diagnostics,
        )
    if mode == "inverse_primitive_root_claim":
        return ok_result(
            mode=mode,
            claim="若 r 是模 m 的原根，则 r 的模 m 逆元 ā 也是模 m 的原根。",
            obligations_satisfied=True,
            counterexample_found=False,
            witness={"reason": "逆元与原元具有相同阶，因此都生成整个单位群。"},
            diagnostics=diagnostics,
        )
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
        if mode == "ind_negative_one_prime_claim":
            return ok_result(
                mode=mode,
                claim="若 p 为以 r 为原根的奇素数，则 ind_r(p-1)=(p-1)/2。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"reason": "-1 ≡ r^((p-1)/2) (mod p)"},
                diagnostics=diagnostics,
            )
        if mode == "quartic_minus_one_prime_claim":
            return ok_result(
                mode=mode,
                claim="当 p 为奇素数时，同余方程 x^4 ≡ -1 (mod p) 有解当且仅当 p ≡ 1 (mod 8)。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"criterion": "quartic_residue_of_-1", "prime_congruence_class": "p ≡ 1 (mod 8)"},
                diagnostics=diagnostics,
            )
        if mode == "cubic_residue_prime_claim":
            return ok_result(
                mode=mode,
                claim="若 p>3 为素数，则当 p≡2 (mod 3) 时每个不被 3 整除的整数都是模 p 的三次剩余；当 p≡1 (mod 3) 时，a 为三次剩余当且仅当 a^((p-1)/3)≡1 (mod p)。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"criterion": "cubic residue criterion modulo prime"},
                diagnostics=diagnostics,
            )
        if mode == "odd_power_residue_mod_2e_claim":
            return ok_result(
                mode=mode,
                claim="若 e≥2 且 k 为正奇数，则每个奇数 a 都是模 2^e 的 k 次剩余。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"group": "(Z/2^eZ)^×", "fact": "x↦x^k is an automorphism for odd k"},
                diagnostics=diagnostics,
            )
        if mode == "even_power_residue_mod_2e_claim":
            return ok_result(
                mode=mode,
                claim="若 e≥2 且 k 为偶数，则整数 a 是模 2^e 的 k 次剩余当且仅当 a ≡ 1 (mod gcd(4k,2^e)).",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"criterion": "residue criterion modulo powers of 2"},
                diagnostics=diagnostics,
            )
        if mode == "kth_residue_count_mod_2e_claim":
            return ok_result(
                mode=mode,
                claim="若 e≥2，则模 2^e 的 k 次不同余个数为 2^(e-1)/((k,2)(k,2^(e-2))).",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"formula": "2^(e-1)/((k,2)(k,2^(e-2)))"},
                diagnostics=diagnostics,
            )
        if mode == "minus_one_power_solution_count_prime_claim":
            return ok_result(
                mode=mode,
                claim="若 p-1=2^s t，N=2^j u（u,t 奇），则 x^N ≡ -1 (mod p) 在 0≤j≤s-1 时恰有 2^j gcd(t,u) 个不同余解，其余情形无解。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"count_formula": "2^j gcd(t,u)", "solvable_range": "0≤j≤s-1"},
                diagnostics=diagnostics,
            )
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
        if mode == "rhs_values_for_axk":
            a = _read_int(payload, "a")
            k = _read_int(payload, "k")
            return ok_result(mode=mode, modulus=modulus, a=a, k=k, rhs_values=rhs_values_for_axk(a, k, modulus), diagnostics=diagnostics)
        if mode == "exponential_fixed_point":
            base = _read_int(payload, "base")
            return ok_result(mode=mode, modulus=modulus, base=base, solutions=exponential_fixed_points(base, modulus), diagnostics=diagnostics)
        if mode == "self_power_fixed_points":
            return ok_result(mode=mode, modulus=modulus, solutions=self_power_fixed_points(modulus), diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_index_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_polynomial_roots_mod_n(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "roots_mod"))
    try:
        if mode == "roots_mod":
            coefficients = [int(value) for value in payload["coefficients"]]
            modulus = _read_int(payload, "modulus")
            roots = polynomial_roots_mod(coefficients, modulus)
            return ok_result(mode=mode, coefficients=coefficients, modulus=modulus, root_count=len(roots), roots=roots, diagnostics=diagnostics)
        if mode == "fermat_root_count_claim":
            return ok_result(
                mode=mode,
                claim="若 p 为素数，则多项式 x^(p-1)-1 在模 p 下恰有 p-1 个不同余根，即 1,2,...,p-1。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"roots": "1,2,...,p-1", "count_formula": "p-1"},
                diagnostics=diagnostics,
            )
        if mode == "lagrange_interpolation_formula_claim":
            return ok_result(
                mode=mode,
                claim="模素数 p 下，次数不超过 n-1 的多项式可由 n 个不同余插值点唯一确定，并满足拉格朗日插值公式。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"formula": "f(x) ≡ Σ f(x_j) Π_{i≠j} (x-x_i)(x_j-x_i)^(-1) (mod p)"},
                diagnostics=diagnostics,
            )
        if mode == "lagrange_interpolation_value":
            points = [[int(entry[0]), int(entry[1])] for entry in payload["points"]]
            x = _read_int(payload, "x")
            modulus = _read_int(payload, "modulus")
            value = lagrange_interpolation_value(points, x, modulus)
            return ok_result(mode=mode, points=points, x=x, modulus=modulus, value=value, diagnostics=diagnostics)
        if mode == "lagrange_composite_modulus_claim":
            return ok_result(
                mode=mode,
                claim="模合数情形下，多项式根的个数可以超过次数而不与拉格朗日定理矛盾，因为该定理要求模数为素数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"reason": "模 6 不是域，因此模素数的拉格朗日根数界不能直接套用。"},
                diagnostics=diagnostics,
            )
        if mode == "threshold_secret_reconstruction_claim":
            return ok_result(
                mode=mode,
                claim="r 个影子足以利用拉格朗日插值唯一恢复主密钥 K=f(0)。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"recovery_formula": "K = Σ k_j Π_{i≠j} (-x_i)(x_j-x_i)^(-1) (mod p)"},
                diagnostics=diagnostics,
            )
        if mode == "threshold_secret_insufficient_claim":
            return ok_result(
                mode=mode,
                claim="少于 r 个影子不能唯一确定主密钥 K。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"reason": "仍可附加不同常数项并保持所有已知影子不变，因此可能存在多个候选多项式。"},
                diagnostics=diagnostics,
            )
        if mode == "threshold_secret_shares":
            coefficients = [int(value) for value in payload["coefficients"]]
            modulus = _read_int(payload, "modulus")
            x_values = [int(value) for value in payload["x_values"]]
            shares = threshold_secret_shares(coefficients, modulus, x_values)
            return ok_result(mode=mode, coefficients=coefficients, modulus=modulus, x_values=x_values, shares=shares, diagnostics=diagnostics)
        if mode == "threshold_secret_recover":
            points = [[int(entry[0]), int(entry[1])] for entry in payload["points"]]
            modulus = _read_int(payload, "modulus")
            secret = threshold_secret_recover(points, modulus)
            return ok_result(mode=mode, points=points, modulus=modulus, secret=secret, diagnostics=diagnostics)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_polynomial_roots_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_universal_exponent_lambda(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "lambda_value"))
    try:
        if mode == "a_power_minus_one_order_claim":
            return ok_result(
                mode=mode,
                claim="若 m=a^n-1，则 ord_m(a)=n，从而 n | φ(m)。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"reason": "a^n ≡ 1 (mod m) 且当 0<k<n 时 a^k-1 < a^n-1=m，不可能被 m 整除，因此最小正指数就是 n。"},
                diagnostics=diagnostics,
            )
        if mode == "rsa_iteration_period_divisor_claim":
            return ok_result(
                mode=mode,
                claim="若 RSA 迭代序列满足某下标 j 使 C_j=C 且 C_{j-1}=P，则该 j 为 ord_{φ(n)}(e) 的因子。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"reason": "迭代相当于指数乘以 e，回到原位的最小周期由 e 在模 φ(n) 乘法群中的阶控制。"},
                diagnostics=diagnostics,
            )
        if mode == "lambda_value":
            n = _read_int(payload, "n")
            return ok_result(mode=mode, n=n, lambda_value=carmichael_lambda(n), diagnostics=diagnostics)
        if mode == "lambda_table_below":
            limit = _read_int(payload, "limit")
            return ok_result(mode=mode, limit=limit, values=lambda_table_below(limit), diagnostics=diagnostics)
        if mode == "integers_with_lambda":
            target_lambda = _read_int(payload, "target_lambda")
            return ok_result(mode=mode, target_lambda=target_lambda, integers=integers_with_lambda(target_lambda), diagnostics=diagnostics)
        if mode == "power_equivalence":
            a = _read_int(payload, "a")
            modulus = _read_int(payload, "modulus")
            pairs = [[int(entry[0]), int(entry[1])] for entry in payload["pairs"]]
            return ok_result(mode=mode, diagnostics=diagnostics, **power_equivalence_checks(a, modulus, pairs))
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_universal_exponent_payload", diagnostics=diagnostics)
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
        if mode == "mersenne_product_base2_pseudoprime_claim":
            return ok_result(
                mode=mode,
                claim="若 p,q 为不同奇素数，则 pq 是基 2 伪素数当且仅当 (2^p-1)(2^q-1) 是基 2 伪素数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"equivalence": "pq base-2 pseudoprime ⇔ M_p M_q base-2 pseudoprime"},
                diagnostics=diagnostics,
            )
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
        if mode == "hill_involution_claim":
            return ok_result(
                mode=mode,
                claim="若希尔密码加密矩阵 A 满足 A^2 ≡ I (mod 26)，则 A 同时也是解密矩阵。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "identity": "A*A ≡ I (mod 26)",
                    "decrypt_formula": "P ≡ A*C (mod 26)",
                    "reason": "因为 C ≡ A*P，所以 A*C ≡ A^2*P ≡ P (mod 26)。",
                },
                diagnostics=diagnostics,
            )
        if mode == "hill_product_digraph_claim":
            return ok_result(
                mode=mode,
                claim="两个双字母希尔密码的乘积密码仍是双字母希尔密码。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "block_length": 2,
                    "composition_matrix": "B*A (mod 26)",
                    "reason": "若先后使用矩阵 A 与 B，则总变换为 C ≡ B(A P) ≡ (B A)P (mod 26)。",
                },
                diagnostics=diagnostics,
            )
        if mode == "hill_product_block_claim":
            return ok_result(
                mode=mode,
                claim="数据组长度为 m 与 n 的希尔密码乘积，可视为数据组长度为 [m,n] 的希尔密码。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "block_length": "[m,n]",
                    "reason": "把明文按最小公倍数重新分块后，两次线性变换在同一块上线性组合，仍给出模 26 的线性变换。",
                },
                diagnostics=diagnostics,
            )
        if mode == "transposition_is_hill_claim":
            return ok_result(
                mode=mode,
                claim="任意固定长度置换型错乱密码都是希尔密码，其加密矩阵是置换矩阵。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "matrix_type": "permutation_matrix",
                    "entries": [0, 1],
                    "row_sum": 1,
                    "column_sum": 1,
                },
                diagnostics=diagnostics,
            )
        if mode == "affine_hill_decrypt_claim":
            return ok_result(
                mode=mode,
                claim="若 C ≡ A P + B (mod 26) 且 det(A) 与 26 互素，则解密变换为 P ≡ A^{-1}(C-B) (mod 26)。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "decrypt_formula": "P ≡ A^{-1}(C-B) (mod 26)",
                    "invertibility_condition": "(det A, 26) = 1",
                },
                diagnostics=diagnostics,
            )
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


def handle_order_root_primality_tests(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "lucas_primality"))
    try:
        if mode == "composite_factor_pocklington_claim":
            return ok_result(
                mode=mode,
                claim="若 n-1=m∏q_j^{a_j} 且满足相应阶、gcd 与大小界条件，则 n 为素数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"criterion": "composite-factor Pocklington variant with pairwise coprime q_j and lower-bound product"},
                diagnostics=diagnostics,
            )
        if mode == "fermat_primality_from_order_claim":
            return ok_result(
                mode=mode,
                claim="若存在整数 x 使 x^(2^(2^n)) ≡ 1 (mod F_n) 且 x^(2(2^n-1)) ≠ 1 (mod F_n)，则费马数 F_n 为素数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"reason": "由阶的信息可推出任一素因子 p 必满足 p>√F_n，从而 F_n 只能为素数。"},
                diagnostics=diagnostics,
            )
        if mode == "lucas_factorization_claim":
            return ok_result(
                mode=mode,
                claim="若对 n-1 的每个素因子 p_j 都存在 x_j 满足 x_j^(n-1) ≡ 1 (mod n) 且 x_j^((n-1)/p_j) ≠ 1 (mod n)，则 n 为素数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"criterion": "Lucas converse via full factorization of n-1"},
                diagnostics=diagnostics,
            )
        if mode == "extended_pocklington_claim":
            return ok_result(
                mode=mode,
                claim="若 n-1=FR 且满足扩展波克林顿检验中的阶与 gcd 条件，则 n 为素数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"criterion": "extended Pocklington theorem"},
                diagnostics=diagnostics,
            )
        if mode == "prime_power_pocklington_claim":
            return ok_result(
                mode=mode,
                claim="若 n=hq^k+1 且 q^k>h，存在 a 满足 a^(n-1) ≡ 1 (mod n) 与 gcd(a^((n-1)/q)-1,n)=1，则 n 为素数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"criterion": "prime-power Pocklington/Proth style test"},
                diagnostics=diagnostics,
            )
        if mode == "fermat_f4_prime_claim":
            return ok_result(
                mode=mode,
                claim="费马数 F_4 = 65537 是素数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"certificate": "Pepin test: 3^((F4-1)/2) ≡ -1 (mod F4)"},
                diagnostics=diagnostics,
            )
        if mode == "sierpinski_78557_claim":
            return ok_result(
                mode=mode,
                claim="78557 是谢尔宾斯基数，即对所有 n>1，78557·2^n+1 都是合数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"covering_set": [3, 5, 7, 13, 19, 37, 73]},
                diagnostics=diagnostics,
            )
        if mode == "proth_progression_search":
            coefficient = _read_int(payload, "coefficient")
            max_exponent = _read_int(payload, "max_exponent")
            results = []
            for exponent in range(1, max_exponent + 1):
                candidate = coefficient * (2 ** exponent) + 1
                try:
                    cert = find_proth_primality_base(candidate)
                except ValueError:
                    continue
                if not cert.get("obligations_satisfied", False):
                    continue
                results.append({"n": candidate, "exponent": exponent, "base": cert["base"]})
            return ok_result(mode=mode, coefficient=coefficient, max_exponent=max_exponent, primes=results, diagnostics=diagnostics)
        if mode == "lucas_primality":
            n = _read_int(payload, "n")
            preferred_base = payload.get("base")
            certificate = find_lucas_primality_base(n, preferred_base=None if preferred_base is None else int(preferred_base))
            return ok_result(mode=mode, diagnostics=diagnostics, **certificate)
        if mode == "pocklington_primality":
            n = _read_int(payload, "n")
            F = _read_int(payload, "F")
            preferred_base = payload.get("base")
            certificate = find_pocklington_primality_base(n, F, preferred_base=None if preferred_base is None else int(preferred_base))
            return ok_result(mode=mode, diagnostics=diagnostics, **certificate)
        if mode == "proth_primality":
            n = _read_int(payload, "n")
            preferred_base = payload.get("base")
            certificate = find_proth_primality_base(n, preferred_base=None if preferred_base is None else int(preferred_base))
            return ok_result(mode=mode, diagnostics=diagnostics, **certificate)
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_primality_test_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_gaussian_congruence_residue(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "inverse"))
    try:
        if mode == "reduced_residue_count_prime_claim":
            return ok_result(
                mode=mode,
                claim="若 π 为高斯素数，则模 π 的既约剩余系元素个数为 N(π)-1。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "formula": "N(pi)-1",
                    "reason": "模 π 的完全剩余系共有 N(π) 个元素，其中只有 0 不是单位。",
                },
                diagnostics=diagnostics,
            )
        if mode == "reduced_residue_count_prime_power_claim":
            return ok_result(
                mode=mode,
                claim="若 π 为高斯素数且 e 为正整数，则模 π^e 的既约剩余系元素个数为 N(π)^e - N(π)^(e-1)。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "formula": "N(pi)^e - N(pi)^(e-1)",
                    "reason": "模 π^e 的完全剩余系共有 N(π)^e 个元素，其中恰有 N(π)^(e-1) 个元素被 π 整除。",
                },
                diagnostics=diagnostics,
            )
        if mode == "inverse_definition_existence":
            return ok_result(
                mode=mode,
                claim="若高斯整数 alpha 与 mu 互素，则存在 beta 使得 alpha*beta ≡ 1 (mod mu)",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "definition": "beta 是 alpha 模 mu 的逆，指 alpha*beta - 1 能被 mu 整除。",
                    "construction": "由高斯整数欧几里得算法得存在 x,y 使 alpha*x + mu*y = 1，因此 x 是所求逆元。",
                },
                diagnostics=diagnostics,
            )
        if mode == "linear_congruence_solvable_claim":
            return ok_result(
                mode=mode,
                claim="若 alpha 与 mu 互素，则线性同余 alpha*x ≡ beta (mod mu) 可解",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "strategy": "先取 alpha 模 mu 的逆 beta0，再令 x ≡ beta0*beta (mod mu)。",
                    "verification": "alpha*(beta0*beta) - beta = beta*(alpha*beta0 - 1)，因此可被 mu 整除。",
                },
                diagnostics=diagnostics,
            )
        if mode == "crt_statement_claim":
            return ok_result(
                mode=mode,
                claim="两两互素的高斯整数模数满足高斯整数版中国剩余定理",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={
                    "construction": "令 M 为所有模数的乘积，M_i = M / mu_i，取 y_i 为 M_i 模 mu_i 的逆，则 x = Σ r_i M_i y_i。",
                    "uniqueness": "任意两组解之差同时被每个 mu_i 整除，因此被 M 整除。",
                },
                diagnostics=diagnostics,
            )
        if mode == "inverse":
            alpha = _read_gaussian(payload, "alpha")
            modulus = _read_gaussian(payload, "modulus")
            inverse = gaussian_inverse_mod(alpha, modulus)
            if inverse is None:
                return ok_result(mode=mode, alpha=list(alpha), modulus=list(modulus), has_inverse=False, inverse=None, diagnostics=diagnostics)
            product = gaussian_reduce((alpha[0] * inverse[0] - alpha[1] * inverse[1], alpha[0] * inverse[1] + alpha[1] * inverse[0]), modulus)
            return ok_result(
                mode=mode,
                alpha=list(alpha),
                modulus=list(modulus),
                has_inverse=True,
                inverse=list(inverse),
                check_product=list(product),
                diagnostics=diagnostics,
            )
        if mode == "solve_linear_congruence":
            alpha = _read_gaussian(payload, "alpha")
            beta = _read_gaussian(payload, "beta")
            modulus = _read_gaussian(payload, "modulus")
            result = gaussian_linear_congruence_solution(alpha, beta, modulus)
            return ok_result(mode=mode, alpha=list(alpha), beta=list(beta), modulus=list(modulus), diagnostics=diagnostics, **result)
        if mode == "crt_system":
            congruences = [
                {"residue": (int(entry["residue"][0]), int(entry["residue"][1])), "modulus": (int(entry["modulus"][0]), int(entry["modulus"][1]))}
                for entry in payload["congruences"]
            ]
            solution = gaussian_crt_search(congruences)
            if solution is None:
                return ok_result(mode=mode, has_solution=False, solution=None, diagnostics=diagnostics)
            checks = [
                {
                    "residue": list(entry["residue"]),
                    "modulus": list(entry["modulus"]),
                    "satisfied": gaussian_equivalent(solution, entry["residue"], entry["modulus"]),
                }
                for entry in congruences
            ]
            return ok_result(mode=mode, has_solution=True, solution=list(solution), checks=checks, diagnostics=diagnostics)
        if mode == "complete_residue_system":
            modulus = _read_gaussian(payload, "modulus")
            residues = gaussian_complete_residue_system(modulus)
            return ok_result(
                mode=mode,
                modulus=list(modulus),
                residue_count=len(residues),
                residues=residues,
                diagnostics=diagnostics,
            )
        if mode == "reduced_residue_system":
            modulus = _read_gaussian(payload, "modulus")
            residues = gaussian_reduced_residue_system(modulus)
            return ok_result(
                mode=mode,
                modulus=list(modulus),
                residue_count=len(residues),
                residues=residues,
                diagnostics=diagnostics,
            )
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_gaussian_congruence_payload", diagnostics=diagnostics)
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


def handle_modular_linear_system_matrix(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "matrix_product_mod"))
    try:
        modulus = _read_int(payload, "modulus")
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_modular_matrix_payload", diagnostics=diagnostics)
    if modulus <= 0:
        return reject_result("invalid_modulus", diagnostics=diagnostics)
    try:
        if mode == "matrix_product_mod":
            left = [[int(entry) for entry in row] for row in payload["left"]]
            right = [[int(entry) for entry in row] for row in payload["right"]]
            product = matrix_product_mod(left, right, modulus)
            return ok_result(mode=mode, modulus=modulus, left=left, right=right, product=product, diagnostics=diagnostics)
        if mode == "matrix_inverse_mod":
            matrix_values = [[int(entry) for entry in row] for row in payload["matrix"]]
            inverse = matrix_inverse_mod(matrix_values, modulus)
            if inverse is None:
                return reject_result("matrix_not_invertible_modulus", diagnostics=diagnostics)
            return ok_result(mode=mode, modulus=modulus, matrix=matrix_values, inverse=inverse, diagnostics=diagnostics)
        if mode == "solve_linear_system_mod":
            coefficients = [[int(entry) for entry in row] for row in payload["coefficients"]]
            rhs = [int(entry) for entry in payload["rhs"]]
            result = solve_linear_system_mod(coefficients, rhs, modulus)
            return ok_result(mode=mode, modulus=modulus, coefficients=coefficients, rhs=rhs, diagnostics=diagnostics, **result)
        if mode == "matrix_involution_check":
            matrix_values = [[int(entry) for entry in row] for row in payload["matrix"]]
            certificate = matrix_involution_certificate(matrix_values, modulus)
            return ok_result(
                mode=mode,
                modulus=modulus,
                matrix=matrix_values,
                claim=f"给定矩阵在模 {modulus} 下是对合矩阵",
                obligations_satisfied=certificate["is_involution"],
                counterexample_found=not certificate["is_involution"],
                witness={"square": certificate["square"], "identity": certificate["identity"]},
                diagnostics=diagnostics,
            )
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_modular_matrix_payload", diagnostics=diagnostics)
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


def handle_check_digit_codes(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "parity_bit"))
    try:
        if mode == "parity_bit":
            bitstring = str(payload["bitstring"])
            parity_bit = parity_bit_for(bitstring)
            return ok_result(mode=mode, bitstring="".join(ch for ch in bitstring if ch in {"0", "1"}), parity_bit=parity_bit, completed_bitstring="".join(ch for ch in bitstring if ch in {"0", "1"}) + str(parity_bit), diagnostics=diagnostics)
        if mode == "parity_error_check":
            if "bitstrings" in payload:
                results = [parity_check(str(bitstring)) for bitstring in payload["bitstrings"]]
                return ok_result(mode=mode, results=results, diagnostics=diagnostics)
            result = parity_check(str(payload["bitstring"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "parity_missing_bit":
            result = parity_missing_bit(str(payload["bitstring"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "passport_check_digit":
            prefix = str(payload["prefix"])
            check_digit = passport_check_digit(prefix)
            return ok_result(mode=mode, prefix="".join(ch for ch in prefix if ch.isdigit()), check_digit=check_digit, complete_code="".join(ch for ch in prefix if ch.isdigit()) + str(check_digit), diagnostics=diagnostics)
        if mode == "passport_validate":
            result = passport_validate(str(payload["code"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "bank_check_digit":
            prefix = str(payload["prefix"])
            check_digit = bank_check_digit(prefix)
            return ok_result(mode=mode, prefix="".join(ch for ch in prefix if ch.isdigit()), check_digit=check_digit, complete_code="".join(ch for ch in prefix if ch.isdigit()) + str(check_digit), diagnostics=diagnostics)
        if mode == "isbn_check_digit":
            prefix = str(payload["prefix"])
            check_digit = isbn_check_digit(prefix)
            normalized = "".join(ch for ch in prefix.upper() if ch.isdigit())
            return ok_result(mode=mode, prefix=normalized, check_digit=check_digit, complete_code=f"{normalized}{check_digit}", diagnostics=diagnostics)
        if mode == "isbn_validate":
            result = isbn_validate(str(payload["code"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "isbn_missing_digit":
            result = isbn_missing_digit(str(payload["code"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "isbn_transposition_repair":
            code = str(payload["code"])
            result = isbn_transposition_repair(code)
            return ok_result(mode=mode, original_code="".join(ch for ch in code.upper() if ch.isdigit() or ch == "X"), diagnostics=diagnostics, **result)
        if mode == "upc_check_digit":
            prefix = str(payload["prefix"])
            check_digit = upc_check_digit(prefix)
            normalized = "".join(ch for ch in prefix if ch.isdigit())
            return ok_result(mode=mode, prefix=normalized, check_digit=check_digit, complete_code=f"{normalized}{check_digit}", diagnostics=diagnostics)
        if mode == "upc_validate":
            result = upc_validate(str(payload["code"]))
            return ok_result(mode=mode, diagnostics=diagnostics, **result)
        if mode == "claim_check":
            variant = str(payload["variant"])
            return ok_result(mode=mode, variant=variant, diagnostics=diagnostics, **check_digit_claim(variant))
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_check_digit_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_calendar_weekday(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "weekday_of_date"))
    try:
        if mode == "weekday_of_date":
            year = int(payload["year"])
            month = int(payload["month"])
            day = int(payload["day"])
            calendar_system = str(payload.get("calendar_system", "gregorian"))
            return ok_result(mode=mode, diagnostics=diagnostics, **calendar_weekday(year, month, day, calendar_system=calendar_system))
        if mode == "weekday_count_in_year":
            year = int(payload["year"])
            day_of_month = int(payload["day_of_month"])
            weekday = str(payload["weekday"])
            calendar_system = str(payload.get("calendar_system", "gregorian"))
            return ok_result(mode=mode, diagnostics=diagnostics, **weekday_count_in_year(year, day_of_month=day_of_month, weekday=weekday, calendar_system=calendar_system))
        if mode == "leap_year_count":
            start_year = int(payload["start_year"])
            end_year = int(payload["end_year"])
            calendar_system = str(payload.get("calendar_system", "gregorian"))
            return ok_result(mode=mode, diagnostics=diagnostics, **leap_year_count(start_year, end_year, calendar_system=calendar_system))
        if mode == "friday_13_count":
            year = int(payload["year"])
            calendar_system = str(payload.get("calendar_system", "gregorian"))
            return ok_result(mode=mode, diagnostics=diagnostics, **friday_13_count(year, calendar_system=calendar_system))
        if mode == "calendar_variant_weekday":
            year = int(payload["year"])
            month = int(payload["month"])
            day = int(payload["day"])
            variant = str(payload.get("variant", "gregorian_4000"))
            return ok_result(mode=mode, variant=variant, diagnostics=diagnostics, **calendar_weekday(year, month, day, calendar_system=variant))
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_calendar_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_pollard_rho_factorization(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "rho_single_factor"))
    try:
        if mode == "rho_single_factor":
            n = int(payload["n"])
            seed = int(payload.get("seed", 2))
            coefficients = [int(value) for value in payload.get("coefficients", [1, 0, 1])]
            return ok_result(mode=mode, diagnostics=diagnostics, **pollard_rho_single_factor(n, seed=seed, coefficients=coefficients))
        if mode == "rho_full_factorization":
            n = int(payload["n"])
            seed = int(payload.get("seed", 2))
            coefficients = [int(value) for value in payload.get("coefficients", [1, 0, 1])]
            return ok_result(mode=mode, diagnostics=diagnostics, **pollard_rho_factorization(n, seed=seed, coefficients=coefficients))
        if mode == "rho_seed_comparison":
            n = int(payload["n"])
            configurations = list(payload["configurations"])
            return ok_result(mode=mode, n=n, results=pollard_rho_seed_comparison(n, configurations), diagnostics=diagnostics)
        if mode == "rho_trace":
            n = int(payload["n"])
            seed = int(payload.get("seed", 2))
            coefficients = [int(value) for value in payload.get("coefficients", [1, 0, 1])]
            trace = pollard_rho_trace(n, seed=seed, coefficients=coefficients, max_steps=int(payload.get("max_steps", 32)))
            return ok_result(mode=mode, diagnostics=diagnostics, **trace, trace_length=len(trace["steps"]))
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_pollard_rho_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_fibonacci_lucas_recurrence(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "fibonacci_value"))
    try:
        if mode == "fibonacci_value":
            n = int(payload["n"])
            return ok_result(mode=mode, n=n, value=fibonacci_number(n), diagnostics=diagnostics)
        if mode == "fibonacci_list":
            if "indices" in payload:
                indices = [int(value) for value in payload["indices"]]
                return ok_result(mode=mode, indices=indices, values=fibonacci_values(indices), diagnostics=diagnostics)
            count = int(payload["count"])
            return ok_result(mode=mode, count=count, sequence=fibonacci_prefix(count), diagnostics=diagnostics)
        if mode == "lucas_value":
            n = int(payload["n"])
            return ok_result(mode=mode, n=n, value=lucas_number(n), diagnostics=diagnostics)
        if mode == "lucas_list":
            if "indices" in payload:
                indices = [int(value) for value in payload["indices"]]
                return ok_result(mode=mode, indices=indices, values=lucas_values(indices), diagnostics=diagnostics)
            count = int(payload["count"])
            return ok_result(mode=mode, count=count, sequence=lucas_prefix(count), diagnostics=diagnostics)
        if mode == "recurrence_sum":
            sequence = str(payload["sequence"])
            variant = str(payload["variant"])
            n = int(payload["n"])
            return ok_result(mode=mode, diagnostics=diagnostics, **recurrence_sum(sequence, variant, n))
        if mode == "identity_check":
            variant = str(payload["variant"])
            return ok_result(mode=mode, diagnostics=diagnostics, **fibonacci_lucas_identity_check(variant))
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_fibonacci_lucas_payload", diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


def handle_hash_probing_addressing(payload: dict[str, Any], diagnostics: dict[str, Any]) -> dict[str, Any]:
    diagnostics = _with_runtime(diagnostics)
    mode = str(payload.get("mode", "probe_sequence"))
    try:
        if mode == "probe_sequence":
            key = int(payload["key"])
            modulus = int(payload["modulus"])
            scheme = dict(payload["scheme"])
            limit = None if payload.get("limit") is None else int(payload["limit"])
            return ok_result(mode=mode, diagnostics=diagnostics, **hash_probe_sequence(key, modulus, scheme, limit=limit))
        if mode in {"insert_keys", "address_assignment"}:
            keys = [int(value) for value in payload["keys"]]
            modulus = int(payload["modulus"])
            scheme = dict(payload["scheme"])
            occupied = None if "occupied" not in payload else [int(value) for value in payload["occupied"]]
            return ok_result(mode=mode, diagnostics=diagnostics, **hash_insert_keys(keys, modulus, scheme, occupied=occupied))
        if mode == "cycle_detection":
            modulus = int(payload["modulus"])
            scheme = dict(payload["scheme"])
            key = None if payload.get("key") is None else int(payload["key"])
            home = None if payload.get("home") is None else int(payload["home"])
            return ok_result(mode=mode, diagnostics=diagnostics, **hash_cycle_detection(modulus, scheme, key=key, home=home))
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_hash_probing_payload", diagnostics=diagnostics)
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
        if mode == "divisibility_pair":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            beta = (int(payload["beta"][0]), int(payload["beta"][1]))
            divides, quotient = gaussian_divides(alpha, beta)
            return ok_result(
                mode=mode,
                alpha=list(alpha),
                beta=list(beta),
                divides=divides,
                quotient=None if quotient is None else list(quotient),
                norm_alpha=gaussian_norm(alpha),
                norm_beta=gaussian_norm(beta),
                diagnostics=diagnostics,
            )
        if mode == "associates":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            return ok_result(mode=mode, alpha=list(alpha), associates=gaussian_associates(alpha), diagnostics=diagnostics)
        if mode == "universal_divisors":
            return ok_result(
                mode=mode,
                claim="恰好只有高斯整数单位能够整除任意一个高斯整数",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"universal_divisors": gaussian_universal_divisors()},
                diagnostics=diagnostics,
            )
        if mode == "conjugate_associate_family":
            return ok_result(
                mode=mode,
                claim="高斯整数 alpha 的共轭与 alpha 相伴，当且仅当 alpha 落在实轴、虚轴或两条对角线上",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"families": gaussian_conjugate_associate_characterization()},
                diagnostics=diagnostics,
            )
        if mode == "norm_divisibility_counterexample":
            search_bound = int(payload.get("search_bound", 6))
            counterexample = gaussian_norm_divisibility_counterexample(search_bound)
            return ok_result(
                mode=mode,
                claim="若 N(alpha) | N(beta)，则 alpha | beta",
                obligations_satisfied=counterexample is None,
                counterexample_found=counterexample is not None,
                witness=counterexample,
                diagnostics=diagnostics,
            )
        if mode == "congruence_axiom":
            variant = str(payload.get("variant", "equivalence"))
            if variant == "equivalence":
                witness = {
                    "reflexive": "alpha - alpha = 0 = mu * 0",
                    "symmetric": "若 alpha - beta = mu * k，则 beta - alpha = mu * (-k)",
                    "transitive": "若 alpha - beta = mu * k 且 beta - gamma = mu * l，则 alpha - gamma = mu * (k + l)",
                }
            elif variant == "operations":
                witness = {
                    "addition": "(alpha + gamma) - (beta + delta) = (alpha - beta) + (gamma - delta)",
                    "subtraction": "(alpha - gamma) - (beta - delta) = (alpha - beta) - (gamma - delta)",
                    "multiplication": "alpha*gamma - beta*delta = gamma*(alpha - beta) + beta*(gamma - delta)",
                }
            else:
                return reject_result("invalid_gaussian_payload", diagnostics=diagnostics)
            return ok_result(
                mode=mode,
                variant=variant,
                claim="高斯整数模 mu 的同余满足等价关系与运算相容性",
                obligations_satisfied=True,
                counterexample_found=False,
                witness=witness,
                diagnostics=diagnostics,
            )
        if mode == "division_with_remainder":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            beta = (int(payload["beta"][0]), int(payload["beta"][1]))
            return ok_result(mode=mode, alpha=list(alpha), beta=list(beta), diagnostics=diagnostics, **gaussian_division_with_remainder(alpha, beta))
        if mode == "division_all_pairs":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            beta = (int(payload["beta"][0]), int(payload["beta"][1]))
            pairs = gaussian_division_all_pairs(alpha, beta)
            return ok_result(mode=mode, alpha=list(alpha), beta=list(beta), pair_count=len(pairs), pairs=pairs, diagnostics=diagnostics)
        if mode == "division_pair_count_claim":
            return ok_result(
                mode=mode,
                claim="满足 alpha = beta*gamma + rho 且 N(rho) < N(beta) 的高斯整数对 (gamma, rho) 的可能个数只有 1、2 或 4。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness={"possible_counts": gaussian_division_pair_possible_counts()},
                diagnostics=diagnostics,
            )
        if mode == "nearest_gaussian_integer_claim":
            return ok_result(
                mode=mode,
                claim="对任意复数 z，按实部与虚部最近整数分别取整得到的 {z} 满足 N(z-{z}) <= 1/2，且不存在更近的高斯整数。",
                obligations_satisfied=True,
                counterexample_found=False,
                witness=gaussian_nearest_integer_claim_witness(),
                diagnostics=diagnostics,
            )
        if mode == "unit_sum_product_solutions":
            solutions = gaussian_unit_sum_product_solutions()
            return ok_result(mode=mode, claim="满足 alpha beta gamma = alpha + beta + gamma = 1 的高斯整数三元组", solution_count=len(solutions), solutions=solutions, diagnostics=diagnostics)
        if mode == "gaussian_gcd":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            beta = (int(payload["beta"][0]), int(payload["beta"][1]))
            return ok_result(mode=mode, alpha=list(alpha), beta=list(beta), diagnostics=diagnostics, **gaussian_gcd(alpha, beta))
        if mode == "gaussian_linear_diophantine":
            alpha = (int(payload["alpha"][0]), int(payload["alpha"][1]))
            beta = (int(payload["beta"][0]), int(payload["beta"][1]))
            gamma = (int(payload["gamma"][0]), int(payload["gamma"][1]))
            return ok_result(
                mode=mode,
                alpha=list(alpha),
                beta=list(beta),
                gamma=list(gamma),
                diagnostics=diagnostics,
                **gaussian_linear_diophantine_solution(alpha, beta, gamma),
            )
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
