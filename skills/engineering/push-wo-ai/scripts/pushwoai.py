#!/usr/bin/env python3
"""Tie a git repo to one identity and keep AI attribution out of its history."""
import argparse
import json
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

HOOKS = [
    "applypatch-msg", "pre-applypatch", "post-applypatch", "pre-commit",
    "pre-merge-commit", "prepare-commit-msg", "commit-msg", "post-commit",
    "pre-rebase", "post-checkout", "post-merge", "pre-push", "post-rewrite",
]
# Matched against attribution lines only, so "feat: add Claude API client" is fine
# and so is a human co-author who happens to be called Claude or Devin.
AI_LINE = re.compile(
    r"""^\s*(
        co-authored-by:.*(
            @anthropic\.com | claude\ (code|opus|sonnet|haiku|fable) | copilot |
            cursoragent | \bcursor\ agent | @openai\.com | \bcodex\b | chatgpt |
            \baider\b | devin-ai | gemini-code-assist | \bgemini\ cli |
            google-labs-jules | windsurf | amazon\ q )
      | (\W+\s*)?(generated|created|written|made)\ (with|by)\ \W*
            (claude|github\ copilot|copilot|cursor|codex|chatgpt|gemini|aider|devin|windsurf)
      | claude-session:
      | https://claude\.ai/code/
    )""",
    re.IGNORECASE | re.VERBOSE,
)
AI_FILE = re.compile(
    r"(^|/)(CLAUDE(\.local)?\.md|AGENTS\.md|GEMINI\.md|copilot-instructions\.md"
    r"|\.cursorrules|\.windsurfrules|\.aider[^/]*|(\.claude|\.cursor|\.codex)/.*)$"
)
AI_PERSON = re.compile(r"@anthropic\.com|copilot|cursoragent|devin-ai|\(aider\)", re.IGNORECASE)
AI_BRANCH = re.compile(r"^refs/heads/(claude|copilot|codex|cursor|devin)/")
EXCLUDES = [
    "CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "GEMINI.md", ".claude/",
    ".cursor/", ".codex/", ".cursorrules", ".windsurfrules", ".aider*",
    ".github/copilot-instructions.md",
]


def git(*args, check=True):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and result.returncode:
        sys.exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def config(key):
    return git("config", "--get", key, check=False)


def repo_dirs():
    top = Path(git("rev-parse", "--show-toplevel"))
    common = Path(git("rev-parse", "--git-common-dir"))
    return top, (common if common.is_absolute() else Path.cwd() / common).resolve()


def clean_message(text):
    lines = text.split("\n")
    # Everything below the scissors line is the diff from `commit -v`.
    cut = next((i for i, l in enumerate(lines) if l.startswith("# ---") and ">8" in l), len(lines))
    kept = [l for l in lines[:cut] if not AI_LINE.match(l)]
    body = "\n".join(kept).rstrip()
    return "\n".join([body, *lines[cut:]]).rstrip("\n") + "\n"


def ssh_url(url):
    match = re.match(r"https?://(?:[^@/]+@)?([^/]+)/(.+?)(?:\.git)?/?$", url)
    return f"git@{match[1]}:{match[2]}.git" if match else url


def ssh_host(url):
    match = re.match(r"(?:ssh://)?(?:[^@/]+@)?([^/:]+)[:/]", url)
    return match[1] if match and "@" in url else "github.com"


def verify_key(key, host, account):
    result = subprocess.run(
        ["ssh", "-i", str(key), "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes",
         "-T", f"git@{host}"],
        capture_output=True, text=True,
    )
    output = (result.stdout + result.stderr).strip()
    greeting = re.search(r"(?:Hi |Welcome to GitLab, @)([^!]+)!", output)
    if not greeting:
        sys.exit(f"SSH login to {host} failed:\n{output}")
    if greeting[1].lower() != account.lower():
        sys.exit(f"That key logs in to {host} as '{greeting[1]}', not '{account}'.")


def setup(args):
    top, common = repo_dirs()
    key = Path(args.key).expanduser().resolve()
    if not key.is_file() or key.suffix == ".pub":
        sys.exit(f"--key must be an existing private key file: {key}")

    remotes = git("remote").split()
    urls = {r: ssh_url(git("remote", "get-url", r)) for r in remotes}
    first = urls.get("origin") or next(iter(urls.values()), "")
    if not args.skip_ssh_check:
        verify_key(key, ssh_host(first), args.account)

    # Read this before writing anything, so a broken file stops setup cleanly.
    settings_path = top / ".claude" / "settings.local.json"
    try:
        settings = json.loads(settings_path.read_text()) if settings_path.exists() else {}
    except json.JSONDecodeError:
        sys.exit(f"Fix the invalid JSON in {settings_path} first.")

    home = common / "pushwoai"
    hooks = home / "hooks"
    current = config("core.hooksPath")
    if current != str(hooks):
        previous = (top / Path(current).expanduser()) if current else common / "hooks"
        git("config", "pushwoai.previousHooks", str(previous))
        git("config", "pushwoai.previousHooksPath", git("config", "--local", "--get", "core.hooksPath", check=False))

    hooks.mkdir(parents=True, exist_ok=True)
    script = home / "pushwoai.py"
    if Path(__file__).resolve() != script:
        shutil.copy(__file__, script)
    for name in HOOKS:
        shim = hooks / name
        shim.write_text(f'#!/bin/sh\nexec python3 {shlex.quote(str(script))} hook {name} "$@"\n')
        shim.chmod(0o755)

    for setting, value in {
        "user.name": args.name,
        "user.email": args.email,
        "core.sshCommand": f"ssh -i {shlex.quote(str(key))} -o IdentitiesOnly=yes",
        "core.hooksPath": str(hooks),
        "pushwoai.account": args.account,
        "pushwoai.email": args.email,
    }.items():
        git("config", "--local", setting, value)

    for remote, url in urls.items():
        git("remote", "set-url", remote, url)
        push_url = git("config", "--get", f"remote.{remote}.pushurl", check=False)
        if push_url:
            git("config", f"remote.{remote}.pushurl", ssh_url(push_url))

    exclude = common / "info" / "exclude"
    exclude.parent.mkdir(exist_ok=True)
    existing = exclude.read_text() if exclude.exists() else ""
    missing = [p for p in EXCLUDES if p not in existing.splitlines()]
    if missing:
        exclude.write_text(existing.rstrip("\n") + "\n" + "\n".join(missing) + "\n")

    settings["attribution"] = {"commit": "", "pr": "", "sessionUrl": False}
    settings_path.parent.mkdir(exist_ok=True)
    settings_path.write_text(json.dumps(settings, indent=2) + "\n")

    print(f"Set up: {args.name} <{args.email}>, account {args.account}, key {key}")
    if not urls:
        print("No remote yet. Add an SSH one: git remote add origin git@github.com:OWNER/REPO.git")


def check(_args):
    _, common = repo_dirs()
    hooks = common / "pushwoai" / "hooks"
    problems = []
    if not config("pushwoai.account"):
        problems.append("repo is not set up")
    else:
        if config("core.hooksPath") != str(hooks) or not (hooks / "pre-push").exists():
            problems.append("hooks are inactive (repo moved, or a tool reset core.hooksPath): run setup again")
        if config("user.email") != config("pushwoai.email"):
            problems.append("user.email no longer matches the setup")
        if "IdentitiesOnly=yes" not in config("core.sshCommand"):
            problems.append("core.sshCommand no longer pins the SSH key")
        for remote in git("remote").split():
            if git("remote", "get-url", "--push", remote).startswith("http"):
                problems.append(f"remote '{remote}' uses HTTPS, which ignores the SSH key")
    if problems:
        sys.exit("\n".join(problems))
    print(f"OK: {config('user.name')} <{config('user.email')}> as {config('pushwoai.account')}")


def remove(_args):
    _, common = repo_dirs()
    if not config("pushwoai.account"):
        sys.exit("repo is not set up")
    previous = config("pushwoai.previousHooksPath")
    if previous:
        git("config", "--local", "core.hooksPath", previous)
    else:
        git("config", "--local", "--unset", "core.hooksPath", check=False)
    git("config", "--local", "--unset", "core.sshCommand", check=False)
    git("config", "--local", "--remove-section", "pushwoai", check=False)
    shutil.rmtree(common / "pushwoai", ignore_errors=True)
    print("Hooks and SSH pin removed. Name, email, remotes and local excludes are unchanged.")


def push_problems(remote, refs):
    email = config("pushwoai.email")
    allow_files = config("pushwoai.allowAiFiles") == "true"
    problems = []
    for line in refs.splitlines():
        _, local, remote_ref, remote_sha = line.split()
        if set(local) == {"0"}:  # deleting a ref
            continue
        if AI_BRANCH.match(remote_ref):
            problems.append(f"branch name is AI-branded: {remote_ref}")
        exclude = [f"--remotes={remote}"]
        if git("cat-file", "-t", remote_sha, check=False):
            exclude.append(remote_sha)
        for sha in git("rev-list", local, "--not", *exclude).split():
            short = sha[:8]
            author, committer, message = git("log", "-1", "--format=%an <%ae>%x00%ce%x00%B", sha).split("\0", 2)
            if any(AI_LINE.match(l) for l in message.splitlines()):
                problems.append(f"{short}: message has AI attribution")
            if AI_PERSON.search(author):
                problems.append(f"{short}: authored by an AI identity ({author})")
            if committer.lower() != email.lower():
                problems.append(f"{short}: committed as {committer}, expected {email}")
            if not allow_files:
                names = git("diff-tree", "--root", "--no-commit-id", "--name-only", "-r",
                            "--diff-filter=AM", sha)
                problems += [f"{short}: includes AI file {n}" for n in names.splitlines() if AI_FILE.search(n)]
    return problems


def run_previous(name, args, stdin=None):
    previous = config("pushwoai.previousHooks")
    hook = Path(previous) / name if previous else None
    if hook and hook.is_file() and hook.stat().st_mode & 0o111:
        code = subprocess.run([str(hook), *args], input=stdin, text=True).returncode
        if code:
            sys.exit(code)


def run_hook(name, args):
    if name == "pre-push":
        refs = sys.stdin.read()
        run_previous(name, args, refs)
        problems = push_problems(args[0], refs)
        if args[1].startswith("http"):
            problems.append("pushing over HTTPS would skip the pinned SSH key")
        if problems:
            sys.exit("push-wo-ai blocked this push:\n  " + "\n  ".join(problems))
        return
    run_previous(name, args)
    # Runs after the repo's own hook, so trailers that hook adds are stripped too.
    if name == "commit-msg":
        path = Path(args[0])
        path.write_text(clean_message(path.read_text(errors="surrogateescape")), errors="surrogateescape")


def main():
    if sys.argv[1:2] == ["hook"]:
        return run_hook(sys.argv[2], sys.argv[3:])
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    new = commands.add_parser("setup")
    for flag in ("--account", "--name", "--email", "--key"):
        new.add_argument(flag, required=True)
    new.add_argument("--skip-ssh-check", action="store_true")
    new.set_defaults(run=setup)
    commands.add_parser("check").set_defaults(run=check)
    commands.add_parser("remove").set_defaults(run=remove)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
