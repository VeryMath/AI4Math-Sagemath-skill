#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchains.runtime.book_family_handlers import handle_base_conversion_radix_arithmetic
from toolchains.runtime.generic_skill_runner import run_adapter


if __name__ == "__main__":
    run_adapter("sage-base-conversion-radix-arithmetic", handle_base_conversion_radix_arithmetic)
