---
name: sage-calendar-weekday
description: Compute weekdays for explicit dates, count Friday-the-13th months, and count leap years under explicit calendar rules.
compatibility: opencode
metadata:
  category: tool_contract
  tags:
    - number-theory
    - sage
    - calendar
    - weekday
    - batch-v6
---

# Sage Calendar / Weekday

## What this skill does

- Computes the weekday of an explicit Gregorian, Julian, or mixed-reform date.
- Counts how many months in a given year place a fixed day on a fixed weekday.
- Counts leap years over an explicit interval.

## When to use

- The prompt asks for the weekday of a specific date.
- The prompt asks how many Friday-the-13th months occur in a year.
- The prompt asks how many leap years occur in an explicit interval.


## Tool contract

Invoke:

`.venv/bin/python "../../../toolchains/adapters/sage-calendar-weekday/run.py" --input <json>`

## Input schema

- `mode = "weekday_of_date"`: `year`, `month`, `day`, optional `calendar_system`
- `mode = "weekday_count_in_year"`: `year`, `day_of_month`, `weekday`, optional `calendar_system`
- `mode = "friday_13_count"`: `year`, optional `calendar_system`
- `mode = "leap_year_count"`: `start_year`, `end_year`, optional `calendar_system`
- `mode = "calendar_variant_weekday"`: `year`, `month`, `day`, `variant`

## Expected output

- Top-level fields include `status`, `mode`, `weekday`, `count`, `months`, `leap_year_count`, `calendar_system`, `reason`

## Response requirements

- Successful responses must give the final answer first, then include a runnable SageMath code block using the `sage` info string.
- The SageMath code must use the concrete inputs from the problem and reproduce the same answer surfaced in the response.
- Do not give prose-only reasoning or a bare conclusion without SageMath code.

Canonical reject reasons:

- `invalid_calendar_payload`
- `invalid_mode`

## Benchmark-aligned example

Input:

```json
{"mode": "weekday_of_date", "year": 1900, "month": 1, "day": 1}
```

Expected benchmark surface:

```json
{"status": "ok", "mode": "weekday_of_date", "year": 1900, "month": 1, "day": 1, "calendar_system": "gregorian", "weekday": "Monday"}
```

## Failure handling

- Invalid dates or unsupported calendar systems are rejected.
- Open-ended calendar-design prompts are intentionally out of scope.
