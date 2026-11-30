"""Apply the corrected answer parser to a recorded run batch without regeneration."""

import argparse
import json
from pathlib import Path

from agent import parse_answer
from checks import grade
from run_evaluation import CASE_PATH, summarize


def regrade(source, destination):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("Use separate paths for the original and corrected traces.")
    cases = json.loads(CASE_PATH.read_text(encoding="utf-8"))
    catalog = {case["id"]: case for case in cases}
    records = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines()]
    with destination.open("x", encoding="utf-8") as output:
        for record in records:
            record["baseline_checks"] = record["checks"]
            record["answer"] = parse_answer(record["final_text"])
            record["checks"] = grade(record, catalog[record["case_id"]])
            output.write(json.dumps(record, ensure_ascii=False) + "\n")
    totals = summarize(records, cases)
    destination.with_suffix(".md").write_text(totals + "\n", encoding="utf-8")
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("destination")
    args = parser.parse_args()
    print(regrade(args.source, args.destination))
