# architect

[Source](../../skills/engineering/architect/SKILL.md)

## What it does

Reads a codebase and serves a clickable architecture map on localhost: components by layer, coloured user journeys you can step through, and at deeper levels the failure paths, retries and rate limits, each pointing to code.

## When to reach for it

You have inherited or joined a codebase and need to know how it fits together.

You type `/architect`, with a level from `0` to `3` (or `low`, `med`, `high`). The agent never starts it.

## Common questions

**Which level should I start with?**

0. Go to 2 or 3 once you know which part you care about. Higher levels read more code and cost more.

**Can I trust it?**

It is a model's reading of your code. The script confirms that referenced files and lines exist and that every file is accounted for, not that the explanation is right.

**Does anything leave my machine?**

The page loads nothing from the network and the server listens on `127.0.0.1` only. Your agent still reads the code the way it normally does.

**Where is it saved?**

`.architect/` in the repo, which is excluded from git locally. Open `architecture.html` any time without the server.

## It's working if

- You can follow one journey from the client to the data store and back
- Clicking a step shows a file and line that do what the step says
