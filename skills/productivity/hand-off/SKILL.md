---
name: hand-off
description: Save this session as a handoff note that a fresh agent can resume from.
disable-model-invocation: true
argument-hint: "What will the next session focus on?"
---

# Hand off

Write a note that lets a fresh agent continue without this conversation. If the user passed a focus, keep what serves it.

Save it to the OS temporary directory unless the user names a path, and give them the full path.

## Contents

- **Written at**: date and time, with a line telling the reader to re-check branches, PRs and running processes before acting.
- **Goal**: what the user wants, in their terms.
- **State**: done and verified; done but unverified; not started. Keep the three apart.
- **Decisions**: what was chosen and why, including approaches that failed, so they are not retried.
- **User's constraints**: preferences and limits stated this session. Mark what the user approved, and that approval does not carry over to new actions.
- **Next step**: the single first action.

Point to specs, commits and diffs by path or URL instead of copying them. Replace secrets and personal data with `<REDACTED>`.
