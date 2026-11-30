"""Run the known-answer cases against the public checker interface."""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKER = HERE.parent / "skill" / "scripts" / "check_do.py"


def main():
    fixtures = json.loads((HERE / "checker_cases.json").read_text(encoding="utf-8"))
    passed = 0
    for case in fixtures["cases"]:
        sample = {**fixtures["base_sample"], **case["changes"]}
        process = subprocess.run(
            [sys.executable, str(CHECKER)],
            input=json.dumps(sample),
            capture_output=True,
            text=True,
            check=True,
        )
        actual = json.loads(process.stdout)
        expected = case["expected"]
        matches = all(actual.get(key) == value for key, value in expected.items())
        print(f"{'PASS' if matches else 'FAIL'} {case['name']}")
        if matches:
            passed += 1
        else:
            print(f"  Expected {expected}, received {actual}")
    print(f"{passed}/{len(fixtures['cases'])} checks passed.")
    return int(passed != len(fixtures["cases"]))


if __name__ == "__main__":
    sys.exit(main())
