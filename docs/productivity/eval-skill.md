# eval-skill

[Source](../../skills/productivity/eval-skill/SKILL.md)

## What it does

Runs the same prompts with and without a skill and grades the difference.

## When to reach for it

Before publishing a skill, or after changing one.

You type `/eval-skill`. The agent never starts it.

## Common questions

**What does it cost?**

By default 18 subagent runs. It asks before starting.

**Is a pass proof?**

No. Three runs per cell is a signal.

## It's working if

- You see pass counts for both arms
- The verdict can be that the skill does nothing
