#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.number_theory import solve_two_var_linear_diophantine


def handle(payload, diagnostics):
    try:
        a = int(payload["a"])
        b = int(payload["b"])
        c = int(payload["c"])
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_diophantine", diagnostics=diagnostics)
    if a == 0 and b == 0:
        return reject_result("all_zero_coefficients", diagnostics=diagnostics)
    has_solution, d, solution, step = solve_two_var_linear_diophantine(a, b, c)
    diagnostics = {**diagnostics, "engine": "python-reference", "declared_runtime": "sage_contract"}
    return ok_result(
        has_solution=has_solution,
        gcd=d,
        particular_solution=solution,
        step_vector=step,
        residual_check=None if solution is None else a * solution[0] + b * solution[1],
        diagnostics=diagnostics,
    )


if __name__ == "__main__":
    run_adapter("sage-linear-diophantine", handle)
