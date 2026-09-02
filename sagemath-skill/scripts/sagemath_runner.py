#!/usr/bin/env python3
"""Run SageMath-flavored Python code and report diagnostics."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path


PROBE = """
try:
    from sage.all import *
except Exception:
    from sageall import *
print(factor(2024))
R = PolynomialRing(QQ, names=("x",))
(x,) = R._first_ngens(1)
print((x**2 - 1).factor())
print(Matrix(ZZ, [[1, 2], [3, 4]]).det())
"""


RUNTIME_BLOCK_RE = re.compile(
    r"```sagemath-runtime\s*(\{.*?\})\s*```", re.DOTALL
)

DEFAULT_TIMEOUT_SECONDS = 120
MAX_TIMEOUT_SECONDS = 3600
DEFAULT_MAX_OUTPUT_BYTES = 1024 * 1024
MAX_OUTPUT_BYTES = 16 * 1024 * 1024


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def command_from(value: object) -> list[str] | None:
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    if isinstance(value, list) and value and all(isinstance(part, str) for part in value):
        return [part for part in value if part]
    return None


def local_runtime_commands() -> list[list[str]]:
    skill_file = skill_root() / "SKILL.md"
    if not skill_file.exists():
        return []
    try:
        text = skill_file.read_text(encoding="utf-8")
    except OSError:
        return []

    commands: list[list[str]] = []
    for match in RUNTIME_BLOCK_RE.finditer(text):
        try:
            runtime = json.loads(match.group(1))
        except json.JSONDecodeError:
            continue

        python_command = command_from(runtime.get("python_command"))
        if python_command:
            commands.append(python_command)

        sage_command = command_from(runtime.get("sage_command"))
        if sage_command:
            commands.append(sage_command + ["-python"])
    return commands


def candidate_python_commands() -> list[list[str]]:
    commands: list[list[str]] = []
    commands.extend(local_runtime_commands())

    env_python = os.environ.get("SAGE_PYTHON")
    if env_python:
        commands.append([env_python])

    sage = shutil.which("sage")
    if sage:
        commands.append([sage, "-python"])

    common_sage = Path("/usr/local/bin/sage")
    if common_sage.exists():
        commands.append([str(common_sage), "-python"])

    conda = shutil.which("conda")
    if conda:
        env_names = []
        preferred = os.environ.get("SAGE_CONDA_ENV")
        if preferred:
            env_names.append(preferred)
        env_names.extend(["sagemath-env", "sage_env", "sage", "sagemath"])
        seen = set()
        for env_name in env_names:
            if env_name in seen:
                continue
            seen.add(env_name)
            commands.append([conda, "run", "-n", env_name, "python"])

    python = shutil.which("python3") or shutil.which("python")
    if python:
        commands.append([python])

    unique_commands: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for command in commands:
        key = tuple(command)
        if key in seen:
            continue
        seen.add(key)
        unique_commands.append(command)
    return unique_commands


def _start_new_process_group() -> dict[str, object]:
    kwargs: dict[str, object] = {}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    return kwargs


def _terminate_process_group(process: subprocess.Popen[bytes]) -> None:
    """Terminate the child and descendants without following unrelated PIDs."""
    try:
        if os.name == "nt":
            if process.poll() is None:
                process.send_signal(signal.CTRL_BREAK_EVENT)
        else:
            os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                process.kill()
            else:
                os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, OSError):
        # The process may have exited between poll() and signal delivery.
        pass


def _run_bounded(
    command: list[str], *, timeout: int, max_output_bytes: int
) -> subprocess.CompletedProcess[str]:
    """Run a command with a total output budget and process-group cleanup."""
    process = subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        **_start_new_process_group(),
    )
    output: dict[str, bytearray] = {"stdout": bytearray(), "stderr": bytearray()}
    output_bytes = 0
    lock = threading.Lock()
    limit_reached = threading.Event()

    def read_stream(name: str, stream: object) -> None:
        nonlocal output_bytes
        assert hasattr(stream, "read")
        while True:
            chunk = stream.read(65536)  # type: ignore[union-attr]
            if not chunk:
                return
            with lock:
                remaining = max_output_bytes - output_bytes
                if remaining > 0:
                    output[name].extend(chunk[:remaining])
                    output_bytes += min(len(chunk), remaining)
                if len(chunk) > remaining:
                    limit_reached.set()
                    return

    threads = [
        threading.Thread(
            target=read_stream,
            args=(name, getattr(process, name)),
            daemon=True,
        )
        for name in ("stdout", "stderr")
    ]
    for thread in threads:
        thread.start()

    timed_out = False
    deadline = time.monotonic() + timeout
    while process.poll() is None:
        if limit_reached.is_set():
            _terminate_process_group(process)
            break
        if time.monotonic() >= deadline:
            timed_out = True
            _terminate_process_group(process)
            break
        time.sleep(0.01)
    if process.poll() is None:
        process.wait()
    for thread in threads:
        thread.join(timeout=2)
    for stream_name in ("stdout", "stderr"):
        stream = getattr(process, stream_name)
        if stream is not None:
            stream.close()

    result = subprocess.CompletedProcess(
        command,
        process.returncode,
        bytes(output["stdout"]).decode("utf-8", errors="replace"),
        bytes(output["stderr"]).decode("utf-8", errors="replace"),
    )
    result.timed_out = timed_out  # type: ignore[attr-defined]
    result.output_limited = limit_reached.is_set()  # type: ignore[attr-defined]
    result.output_bytes = output_bytes  # type: ignore[attr-defined]
    if timed_out:
        result.returncode = 124
    elif limit_reached.is_set():
        result.returncode = 125
    return result


def command_supports_sage(command: list[str]) -> bool:
    try:
        result = _run_bounded(
            command + ["-c", PROBE],
            timeout=20,
            max_output_bytes=DEFAULT_MAX_OUTPUT_BYTES,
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


def run_code(
    command: list[str],
    code: str,
    timeout: int,
    max_output_bytes: int = DEFAULT_MAX_OUTPUT_BYTES,
) -> subprocess.CompletedProcess[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as handle:
        handle.write(code)
        script_path = Path(handle.name)
    try:
        return _run_bounded(
            command + [str(script_path)],
            timeout=timeout,
            max_output_bytes=max_output_bytes,
        )
    finally:
        script_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", nargs="?", help="Python file to run. Reads stdin if omitted.")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS)
    parser.add_argument("--max-output-bytes", type=int, default=DEFAULT_MAX_OUTPUT_BYTES)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.timeout <= MAX_TIMEOUT_SECONDS:
        parser.error(f"--timeout must be between 1 and {MAX_TIMEOUT_SECONDS} seconds")
    if not 1024 <= args.max_output_bytes <= MAX_OUTPUT_BYTES:
        parser.error(
            f"--max-output-bytes must be between 1024 and {MAX_OUTPUT_BYTES}"
        )

    command = choose_command()
    if args.script:
        code = Path(args.script).read_text(encoding="utf-8")
    else:
        code = sys.stdin.read()
    result = run_code(command, code, args.timeout, args.max_output_bytes)
    payload = {
        "command": command,
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "timed_out": getattr(result, "timed_out", False),
        "output_limited": getattr(result, "output_limited", False),
        "output_bytes": getattr(result, "output_bytes", 0),
        "max_output_bytes": args.max_output_bytes,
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
