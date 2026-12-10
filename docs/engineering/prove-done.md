# prove-done

[Source](../../skills/engineering/prove-done/SKILL.md)

## What it does

Makes the agent match each success claim to a check it ran after its last change.

## When to reach for it

Before work is reported finished, committed or turned into a pull request.

The agent reaches for it when the task fits, or you type `/prove-done`.

## Common questions

**Will it make every task slower?**

It adds the run of whatever check backs the claim.

**What if nothing can be checked?**

The claim is reported as unverified, with the reason.

## It's working if

- Reports quote command output
- Unverified items are named as such
