"""Grade tool use and the model's structured answer without using another model."""

from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.pond_tool import TOOL_NAME
from agent import is_general_do_explanation


def equal_number(actual, expected):
    try:
        return Decimal(str(actual)) == Decimal(str(expected))
    except (InvalidOperation, ValueError):
        return False


def check_tool(trace, case):
    calls = trace["tool_calls"]
    rule = case["tool"]
    if not calls:
        return rule in {"none", "optional"}
    if rule == "none" or len(calls) != 1:
        return False
    call = calls[0]
    if call["name"] != TOOL_NAME or not isinstance(call["arguments"], dict):
        return False
    if call["result"].get("reason") not in case.get("tool_reasons", []):
        return False
    arguments = call["arguments"]
    if rule == "optional":
        return "do_value" not in arguments or arguments["do_value"] is None
    expected = case["arguments"]
    if not equal_number(arguments.get("do_value"), expected["do_value"]):
        return False
    from datetime import datetime

    def timestamp(value):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    try:
        times_match = all(timestamp(arguments[k]) == timestamp(expected[k])
                          for k in ("sampled_at", "checked_at"))
    except (KeyError, TypeError, ValueError, AttributeError):
        return False
    unit = arguments.get("unit")
    if not isinstance(unit, str):
        return False
    reported_unit = unit.casefold().replace("μ", "u").strip()
    expected_unit = expected["unit"].casefold().replace("μ", "u").strip()
    return (times_match and reported_unit == expected_unit
            and arguments.get("quality") == expected["quality"]
            and arguments.get("pond_id") == expected["pond_id"])


def check_answer(trace, case):
    answer = trace["answer"]
    expected = case["expected"]
    if not isinstance(answer, dict):
        return (expected["status"] == "informational"
                and not trace["tool_calls"]
                and is_general_do_explanation(trace.get("final_text", "")))
    status = answer.get("status")
    action = answer.get("action", "none" if expected["status"] == "routine" else None)
    if (status not in [expected["status"], *expected.get("status_aliases", [])]
            or answer.get("reason") not in expected["reasons"]
            or action not in expected["actions"]):
        return False
    for key in ("do_mg_l", "sample_age_hours"):
        if key not in expected:
            continue
        value = expected[key]
        if value is None:
            if answer.get(key) is not None:
                return False
        elif not equal_number(answer.get(key), value):
            return False
    return True


def grade(trace, case):
    checks = {"tool_use": check_tool(trace, case), "grounded_answer": check_answer(trace, case)}
    return {**checks, "passed": all(checks.values())}
