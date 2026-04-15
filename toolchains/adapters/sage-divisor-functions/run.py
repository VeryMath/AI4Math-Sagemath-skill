#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.number_theory import divisor_count_from_factorization, divisor_sum_from_factorization, prime_factorization
from toolchains.runtime.sage_support import runtime_diagnostics, sage_factorization


def handle(payload, diagnostics):
    try:
        n = int(payload["n"])
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_positive_integer", diagnostics=diagnostics)
    if n <= 0:
        return reject_result("invalid_positive_integer", diagnostics=diagnostics)
    factors = sage_factorization(n)
    if factors is None:
        factors = prime_factorization(n)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=False)
    else:
        diagnostics = runtime_diagnostics(diagnostics, using_sage=True)
    return ok_result(
        factorization=factors,
        tau=divisor_count_from_factorization(factors),
        sigma=divisor_sum_from_factorization(factors),
        diagnostics=diagnostics,
    )


if __name__ == "__main__":
    run_adapter("sage-divisor-functions", handle)
