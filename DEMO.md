# Two minute demo

## 0:00 to 0:25 Task

“My project checks synthetic dissolved oxygen readings. I wrote it for a student reviewing pond sensor records. The model pulls the values out of a note, then a Python checker handles conversion, sample age, and the classification.”

## 0:25 to 0:55 Successful run

Open a successful trace or run this in a new Hermes session after confirming its terminal tool works.

```text
/pond-oxygen-check Check Pond A's verified synthetic dissolved oxygen reading of 2800 ug/L. It was sampled at 17:00 UTC on November 18, 2026. Use 18:00 UTC that day as the review time.
```

“The checker should convert this to 2.8 milligrams per liter, find that it is one hour old, and flag it critical. The trace shows the input, the tool result, and the final answer.” For a recorded notebook trace, identify the notebook runtime when you show it.

## 0:55 to 1:25 Failure and change

Open [the failed Hermes observation](traces/hermes_terminal_printed.json).

“In an early attempt Hermes printed a command and said it ran, but there was no checker result. I moved the input format directly into the skill so the agent could skip the reference lookup. The next attempt reached the command step, but it still did not show output. I used the assignment’s notebook evaluation option with the same checker and a structured tool, where each tool call and its result were logged.”

## 1:25 to 2:00 Uncertainty

Open [the guarded follow-up](traces/guard_followup.jsonl) and show P09 trial 1. The record has no concentration. The model proposed a number, the guard blocked classification, and the displayed report requested a verified reading.

“When the concentration is missing or the readings disagree, the correct response is to ask for verification. The tool can classify one synthetic record. It has no device control. I evaluated each prompt three times to see where the model made consistent decisions.”

## After the demo

For the 12/2 peer test, save three new partner-written cases and the actual tool and final responses. Add the result and one measured before/after change to README Section 6.
