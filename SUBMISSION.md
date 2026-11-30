# Submission checklist

1. Complete one successful Hermes Desktop run using the installed skill. Save the session evidence with the visible checker result. The notebook batch supports the evaluation section.
2. The sanitized settings from your actual Windows profile are already in `config/hermes.yaml`. Update them if you change the model or terminal setup.
3. On December 2, record the three peer prompts, their expected outcomes, actual results, and one evidence-based improvement in README Section 6. Keep the evidence in `traces/`.
4. Review the report and the lecture reflection, check the trace links, and create or update your GitHub repository. The assignment permits a private repository if you add the instructor as collaborator.
5. Commit and push the final files to your repository, tag the exact commit `final`, and push the tag. Submit the repository URL on Canvas by Friday, December 4 at noon. Demo in class or link your recorded demo at the top of the README if absent.

For a new repository, open PowerShell in the extracted project folder, run `git init -b main`, and create an empty GitHub repository without an initial README. Run `git remote add origin YOUR_REPOSITORY_URL` with its actual URL. Then use these commands after adding the peer test evidence:

```bash
git add .
git diff --cached --stat
git commit -m "Complete BAE 554 Pond Oxygen Check"
git push -u origin main
git tag final
git push origin final
```

Never include Python environments, credentials, or model files in the repository. See [the demo script](DEMO.md) for a two-minute walkthrough.

## Peer test record

| Partner prompt | Expected behavior | Actual result and trace | Change or follow-up |
|---|---|---|---|
| Case 1 | | | |
| Case 2 | | | |
| Case 3 | | | |

## Files to be able to explain

- `skill/SKILL.md` tells Hermes when to use the workflow and when to ask a person.
- `skill/scripts/check_do.py` makes the numerical decision. It reads one JSON record and returns a result.
- `tools/pond_tool.py` exposes the same calculation through a named tool in the notebook.
- `eval/agent.py` gives the model the skill, dispatches a structured request, and sends the result back.
- `eval/checks.py` grades tool use and the structured final answer. `eval/test_checks.py` tests the graders.
- `traces/` shows what actually happened and makes the report’s claims checkable.

## Verify Hermes execution

In a fresh Hermes session, ask the terminal tool to run `python --version` and wait for the tool result. Then run the demo prompt. For successful Desktop evidence, save the returned checker JSON and the final classification in the same run. If the model only prints a command, switch to another tool-capable local model and retry the short terminal check. If the tool reports that Python is missing, install Python 3 on the computer running the Hermes terminal and reopen Hermes.

If Hermes explicitly rejects wrapping `terminal` in `tool_call`, the tool-search bridge can be disabled for this exercise. Back up your actual local configuration and merge these settings into its top-level `tools` section, then reopen Hermes and retry. This setting addresses that specific routing error. [Hermes tool-search documentation](https://hermes-agent.nousresearch.com/docs/user-guide/features/tool-search)

```yaml
tools:
  tool_search:
    enabled: "off"
```
