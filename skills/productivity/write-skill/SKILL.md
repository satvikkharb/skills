---
name: write-skill
description: "Write or tighten an agent skill (SKILL.md). Use when creating a skill, turning a workflow from this session into one, or fixing a skill that fails to trigger, triggers wrongly, or gets ignored."
---

# Write a skill

A skill earns its place by changing what an agent does. Every line is either a change in behaviour or dead weight that dilutes the lines around it.

## 1. Name the failure

State what an agent does without the skill and what it should do instead, from a real session or a trial run in a fresh subagent. If the agent already behaves correctly, say so and stop: there is no skill to write.

Done when you can write one sentence: "Without this, the agent ___; with it, the agent ___."

## 2. Choose who invokes it

- **Model-invoked** (default): the agent must reach it unprompted, or another skill calls it. Its description sits in context on every turn.
- **User-invoked** (`disable-model-invocation: true`): only a typed command should start it, typically because it has side effects or its timing is the user's call. Also add `agents/openai.yaml` with `policy: { allow_implicit_invocation: false }` for Codex.

## 3. Write the description

The description decides whether the body is ever read.

- Model-invoked: a short statement of what it is, then `Use when ...` with one trigger per distinct case, in words a user would type, including symptoms ("flaky", "keeps failing").
- User-invoked: one plain line for a person reading a menu.
- Leave the steps out. An agent that finds the procedure in the description follows that and skips the body.
- Add "Not for ..." only where a neighbouring skill or task would be confused with this one.

## 4. Write the body

- Start from [the template](TEMPLATE.md).
- Write only what the agent would get wrong: decisions, order, gotchas and their consequences, project conventions. Skip what it knows or can look up with one command.
- End each step with a **completion criterion** it can check. "Every caller listed" beats "understand the callers".
- State the behaviour you want. "Report the failing output verbatim" beats "don't summarise errors", which plants the idea it forbids.
- Give the reason behind any rule that looks arbitrary. A reason generalises to cases the rule never named; capital letters do not.
- Match freedom to fragility: heuristics for judgement calls, an exact command or bundled script for fragile operations.
- One strong example beats several average ones.

## 5. Disclose by branch

Keep inline what every run needs. Move what only some runs need into a sibling file, one level deep, linked with the condition for opening it ("For Postgres, read `postgres.md`"). Put deterministic work in `scripts/` and call it through its interpreter (`python3 scripts/x.py`), since installers can drop executable bits.

## 6. Prune

Delete sentence by sentence anything that changes no behaviour, repeats another line, or will go stale. Aim under 100 lines; 500 is the hard ceiling.

## 7. Test

An untested skill is a draft. Tell the user it is a draft, and offer to run `/eval-skill`.
