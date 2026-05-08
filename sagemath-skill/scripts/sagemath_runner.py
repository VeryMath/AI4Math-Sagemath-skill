#!/usr/bin/env python3
"""Run SageMath-flavored Python code and report diagnostics."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


PROBE = """
try:
    from sage.all import *
except Exception:
    from sageall import *
print(factor(2024))
"""


def candidate_python_commands() -> list[list[str]]:
    commands: list[list[str]] = []
    env_python = os.environ.get("SAGE_PYTHON")
    if env_python:
        commands.append([env_python])

    sage = shutil.which("sage")
    if sage:
        commands.append([sage, "-python"])

    conda = shutil.which("conda")
    if conda:
        env_names = []
        preferred = os.environ.get("SAGE_CONDA_ENV")
        if preferred:
            env_names.append(preferred)
        env_names.extend(["sage_env", "sage", "sagemath"])
        seen = set()
        for env_name in env_names:
            if env_name in seen:
                continue
            seen.add(env_name)
            commands.append([conda, "run", "-n", env_name, "python"])

    python = shutil.which("python3") or shutil.which("python")
    if python:
        commands.append([python])

    return commands


def command_supports_sage(command: list[str]) -> bool:
    try:
        result = subprocess.run(
            command + ["-c", PROBE],
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=20,
        )
    except Exception:
        return False
    return result.returncode == 0


def choose_command() -> list[str]:
    for command in candidate_python_commands():
        if command_supports_sage(command):
            return command
    raise SystemExit(
        "No Python command with SageMath import support was found. "
        "Activate the conda SageMath environment, set SAGE_PYTHON, or install SageMath."
    )


def run_code(command: list[str], code: str, timeout: int) -> subprocess.CompletedProcess[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as handle:
        handle.write(code)
        script_path = Path(handle.name)
    try:
        return subprocess.run(
            command + [str(script_path)],
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
        )
    finally:
        script_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", nargs="?", help="Python file to run. Reads stdin if omitted.")
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    command = choose_command()
    if args.script:
        code = Path(args.script).read_text(encoding="utf-8")
    else:
        code = sys.stdin.read()
    result = run_code(command, code, args.timeout)
    payload = {
        "command": command,
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"command: {' '.join(command)}")
        print(f"returncode: {result.returncode}")
        if result.stdout:
            print("\n[stdout]\n" + result.stdout.rstrip())
        if result.stderr:
            print("\n[stderr]\n" + result.stderr.rstrip())
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
