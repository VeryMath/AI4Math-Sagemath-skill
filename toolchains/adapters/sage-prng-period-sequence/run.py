#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.number_theory import (
    fibonacci_mod_sequence,
    lcg_sequence,
    middle_square_sequence,
    multiplicative_order,
    solve_linear_congruence,
)

PURE_MULTIPLICATIVE_PERIOD_MAX_MODULUS = 100000


def recover_lcg_parameters(modulus: int, x0: int, x2: int, x3: int) -> list[dict[str, int]]:
    solutions = []
    for a in range(modulus):
        c = (x3 - a * x2) % modulus
        x1 = (a * x0 + c) % modulus
        if (a * x1 + c) % modulus == x2 and (a * x2 + c) % modulus == x3:
            solutions.append({"a": a, "c": c, "x1": x1})
    return solutions


def iterate_until_repeat(seed: int, transition, max_steps: int) -> tuple[list[int], int | None]:
    value = seed
    seen = {value: 0}
    sequence: list[int] = []
    period: int | None = None
    for index in range(max_steps):
        value = transition(value)
        sequence.append(value)
        if value in seen:
            period = index + 1 - seen[value]
            break
        seen[value] = index + 1
    return sequence, period


def handle(payload, diagnostics):
    mode = payload.get("mode")
    diagnostics = {**diagnostics, "engine": "python-reference", "declared_runtime": "sage_contract"}
    if mode == "lcg":
        try:
            terms = int(payload["terms"])
            a = int(payload["a"])
            c = int(payload["c"])
            modulus = int(payload["modulus"])
            seed = int(payload["seed"])
            sequence, period = lcg_sequence(a, c, modulus, seed, terms)
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, sequence=sequence, period=period, diagnostics=diagnostics)
    if mode == "middle_square":
        try:
            terms = int(payload["terms"])
            seed = int(payload["seed"])
            width = int(payload["width"])
            sequence, period = middle_square_sequence(seed, width, terms)
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, sequence=sequence, period=period, diagnostics=diagnostics)
    if mode == "fibonacci_mod":
        try:
            terms = int(payload["terms"])
            modulus = int(payload["modulus"])
            x0 = int(payload["x0"])
            x1 = int(payload["x1"])
            sequence, period = fibonacci_mod_sequence(modulus, x0, x1, terms)
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        return ok_result(mode=mode, sequence=sequence, period=period, diagnostics=diagnostics)
    if mode == "recover_lcg_parameters":
        try:
            modulus = int(payload["modulus"])
            x0 = int(payload["x0"])
            x2 = int(payload["x2"])
            x3 = int(payload["x3"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        solutions = recover_lcg_parameters(modulus, x0, x2, x3)
        return ok_result(mode=mode, modulus=modulus, x0=x0, x2=x2, x3=x3, solutions=solutions, diagnostics=diagnostics)
    if mode == "multiplier_from_consecutive":
        try:
            modulus = int(payload["modulus"])
            current = int(payload["current"])
            nxt = int(payload["next"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        has_solution, multipliers, reduced_modulus = solve_linear_congruence(current, nxt, modulus)
        return ok_result(
            mode=mode,
            modulus=modulus,
            current=current,
            next=nxt,
            has_solution=has_solution,
            multipliers=multipliers,
            reduced_modulus=reduced_modulus,
            diagnostics=diagnostics,
        )
    if mode == "power_generator":
        try:
            modulus = int(payload["modulus"])
            exponent = int(payload["exponent"])
            seed = int(payload["seed"])
            max_steps = int(payload.get("max_steps", max(2, modulus + 1)))
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        if modulus <= 0 or max_steps <= 0:
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        sequence, period = iterate_until_repeat(seed % modulus, lambda value: pow(value, exponent, modulus), max_steps)
        return ok_result(mode=mode, modulus=modulus, exponent=exponent, seed=seed, sequence=sequence, period=period, diagnostics=diagnostics)
    if mode == "pure_multiplicative_period":
        try:
            modulus = int(payload["modulus"])
            multiplier = int(payload["multiplier"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        if modulus <= 0:
            return reject_result("invalid_generator_payload", diagnostics=diagnostics)
        if modulus > PURE_MULTIPLICATIVE_PERIOD_MAX_MODULUS:
            return reject_result("generator_modulus_too_large", diagnostics=diagnostics)
        period = multiplicative_order(multiplier, modulus)
        return ok_result(mode=mode, modulus=modulus, multiplier=multiplier, period=period, diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


if __name__ == "__main__":
    run_adapter("sage-prng-period-sequence", handle)
