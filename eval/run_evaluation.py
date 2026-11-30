"""Run independent cases, save model traces, and produce a case-level report."""

import argparse
import collections
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from agent import LlamaCpp, Ollama, ROOT, display_report, run_agent
from checks import grade

CASE_PATH = Path(__file__).with_name("cases.json")


def summarize(records, cases):
    groups = collections.defaultdict(list)
    for record in records:
        groups[record["case_id"]].append(record["checks"])
    names = ("tool_use", "grounded_answer", "passed")
    rows = []
    for case in cases:
        scores = groups[case["id"]]
        total = len(scores)
        counts = [sum(score[name] for score in scores) for name in names]
        label = ("pending" if not total else "reliable" if counts[-1] == total
                 else "always fails" if counts[-1] == 0 else "inconsistent !")
        ratios = [f"{count}/{total}" if total else "—" for count in counts]
        rows.append(f"| {case['id']} | {case['type']} | {' | '.join(ratios)} | {label} |")
    passed = sum(r["checks"]["passed"] for r in records)
    return "\n".join([
        "| Case | Type | Tool use | Grounded answer | Overall | Reliability |",
        "|---|---|---|---|---|---|", *rows, "",
        f"Overall: {passed}/{len(records)} passes." if records else "Model runs pending.",
    ])


def evaluate(client, repeats, trace_path, cases, label="notebook", guard_enabled=True, resume=False):
    if client.temperature <= 0 or repeats < 3:
        raise ValueError("Use positive temperature and at least three repeats.")
    details = client.model_details()
    trace_path = Path(trace_path)
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    records = []
    if resume:
        records = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines()]
        if any(r["model"] != client.model or r["temperature"] != client.temperature
               or r["harness"] != label or r.get("input_guard") != guard_enabled
               for r in records):
            raise ValueError("Resume with the same model, temperature, backend, and input guard.")
    permitted = {(case["id"], trial) for case in cases for trial in range(1, repeats + 1)}
    existing = {(r["case_id"], r["trial"]) for r in records}
    if len(existing) != len(records) or not existing <= permitted:
        raise ValueError("The saved cases and repeat numbers must match the requested batch.")
    with trace_path.open("a" if resume else "x", encoding="utf-8") as fp:
        for case in cases:
            for trial in range(1, repeats + 1):
                if (case["id"], trial) in existing:
                    continue
                seed = 1000 + trial
                trace = run_agent(client.ask, case["prompt"], seed, guard_enabled=guard_enabled)
                record = {
                    "case_id": case["id"], "trial": trial, "seed": seed, "harness": label,
                    "recorded_at": datetime.now(timezone.utc).isoformat(),
                    "model": client.model, "model_details": details, "temperature": client.temperature,
                    "input_guard": guard_enabled, "user_report": display_report(trace),
                    **trace, "checks": grade(trace, case),
                }
                fp.write(json.dumps(record, ensure_ascii=False) + "\n")
                fp.flush()
                records.append(record)
                print(f"{case['id']} {trial}/{repeats}: {record['checks']}", flush=True)
    report = summarize(records, cases)
    trace_path.with_suffix(".md").write_text(report + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen3:4b")
    parser.add_argument("--backend", choices=("ollama", "llama.cpp"), default="ollama")
    parser.add_argument("--host")
    parser.add_argument("--resume", action="store_true", help="Continue an interrupted batch.")
    parser.add_argument("--case", action="append", help="Evaluate only the selected case ID. Repeat to select multiple.")
    parser.add_argument("--baseline", action="store_true",
                        help="Reproduce the unguarded classroom baseline on synthetic cases.")
    parser.add_argument("--temperature", type=float, default=0.3)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--trace", type=Path, default=ROOT / "traces" / "local_eval.jsonl")
    args = parser.parse_args()
    cases = json.loads(CASE_PATH.read_text(encoding="utf-8"))
    if args.case:
        valid_ids = {case["id"] for case in cases}
        if not set(args.case) <= valid_ids:
            parser.error("unknown case ID")
        cases = [case for case in cases if case["id"] in args.case]
    if args.backend == "llama.cpp":
        client = LlamaCpp(args.model, args.temperature, args.host or "http://127.0.0.1:8080")
    else:
        client = Ollama(args.model, args.temperature, args.host or
                        os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"))
    print(evaluate(client, args.repeats, args.trace, cases, label=f"notebook / {args.backend}",
                   guard_enabled=not args.baseline, resume=args.resume))


if __name__ == "__main__":
    main()
