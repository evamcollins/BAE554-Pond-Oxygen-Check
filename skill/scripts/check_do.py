"""Classify one synthetic pond oxygen sample passed as JSON on stdin."""

import json
import sys
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

UNIT_EXPONENTS = {"mg/l": 0, "ug/l": -3}
MAX_AGE = timedelta(hours=24)


def parse_timestamp(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be text")
    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if timestamp.utcoffset() is None:
        raise ValueError("explicit time zone required")
    return timestamp


def classify(record):
    if not isinstance(record, dict):
        return {"status": "review", "reason": "expected_json_object"}

    required = ("pond_id", "do_value", "unit", "sampled_at", "checked_at", "quality")
    missing = [
        key for key in required
        if record.get(key) is None
        or (isinstance(record[key], str) and not record[key].strip())
    ]
    if missing:
        return {"status": "review", "reason": "missing_fields", "fields": missing}

    pond_id = record["pond_id"]
    if not isinstance(pond_id, str):
        return {"status": "review", "reason": "invalid_pond_id"}
    result = {"pond_id": pond_id.strip()}

    if record["quality"] != "verified":
        return {**result, "status": "review", "reason": "unverified_sample"}

    value = record["do_value"]
    if type(value) is not Decimal or not value.is_finite() or value < 0:
        return {**result, "status": "review", "reason": "invalid_do_value"}

    unit = record["unit"]
    if not isinstance(unit, str):
        return {**result, "status": "review", "reason": "unsupported_unit"}
    exponent_shift = UNIT_EXPONENTS.get(unit.strip().casefold().replace("μ", "u"))
    if exponent_shift is None:
        return {**result, "status": "review", "reason": "unsupported_unit"}
    sign, digits, exponent = value.as_tuple()
    try:
        do_mg_l = Decimal((sign, digits, exponent + exponent_shift))
    except InvalidOperation:
        return {**result, "status": "review", "reason": "invalid_do_value"}
    result["do_mg_l"] = str(do_mg_l)

    try:
        age = parse_timestamp(record["checked_at"]) - parse_timestamp(record["sampled_at"])
    except (ValueError, OverflowError):
        return {**result, "status": "review", "reason": "invalid_timestamp"}

    result["sample_age_hours"] = round(age.total_seconds() / 3600, 6)
    if age < timedelta(0):
        return {**result, "status": "review", "reason": "future_sample"}
    if age > MAX_AGE:
        return {**result, "status": "review", "reason": "stale_sample"}
    if do_mg_l < Decimal("3.0"):
        return {**result, "status": "critical", "reason": "below_3_mg_l"}
    if do_mg_l < Decimal("5.0"):
        return {**result, "status": "watch", "reason": "below_5_mg_l"}
    return {**result, "status": "routine", "reason": "at_least_5_mg_l"}


def main():
    try:
        record = json.load(sys.stdin, parse_float=Decimal, parse_int=Decimal, parse_constant=Decimal)
    except (ValueError, OverflowError, InvalidOperation):
        result = {"status": "review", "reason": "invalid_json"}
    else:
        result = classify(record)
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
