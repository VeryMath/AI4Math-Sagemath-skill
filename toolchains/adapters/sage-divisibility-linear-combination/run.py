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
    mode = payload.get("mode")
    diagnostics = {**diagnostics, "engine": "python-reference", "declared_runtime": "sage_contract"}
    if mode == "divisibility":
        try:
            dividend = int(payload["dividend"])
            divisor = int(payload["divisor"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_divisor", diagnostics=diagnostics)
        if divisor == 0:
            return reject_result("invalid_divisor", diagnostics=diagnostics)
        is_divisible = dividend % divisor == 0
        return ok_result(
            mode=mode,
            is_divisible=is_divisible,
            quotient=None if not is_divisible else dividend // divisor,
            has_witness=None,
            witness=None,
            gcd=None,
            target_check=None,
            diagnostics=diagnostics,
        )
    if mode == "linear_combination":
        try:
            a = int(payload["a"])
            b = int(payload["b"])
            target = int(payload["target"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_linear_combination", diagnostics=diagnostics)
        has_solution, d, solution, _ = solve_two_var_linear_diophantine(a, b, target)
        target_check = None if solution is None else a * solution[0] + b * solution[1]
        return ok_result(
            mode=mode,
            is_divisible=None,
            quotient=None,
            has_witness=has_solution,
            witness=solution,
            gcd=d,
            target_check=target_check,
            diagnostics=diagnostics,
        )
    return reject_result("invalid_mode", diagnostics=diagnostics)


if __name__ == "__main__":
    run_adapter("sage-divisibility-linear-combination", handle)
