---
name: which-skill
description: Ask which skill fits your situation. A router over the skills in this repo.
disable-model-invocation: true
---

# Which skill

Find where the user is below, recommend one skill with a one-line reason, and stop. If none fits, say so.

## The usual flow

1. **Request is vague or large** → `/scope-work`
2. **Build it**
3. **About to call it finished** → `/prove-done`
4. **Commit and push** → `/push-wo-ai`

## On the side

- New to this codebase → `/architect`
- Turning finished work into resume bullets → `/portfolio`
- Writing or debugging a prompt for a model → `/review-prompt`
- Delegating to a subagent → `/brief-agent`
- Session getting long, or stopping for the day → `/hand-off`
- Turning a workflow into a skill → `/write-skill`, then `/eval-skill` to check it works
