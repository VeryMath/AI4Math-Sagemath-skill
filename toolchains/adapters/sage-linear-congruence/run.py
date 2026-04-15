#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.number_theory import solve_linear_congruence


def handle(payload, diagnostics):
    try:
        a = int(payload["a"])
        b = int(payload["b"])
        modulus = int(payload["modulus"])
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_linear_congruence", diagnostics=diagnostics)
    if modulus <= 0:
        return reject_result("invalid_modulus", diagnostics=diagnostics)
    has_solution, solutions, solution_modulus = solve_linear_congruence(a, b, modulus)
    diagnostics = {**diagnostics, "engine": "python-reference", "declared_runtime": "sage_contract"}
    return ok_result(
        has_solution=has_solution,
        solutions=solutions,
        solution_modulus=solution_modulus,
        diagnostics=diagnostics,
    )


if __name__ == "__main__":
    run_adapter("sage-linear-congruence", handle)
