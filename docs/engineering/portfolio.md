# portfolio

[Source](../../skills/engineering/portfolio/SKILL.md)

## What it does

Reads a project and its git history, finds where your work went, and writes the three strongest resume bullets it can back up. Each comes with the files that prove it, your share of the work, and the number you still need to supply.

## When to reach for it

You finished or are leaving a project and want your resume to say what you actually did.

You type `/portfolio`, optionally followed by a target role. The agent never starts it.

## Common questions

**Will it make up numbers?**

No. A number appears only if it is in the repo, its history or your words. Otherwise the bullet carries `[N]` and tells you what to measure.

**What if I did not write most of the code?**

It checks authorship line by line and downgrades the verb: "built" only when most of it is yours, "contributed to" when little is.

**It found none of my commits.**

Run it with `--email` set to the address you committed under. Credit depends on it.

**Is it safe to paste employer code details?**

Not automatically. Remove customer names and internal figures, and check what your contract allows.

## It's working if

- Each bullet names a mechanism and you can open its file and explain it
- Every `[N]` is something you can look up or measure
