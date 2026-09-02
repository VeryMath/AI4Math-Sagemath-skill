#!/usr/bin/env python3
"""Run SageMath-flavored Python code from inside WSL."""

from __future__ import annotations

import argparse
import json
import os
import signal
import shutil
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

DEFAULT_TIMEOUT_SECONDS = 120
MAX_TIMEOUT_SECONDS = 3600
DEFAULT_MAX_OUTPUT_BYTES = 1024 * 1024
MAX_OUTPUT_BYTES = 16 * 1024 * 1024


def reject_windows_host() -> None:
    if os.name == "nt":
        raise SystemExit(
            "This runner must be run inside WSL, not from Windows Python. "
            "Open a WSL shell, cd into the skill directory, then run python3 scripts/sagemath_runner_wsl.py."
        )


def is_windows_conda(path: Path) -> bool:
    return path.as_posix().startswith("/mnt/c/")


def find_conda() -> str:
    candidates: list[Path] = []

    env_conda = os.environ.get("CONDA_EXE")
    if env_conda:
        candidates.append(Path(env_conda))

    discovered = shutil.which("conda")
    if discovered:
        candidates.append(Path(discovered))

    home = Path.home()
    candidates.extend(
        [
            home / "miniconda3" / "bin" / "conda",
            home / "miniconda3" / "condabin" / "conda",
        ]
    )

    seen: set[Path] = set()
    for candidate in candidates:
        candidate = candidate.expanduser()
        if candidate in seen:
            continue
        seen.add(candidate)
        if is_windows_conda(candidate):
            continue
        if candidate.exists() and os.access(candidate, os.X_OK):
            return str(candidate)

    raise SystemExit(
        "No Linux conda was found in WSL. Install Miniconda inside WSL first."
    )


def sage_python_command(conda: str, conda_env: str) -> list[str]:
    return [conda, "run", "-n", conda_env, "python"]


def command_supports_sage(command: list[str]) -> subprocess.CompletedProcess[str]:
    return _run_bounded(
        command + ["-c", PROBE], timeout=60, max_output_bytes=DEFAULT_MAX_OUTPUT_BYTES
    )


def _start_new_process_group() -> dict[str, object]:
    kwargs: dict[str, object] = {}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    return kwargs


def _terminate_process_group(process: subprocess.Popen[bytes]) -> None:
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
        pass


def _run_bounded(
    command: list[str], *, timeout: int, max_output_bytes: int
) -> subprocess.CompletedProcess[str]:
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
    parser.add_argument(
        "--conda-env",
        default=os.environ.get("SAGE_CONDA_ENV", "sagemath-env"),
        help="Conda environment inside WSL. Defaults to sagemath-env or SAGE_CONDA_ENV.",
    )
    args = parser.parse_args()
    if not 1 <= args.timeout <= MAX_TIMEOUT_SECONDS:
        parser.error(f"--timeout must be between 1 and {MAX_TIMEOUT_SECONDS} seconds")
    if not 1024 <= args.max_output_bytes <= MAX_OUTPUT_BYTES:
        parser.error(
            f"--max-output-bytes must be between 1024 and {MAX_OUTPUT_BYTES}"
        )

    reject_windows_host()
    conda = find_conda()
    command = sage_python_command(conda, args.conda_env)

    probe = command_supports_sage(command)
    if probe.returncode != 0:
        payload = {
            "runner": "wsl",
            "conda_environment": args.conda_env,
            "command": command,
            "returncode": probe.returncode,
            "stdout": probe.stdout,
            "stderr": probe.stderr,
        }
        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print("runner: wsl")
            print(f"conda_environment: {args.conda_env}")
            print(f"command: {' '.join(command)}")
            print("SageMath probe failed before running the target script.")
            if probe.stdout:
                print("\n[stdout]\n" + probe.stdout.rstrip())
            if probe.stderr:
                print("\n[stderr]\n" + probe.stderr.rstrip())
        return probe.returncode

    if args.script:
        code = Path(args.script).read_text(encoding="utf-8")
    else:
        code = sys.stdin.read()

    result = run_code(command, code, args.timeout, args.max_output_bytes)
    payload = {
        "runner": "wsl",
        "conda_environment": args.conda_env,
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
        print("runner: wsl")
        print(f"conda_environment: {args.conda_env}")
        print(f"command: {' '.join(command)}")
        print(f"returncode: {result.returncode}")
        if result.stdout:
            print("\n[stdout]\n" + result.stdout.rstrip())
        if result.stderr:
            print("\n[stderr]\n" + result.stderr.rstrip())
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
