#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.number_theory import extended_gcd
from toolchains.runtime.sage_support import runtime_diagnostics, sage_xgcd


def handle(payload, diagnostics):
    try:
        a = int(payload["a"])
        b = int(payload["b"])
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_integer_pair", diagnostics=diagnostics)
    if a == 0 and b == 0:
        return reject_result("all_zero", diagnostics=diagnostics)
    sage_result = sage_xgcd(a, b)
    if sage_result is None:
        d, x, y = extended_gcd(a, b)
        diagnostics = runtime_diagnostics(diagnostics, using_sage=False)
    else:
        d, x, y = sage_result
        diagnostics = runtime_diagnostics(diagnostics, using_sage=True)
    return ok_result(
        gcd=d,
        coefficients=[x, y],
        identity_lhs=a * x + b * y,
        normalized_pair=[a, b],
        diagnostics=diagnostics,
    )


if __name__ == "__main__":
    run_adapter("sage-gcd-bezout", handle)
