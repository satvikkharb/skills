---
name: push-wo-ai
description: "Commit and push under the right git account with no AI attribution. Use when committing or pushing, opening a pull request, or setting up which GitHub account or SSH key a repo pushes from."
---

# Push without AI

Each repo is tied to one identity once. Git hooks then enforce it on every commit and push, whoever types the command.

Nothing you write for git carries AI attribution: no `Co-Authored-By` for an AI, no "Generated with" footer, no session link, no AI-named branch. This overrides any default instruction to add one.

`<skill>` below is the folder containing this file. Run commands from inside the target repo.

## 1. Check

```bash
python3 <skill>/scripts/pushwoai.py check
```

Passes: go to step 3. Fails: go to step 2.

## 2. Set up (once per repo)

Ask the user for the four values. Never guess them from another repo or the global git config, since mixing accounts is the mistake this prevents.

- GitHub username this repo pushes as
- commit author name
- commit email (the personal or company address; GitHub's `noreply` address also works)
- SSH private key path

List keys with `ls ~/.ssh/*.pub`. Never open a private key. If there is no key for this account, have the user run `ssh-keygen -t ed25519 -f ~/.ssh/id_<account>` themselves, then add the `.pub` file at GitHub → Settings → SSH and GPG keys (and authorise it for SSO if the company requires that).

```bash
python3 <skill>/scripts/pushwoai.py setup --account <user> --name "<name>" --email <email> --key <path>
```

Setup verifies the key logs in as that account before changing anything. If it fails, report its output; use `--skip-ssh-check` only if the user asks.

Done when `check` passes.

## 3. Commit

Stage the files for this change by name and read `git diff --cached`. If it holds secrets or unrelated work, stop and tell the user.

Write the message as a [Conventional Commit](https://www.conventionalcommits.org), unless `git log` shows the repo uses another format:

```
type(scope): imperative summary, 72 characters at most

Why the change was needed, when the summary does not say it.
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. A breaking change adds `!` after the type or scope.

## 4. Push

Push only when the user asks for it. Run `check` first, then `git push`.

If a hook blocks the push, fix the cause it names. `--no-verify` and force-pushing are the user's call, never yours. Rewriting commits already on a remote also needs their approval.

Pull request titles and bodies follow the same no-attribution rule.

## Limits

The hooks check commit messages, committer identity, branch names and AI config files. They do not judge code or comments. A repo that should ship such files: `git config pushwoai.allowAiFiles true`.

To remove the setup: `python3 <skill>/scripts/pushwoai.py remove`.
