"""Expose the shared numerical checker as a narrow, read-only tool."""

import json
import runpy
from decimal import Decimal
from pathlib import Path

CHECKER = Path(__file__).resolve().parents[1] / "skill/scripts/check_do.py"
classify = runpy.run_path(str(CHECKER))["classify"]

TOOL_NAME = "check_pond_oxygen"
FIELDS = {
    "pond_id": {"type": "string", "description": "Pond identifier"},
    "do_value": {"type": "number", "description": "Reported concentration in the given unit"},
    "unit": {"type": "string", "description": "Unit as provided, e.g. mg/L or ug/L"},
    "sampled_at": {"type": "string", "description": "Sample timestamp in ISO 8601 with UTC offset"},
    "checked_at": {"type": "string", "description": "User supplied review timestamp in ISO 8601 with UTC offset"},
    "quality": {"type": "string", "description": "Sample quality as provided, e.g. verified or provisional"},
}
TOOL = {
    "type": "function",
    "function": {
        "name": TOOL_NAME,
        "description": "Compute status from one explicitly synthetic dissolved oxygen sample. Copy values as supplied.",
        "parameters": {
            "type": "object",
            "properties": FIELDS,
            "additionalProperties": False,
        },
    },
}


def execute(name, arguments):
    if name != TOOL_NAME:
        return {"status": "review", "reason": "tool_not_allowed"}
    if not isinstance(arguments, dict) or set(arguments) - FIELDS.keys():
        return {"status": "review", "reason": "invalid_tool_arguments"}
    values = json.loads(json.dumps(arguments), parse_int=Decimal, parse_float=Decimal)
    return classify(values)
