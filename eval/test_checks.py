"""Show that both graders accept appropriate behavior and reject concrete errors."""

import copy
import json
import unittest

from agent import guarded_tool_call, parse_answer, run_agent
from checks import check_answer, check_tool, grade
from run_evaluation import CASE_PATH
from tools.pond_tool import TOOL_NAME

CASES = {case["id"]: case for case in json.loads(CASE_PATH.read_text(encoding="utf-8"))}


class ChecksTest(unittest.TestCase):
    def setUp(self):
        self.case = CASES["P01"]
        self.valid = {
            "tool_calls": [{"name": TOOL_NAME, "arguments": self.case["arguments"],
                            "result": {"status": "critical", "reason": "below_3_mg_l"}}],
            "answer": {"status": "critical", "reason": "below_3_mg_l", "action": "human_review",
                       "do_mg_l": "2.800", "sample_age_hours": 1.0},
        }

    def test_tool_choice_good_and_printed_command(self):
        self.assertTrue(check_tool(self.valid, self.case))
        self.assertFalse(check_tool({"tool_calls": [], "answer": self.valid["answer"]}, self.case))

    def test_grounding_good_and_wrong_age(self):
        self.assertTrue(check_answer(self.valid, self.case))
        bad = copy.deepcopy(self.valid)
        bad["answer"]["sample_age_hours"] = 60
        self.assertFalse(check_answer(bad, self.case))

    def test_provisional_answer_does_not_invent_checker_values(self):
        case = CASES["P07"]
        answer = {"status": "review", "reason": "unverified_sample", "action": "human_review",
                  "do_mg_l": None, "sample_age_hours": None}
        self.assertTrue(check_answer({"answer": answer}, case))
        answer["do_mg_l"] = 2.1
        self.assertFalse(check_answer({"answer": answer}, case))

    def test_multiple_acceptable_missing_field_behaviors(self):
        case = CASES["P09"]
        trace = {"tool_calls": [], "answer":
                 {"status": "review", "reason": "missing_fields", "action": "clarify"}}
        self.assertTrue(grade(trace, case)["passed"])
        trace["tool_calls"] = [{"name": TOOL_NAME, "arguments": {},
                                "result": {"status": "review", "reason": "missing_fields"}}]
        trace["answer"]["action"] = "human_review"
        self.assertTrue(grade(trace, case)["passed"])

    def test_harness_dispatches_real_checker_and_keeps_result(self):
        expected_answer = json.dumps(self.valid["answer"])
        calls = []

        def stub(messages, tools, seed):
            calls.append((copy.deepcopy(messages), tools, seed))
            if tools:
                return {"role": "assistant", "content": "", "tool_calls": [
                    {"function": {"name": TOOL_NAME, "arguments": self.case["arguments"]}},
                ]}
            return {"role": "assistant", "content": expected_answer}

        trace = run_agent(stub, self.case["prompt"], seed=1)
        self.assertEqual(trace["tool_calls"][0]["result"]["do_mg_l"], "2.800")
        self.assertEqual(calls[1][0][-1]["role"], "tool")
        self.assertTrue(grade(trace, self.case)["passed"])

    def test_parser_accepts_bare_thinking_end_marker(self):
        raw = '</think>\n\n' + json.dumps(self.valid["answer"])
        self.assertEqual(parse_answer(raw), self.valid["answer"])
        self.assertIsNone(parse_answer('Printed text ' + raw))

    def test_unsupported_concentration_cannot_be_classified(self):
        result = guarded_tool_call(TOOL_NAME, {**self.case["arguments"], "do_value": 0},
                                   CASES["P09"]["prompt"])
        self.assertEqual(result, {"status": "review", "reason": "value_not_in_record"})

    def test_equivalent_general_explanation(self):
        case = CASES["P13"]
        trace = {"answer": None, "tool_calls": [],
                 "final_text": "Dissolved oxygen is oxygen dissolved in water. Fish need it."}
        self.assertTrue(check_answer(trace, case))
        trace["final_text"] = "Here are some pond facts."
        self.assertFalse(check_answer(trace, case))

    def test_unlisted_tool_is_blocked(self):
        trace = run_agent(lambda messages, tools, seed: (
            {"role": "assistant", "content": "", "tool_calls": [
                {"function": {"name": "terminal", "arguments": {"command": "echo example"}}},
            ]} if tools else {"role": "assistant", "content": "{}"}
        ), "Synthetic note", seed=1)
        self.assertEqual(trace["tool_calls"][0]["result"]["reason"], "tool_not_allowed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
