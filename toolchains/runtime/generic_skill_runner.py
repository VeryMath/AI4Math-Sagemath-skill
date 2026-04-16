from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Callable


REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def detect_environment() -> dict[str, Any]:
    return {
        "sage_available": shutil.which("sage") is not None,
        "opencode_available": shutil.which("opencode") is not None,
        "codex_available": shutil.which("codex") is not None,
        "venv_python_available": (REPO_ROOT / ".venv" / "bin" / "python").exists(),
        "repo_root": str(REPO_ROOT),
    }


def ok_result(*, diagnostics: dict[str, Any] | None = None, **fields: Any) -> dict[str, Any]:
    result = {"status": "ok", **fields}
    result["diagnostics"] = diagnostics or {}
    return result


def reject_result(reason: str, *, diagnostics: dict[str, Any] | None = None, **fields: Any) -> dict[str, Any]:
    result = {"status": "reject", "reason": reason, **fields}
    result["diagnostics"] = diagnostics or {}
    return result


def blocked_result(blockers: list[str], *, diagnostics: dict[str, Any] | None = None, **fields: Any) -> dict[str, Any]:
    result = {"status": "blocked", "blockers": blockers, **fields}
    result["diagnostics"] = diagnostics or {}
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a math skill adapter from JSON input.")
    parser.add_argument("--input", required=True, help="JSON object payload")
    return parser.parse_args()


def load_payload(raw_json: str) -> dict[str, Any]:
    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Invalid JSON input: {exc}") from exc
    if not isinstance(payload, dict):
        raise SystemExit("Adapter input must be a JSON object")
    return payload


def emit(result: dict[str, Any]) -> None:
    json.dump(result, sys.stdout, ensure_ascii=False, sort_keys=True)
    sys.stdout.write("\n")


def run_adapter(skill_id: str, handler: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]) -> None:
    args = parse_args()
    payload = load_payload(args.input)
    diagnostics = detect_environment()
    diagnostics["skill_id"] = skill_id
    result = handler(payload, diagnostics)
    emit(result)
