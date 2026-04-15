#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter
from toolchains.runtime.number_theory import (
    best_rational_approximation_for_bound,
    continued_fraction_rational,
    convergents,
    e_continued_fraction_terms,
)
from toolchains.runtime.sage_support import runtime_diagnostics, sage_continued_fraction_rational


def handle(payload, diagnostics):
    mode = payload.get("mode")
    if mode == "rational":
        try:
            numerator = int(payload["numerator"])
            denominator = int(payload["denominator"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_rational", diagnostics=diagnostics)
        if denominator == 0:
            return reject_result("invalid_rational", diagnostics=diagnostics)
        sage_result = sage_continued_fraction_rational(numerator, denominator)
        if sage_result is None:
            parts = continued_fraction_rational(numerator, denominator)
            convs = convergents(parts)
            diagnostics = runtime_diagnostics(diagnostics, using_sage=False)
        else:
            parts = sage_result["partial_quotients"]
            convs = sage_result["convergents"]
            diagnostics = runtime_diagnostics(diagnostics, using_sage=True)
        max_denominator = int(payload.get("max_denominator", abs(denominator)))
        return ok_result(
            mode=mode,
            partial_quotients=parts,
            convergents=convs,
            best_approximation=best_rational_approximation_for_bound(parts, max_denominator),
            diagnostics=diagnostics,
        )
    if mode == "e_convergents":
        try:
            term_count = int(payload["term_count"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_term_count", diagnostics=diagnostics)
        if term_count <= 0:
            return reject_result("invalid_term_count", diagnostics=diagnostics)
        parts = e_continued_fraction_terms(term_count)
        convs = convergents(parts)
        max_denominator = int(payload.get("max_denominator", convs[-1][1]))
        diagnostics = runtime_diagnostics(diagnostics, using_sage=False)
        return ok_result(
            mode=mode,
            partial_quotients=parts,
            convergents=convs,
            best_approximation=best_rational_approximation_for_bound(parts, max_denominator),
            diagnostics=diagnostics,
        )
    return reject_result("invalid_mode", diagnostics=diagnostics)


if __name__ == "__main__":
    run_adapter("sage-continued-fraction", handle)
