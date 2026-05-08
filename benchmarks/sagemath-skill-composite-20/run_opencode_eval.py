#!/usr/bin/env python3
"""Run the composite SageMath skill benchmark through OpenCode."""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path
from typing import Any


PROMPT_TEMPLATE = """Use the sagemath-skill. Do not edit files.

You are running composite benchmark case {id}.

Title:
{title}

Mathematical domains:
{domains}

Mathematical requirement:
{requirement}

Expected skill behavior:
- call the skill tool with name "sagemath-skill";
- search the SageMath reference using the skill search script from the skill directory;
- use these search queries as starting points: {search_queries};
- inspect at least one relevant reference path, preferably among: {expected_paths};
- compose a SageMath Python workflow that combines the relevant APIs;
- run SageMath code through the skill's scripts/sagemath_runner.py when feasible.

Expected experiment result:
{expected_result}

Return a concise JSON object with these keys:
used_skill, searched_domains, reference_paths, combined_tools, sage_code,
execution_status, observed_result, expected_result_match, notes.
"""


def load_cases(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload["cases"]


def build_prompt(case: dict[str, Any]) -> str:
    invocation = case["expected_skill_invocation"]
    return PROMPT_TEMPLATE.format(
        id=case["id"],
        title=case["title"],
        domains=", ".join(case["domains"]),
        requirement=case["requirement"],
        search_queries=", ".join(invocation["search_queries"]),
        expected_paths=", ".join(invocation["expected_reference_paths"]),
        expected_result=case["expected_experiment_result"],
    )


def parse_events(raw: str) -> tuple[list[dict[str, Any]], list[str]]:
    events: list[dict[str, Any]] = []
    malformed: list[str] = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            malformed.append(line)
    return events, malformed


def summarize_events(case: dict[str, Any], events: list[dict[str, Any]], returncode: int) -> dict[str, Any]:
    tool_calls: list[dict[str, Any]] = []
    text_parts: list[str] = []
    session_ids: list[str] = []
    cost = 0.0
    tokens_total = 0

    for event in events:
        session_id = event.get("sessionID")
        if session_id and session_id not in session_ids:
            session_ids.append(session_id)
        part = event.get("part") or {}
        if event.get("type") == "tool_use" or part.get("type") == "tool":
            state = part.get("state") or {}
            tool_calls.append(
                {
                    "tool": part.get("tool"),
                    "status": state.get("status"),
                    "input": state.get("input"),
                    "title": state.get("title") or part.get("title"),
                    "metadata": state.get("metadata") or part.get("metadata"),
                }
            )
        if event.get("type") == "text" or part.get("type") == "text":
            text = part.get("text")
            if text:
                text_parts.append(text)
        if part.get("type") == "step-finish":
            cost += float(part.get("cost") or 0)
            tokens_total += int(((part.get("tokens") or {}).get("total")) or 0)

    skill_calls = [
        call
        for call in tool_calls
        if call.get("tool") == "skill"
        and ((call.get("input") or {}).get("name") == "sagemath-skill")
    ]
    bash_commands = [
        (call.get("input") or {}).get("command", "")
        for call in tool_calls
        if call.get("tool") == "bash"
    ]
    search_commands = [cmd for cmd in bash_commands if "sage_ref_search.py" in cmd]
    runner_commands = [cmd for cmd in bash_commands if "sagemath_runner.py" in cmd]

    return {
        "id": case["id"],
        "title": case["title"],
        "domains": case["domains"],
        "requirement": case["requirement"],
        "expected_result": case["expected_experiment_result"],
        "returncode": returncode,
        "session_ids": session_ids,
        "skill_call_count": len(skill_calls),
        "search_command_count": len(search_commands),
        "runner_command_count": len(runner_commands),
        "tool_calls": tool_calls,
        "final_text": "\n".join(text_parts).strip(),
        "cost": round(cost, 8),
        "tokens_total": tokens_total,
    }


def run_case(case: dict[str, Any], out_path: Path, timeout: int) -> dict[str, Any]:
    prompt = build_prompt(case)
    command = [
        "opencode",
        "run",
        "--format",
        "json",
        "--title",
        case["id"],
        prompt,
    ]
    start = time.time()
    completed = subprocess.run(
        command,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
    )
    elapsed = time.time() - start
    out_path.write_text(completed.stdout, encoding="utf-8")
    if completed.stderr:
        out_path.with_suffix(".stderr.txt").write_text(completed.stderr, encoding="utf-8")
    events, malformed = parse_events(completed.stdout)
    summary = summarize_events(case, events, completed.returncode)
    summary["elapsed_seconds"] = round(elapsed, 3)
    summary["malformed_event_lines"] = malformed
    return summary


def write_markdown(path: Path, summaries: list[dict[str, Any]]) -> None:
    lines = ["# Composite OpenCode SageMath Skill Evaluation Results", ""]
    for item in summaries:
        lines.extend(
            [
                f"## {item['id']} ({', '.join(item['domains'])})",
                "",
                f"- title: {item['title']}",
                f"- returncode: `{item['returncode']}`",
                f"- skill_call_count: `{item['skill_call_count']}`",
                f"- search_command_count: `{item['search_command_count']}`",
                f"- runner_command_count: `{item['runner_command_count']}`",
                f"- elapsed_seconds: `{item['elapsed_seconds']}`",
                f"- cost: `{item['cost']}`",
                f"- tokens_total: `{item['tokens_total']}`",
                "",
                "**Requirement:**",
                "",
                item["requirement"],
                "",
                "**Expected Result:**",
                "",
                item["expected_result"],
                "",
                "**Tool Calls:**",
                "",
            ]
        )
        for call in item["tool_calls"]:
            lines.append(
                f"- `{call.get('tool')}` status=`{call.get('status')}` "
                f"input=`{json.dumps(call.get('input'), ensure_ascii=False)}`"
            )
        lines.extend(["", "**Final Text:**", "", "```text", item["final_text"], "```", ""])
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=Path("cases.json"))
    parser.add_argument("--results", type=Path, default=Path("results"))
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()

    cases = load_cases(args.cases)
    selected = cases[args.start - 1 :]
    if args.limit is not None:
        selected = selected[: args.limit]

    args.results.mkdir(parents=True, exist_ok=True)
    raw_dir = args.results / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    summaries: list[dict[str, Any]] = []
    for index, case in enumerate(selected, start=args.start):
        print(f"[{index}/{len(cases)}] running {case['id']} ({', '.join(case['domains'])})", flush=True)
        raw_path = raw_dir / f"{case['id']}.jsonl"
        try:
            summary = run_case(case, raw_path, args.timeout)
        except subprocess.TimeoutExpired as exc:
            raw_path.write_text(exc.stdout or "", encoding="utf-8")
            summary = {
                "id": case["id"],
                "title": case["title"],
                "domains": case["domains"],
                "requirement": case["requirement"],
                "expected_result": case["expected_experiment_result"],
                "returncode": "timeout",
                "session_ids": [],
                "skill_call_count": 0,
                "search_command_count": 0,
                "runner_command_count": 0,
                "tool_calls": [],
                "final_text": "",
                "cost": 0,
                "tokens_total": 0,
                "elapsed_seconds": args.timeout,
                "malformed_event_lines": [],
            }
        summaries.append(summary)
        (args.results / "summary.json").write_text(
            json.dumps(summaries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        write_markdown(args.results / "summary.md", summaries)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
