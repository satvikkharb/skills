# review-prompt

[Source](../../skills/engineering/review-prompt/SKILL.md)

## What it does

Reviews a system prompt, tool description or judge rubric against the common ways prompts misfire, and proposes replacement text.

## When to reach for it

A model ignores or over-applies an instruction, or before you ship a prompt.

The agent reaches for it when the task fits, or you type `/review-prompt`.

## Common questions

**Do I need example outputs?**

They help a lot. Without them the review is labelled predictive.

## It's working if

- Each finding quotes a line and predicts the behaviour it causes
- The rewrite is compared with the original, or labelled untested
