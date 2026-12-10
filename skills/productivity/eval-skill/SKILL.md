---
name: eval-skill
description: Test whether a skill actually changes agent behaviour, by comparing runs with and without it.
disable-model-invocation: true
argument-hint: "Path to the skill to test"
---

# Eval a skill

A skill is proven by the difference it makes, so every run with it needs a run without it.

This spawns several subagents. Tell the user how many runs you plan (default: 3 prompts, 3 runs each, with and without, so 18) and wait for their go-ahead.

## 1. Write the cases

Write three realistic task prompts, phrased as a user would phrase them, that tempt the failure the skill exists to prevent. Include one near miss: a task that looks related but should not use the skill.

For each, write the pass condition before running anything. It must be observable in the output or transcript ("ran the tests and quoted the result"), not a mood ("was careful").

Done when the user has seen the prompts and pass conditions.

## 2. Run both arms

Each run gets a fresh context. Give both arms the identical prompt; the only difference is that the "with" arm is told to read the skill file first. Runs that write files each get their own scratch directory.

## 3. Grade

Read every output yourself against the pass conditions. Report passes per prompt per arm.

## 4. Verdict

- **Without already passes:** the skill is a no-op for this case. Recommend deleting it or finding a harder failure.
- **With passes, without fails:** it works. Keep it.
- **With still fails:** quote what the agent did, find the line it ignored or the line that is missing, make one change, rerun.
- **With varies run to run:** the wording is not binding. Sharpen the completion criterion before adding text.

## Triggering (model-invoked skills only)

Forcing the file to be read tests the body, not the description. To test the description, write five prompts that should trigger it and five near misses, show a fresh subagent only the names and descriptions of all installed skills, and ask which it would load for each.

## Output

A table of prompt × arm × passes, the verdict, and the one change you recommend. State the number of runs: three per cell is a signal, not a proof.
