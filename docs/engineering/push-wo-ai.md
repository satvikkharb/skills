# push-wo-ai

[Source](../../skills/engineering/push-wo-ai/SKILL.md)

## What it does

Ties a repo to one GitHub account, commit identity and SSH key, then uses git hooks to strip AI attribution from commits and block pushes that break the rules. Commit messages follow Conventional Commits.

## When to reach for it

Once in every repo you push from, especially when one machine holds both personal and work projects.

The agent reaches for it when the task fits, or you type `/push-wo-ai`.

## Common questions

**Does it affect my other repos?**

No. Everything is stored in that repo's `.git` folder and an ignored local settings file.

**Does it remove human co-authors?**

No. Only attribution that points to an AI tool.

**Does it clean old history?**

No. It checks commits that are new to the remote you are pushing to.

**What if my team ships `AGENTS.md` or `CLAUDE.md`?**

Run `git config pushwoai.allowAiFiles true` in that repo.

**Can it be bypassed?**

Yes, with `--no-verify`, or if a tool resets `core.hooksPath`. `pushwoai.py check` detects the second. If your employer requires AI use to be disclosed, follow that policy.

## It's working if

- `git log` shows your chosen name and email and no AI trailers
- A push with the wrong identity is refused with the reason
