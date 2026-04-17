#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.generic_skill_runner import ok_result, reject_result, run_adapter


def handle(payload, diagnostics):
    try:
        mode = str(payload["mode"])
        base = int(payload["base"])
        exponent = int(payload["exponent"])
    except (KeyError, TypeError, ValueError):
        return reject_result("invalid_mode", diagnostics=diagnostics)
    diagnostics = {**diagnostics, "engine": "python-reference", "declared_runtime": "sage_contract"}
    if mode == "pow_residue":
        try:
            modulus = int(payload["modulus"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_modulus", diagnostics=diagnostics)
        if modulus <= 0:
            return reject_result("invalid_modulus", diagnostics=diagnostics)
        return ok_result(mode=mode, residue=pow(base, exponent, modulus), modulus=modulus, radix=None, diagnostics=diagnostics)
    if mode == "radix_last_digit":
        try:
            radix = int(payload["radix"])
        except (KeyError, TypeError, ValueError):
            return reject_result("invalid_radix", diagnostics=diagnostics)
        if radix <= 1:
            return reject_result("invalid_radix", diagnostics=diagnostics)
        return ok_result(mode=mode, residue=pow(base, exponent, radix), modulus=None, radix=radix, diagnostics=diagnostics)
    return reject_result("invalid_mode", diagnostics=diagnostics)


if __name__ == "__main__":
    run_adapter("sage-modular-power-euler-fermat", handle)
