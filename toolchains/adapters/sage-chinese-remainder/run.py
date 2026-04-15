#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.number_theory import solve_crt
from toolchains.runtime.sage_support import runtime_diagnostics, sage_crt_system


def handle(payload, diagnostics):
    congruences = payload.get("congruences")
    if not isinstance(congruences, list) or not congruences:
        return reject_result("invalid_system", diagnostics=diagnostics)
    for entry in congruences:
        try:
            if int(entry["modulus"]) <= 0:
                return reject_result("invalid_modulus", diagnostics=diagnostics)
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_system", diagnostics=diagnostics)
    sage_result = sage_crt_system(congruences)
    if sage_result is None:
        has_solution, solution, modulus = solve_crt(congruences)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=False)
    else:
        has_solution, solution, modulus = sage_result
        diagnostics = runtime_diagnostics(diagnostics, using_sage=True)
    selected_solution = solution
    least_positive_solution = None
    has_solution_in_range = has_solution
    lower_bound = payload.get("lower_bound")
    upper_bound = payload.get("upper_bound")
    least_positive = bool(payload.get("least_positive"))
    if has_solution and solution is not None and modulus is not None:
        least_positive_solution = solution if solution > 0 else modulus
        if least_positive:
            selected_solution = least_positive_solution
        if lower_bound is not None:
            try:
                lower_bound = int(lower_bound)
                if selected_solution is None:
                    selected_solution = solution
                if selected_solution < lower_bound:
                    step = (lower_bound - selected_solution + modulus - 1) // modulus
                    selected_solution += step * modulus
            except (TypeError, ValueError):
                lower_bound = None
        if upper_bound is not None:
            try:
                upper_bound = int(upper_bound)
                if selected_solution is None:
                    selected_solution = solution
                has_solution_in_range = selected_solution <= upper_bound
                if not has_solution_in_range:
                    selected_solution = None
            except (TypeError, ValueError):
                upper_bound = None
    return ok_result(
        has_solution=has_solution,
        solution=solution,
        modulus=modulus,
        least_positive_solution=least_positive_solution,
        selected_solution=selected_solution,
        has_solution_in_range=has_solution_in_range,
        diagnostics=diagnostics,
    )


if __name__ == "__main__":
    run_adapter("sage-chinese-remainder", handle)
