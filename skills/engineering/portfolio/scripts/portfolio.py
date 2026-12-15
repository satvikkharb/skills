#!/usr/bin/env python3
"""Print checkable facts about a repo and one person's share of it, as JSON."""
import argparse
import collections
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

HISTORY_CAP = 5000
TEST = re.compile(r"(^|/)(tests?|__tests__|spec)/|(_test|\.test|\.spec)\.[a-z]+$|(^|/)test_[^/]+\.py$")
METRIC = re.compile(r"\d+(\.\d+)?\s?(%|x\b|ms\b|k\b|m\b|rps\b|qps\b|users\b|req\b)"
                    r"|faster|slower|reduc|improv|latency|throughput|speed ?up|cut \w+ by", re.I)
CI = [".github/workflows", ".gitlab-ci.yml", ".circleci", "Jenkinsfile", ".buildkite", "azure-pipelines.yml"]
INFRA = ["Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yaml", "helm", "k8s",
         "kubernetes", "terraform", "serverless.yml", "vercel.json", "fly.toml", "Procfile", "pulumi"]
MANIFESTS = {"package.json", "pyproject.toml", "requirements.txt", "go.mod", "Cargo.toml", "pom.xml",
             "build.gradle", "Gemfile", "composer.json", "mix.exs", "pubspec.yaml", "foundry.toml",
             "hardhat.config.js", "hardhat.config.ts"}


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, text=True, errors="replace")
    return result.stdout if result.returncode == 0 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--email", help="email you commit with (default: git config user.email)")
    parser.add_argument("--name", help="name you commit with (default: git config user.name)")
    args = parser.parse_args()

    top = git("rev-parse", "--show-toplevel")
    if top is None:
        sys.exit("Not a git repo. Without history, authorship cannot be verified.")
    root = Path(top.strip())
    email = (args.email or (git("config", "user.email") or "")).strip().lower()
    name = (args.name or (git("config", "user.name") or "")).strip().lower()

    commits = []  # (author email, author name, unix time, subject)
    log = git("log", f"-n{HISTORY_CAP}", "--no-merges", "--format=%ae%x09%an%x09%at%x09%s") or ""
    for line in log.splitlines():
        parts = line.split("\t", 3)
        if len(parts) == 4:
            commits.append((parts[0].lower(), parts[1].lower(), int(parts[2]), parts[3]))

    def mine(c):
        return bool(email) and c[0] == email or bool(name) and c[1] == name

    day = lambda ts: datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).date().isoformat()
    yours = [c for c in commits if mine(c)]

    # Lines added per top-level folder, for you and for everyone.
    added_you, added_all = collections.Counter(), collections.Counter()
    current_mine = False
    numstat = git("log", f"-n{HISTORY_CAP}", "--no-merges", "--numstat", "--format=@%ae%x09%an") or ""
    for line in numstat.splitlines():
        if line.startswith("@"):
            who = line[1:].lower().split("\t")
            current_mine = bool(email) and who[0] == email or bool(name) and len(who) > 1 and who[1] == name
        elif line.strip():
            plus, _, rest = line.partition("\t")
            path = rest.partition("\t")[2]
            if plus.isdigit() and path:
                area = path.split("/")[0] if "/" in path else "(root)"
                added_all[area] += int(plus)
                if current_mine:
                    added_you[area] += int(plus)

    files = [f for f in (git("ls-files") or "").splitlines() if (root / f).is_file()]
    exts = collections.Counter(Path(f).suffix.lower() for f in files if Path(f).suffix)
    present = lambda names: sorted({n for n in names if any(f == n or f.startswith(n.rstrip("/") + "/") for f in files)})
    hints = [{"commit": c_hash, "date": day(ts), "yours": mine((ae, an, ts, s)), "subject": s[:110]}
             for c_hash, (ae, an, ts, s) in zip(
                 (git("log", f"-n{HISTORY_CAP}", "--no-merges", "--format=%h") or "").split(), commits)
             if METRIC.search(s)][:12]

    print(json.dumps({
        "repo": root.name,
        "identity_used": {"email": email or None, "name": name or None},
        "history": {
            "commits_read": len(commits),
            "truncated": len(commits) == HISTORY_CAP,
            "authors": len({c[0] for c in commits}),
            "first_commit": day(min(c[2] for c in commits)) if commits else None,
            "last_commit": day(max(c[2] for c in commits)) if commits else None,
        },
        "yours": {
            "commits": len(yours),
            "share_of_commits": round(len(yours) / len(commits), 2) if commits else 0,
            "first_commit": day(min(c[2] for c in yours)) if yours else None,
            "last_commit": day(max(c[2] for c in yours)) if yours else None,
            "lines_added": sum(added_you.values()),
        },
        "your_top_areas": [{"area": a, "your_lines": n, "share_of_area": round(n / added_all[a], 2)}
                           for a, n in added_you.most_common(6)],
        "repo_shape": {
            "files": len(files),
            "top_extensions": dict(exts.most_common(8)),
            "test_files": sum(1 for f in files if TEST.search(f)),
            "ci": present(CI),
            "infra": present(INFRA),
            "manifests": sorted({f for f in files if Path(f).name in MANIFESTS and f.count("/") <= 3})[:12],
        },
        "metric_hints": hints,
    }, indent=2))


if __name__ == "__main__":
    main()
