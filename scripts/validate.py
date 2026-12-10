#!/usr/bin/env python3
"""Check every skill against the repo's rules. Standard library only."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_BODY_LINES = 500
MAX_DESCRIPTION = 1024


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        raise ValueError("no frontmatter block")
    fields = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        value = value.strip()
        if not sep or not re.fullmatch(r"[a-z-]+", key):
            raise ValueError(f"use one `key: value` per line, got {line!r}")
        if value.startswith('"'):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                raise ValueError(f"badly quoted value for `{key}`")
        elif ": " in value or " #" in value or value[:1] in "'[]{}&*!|>%@`":
            raise ValueError(f"wrap `{key}` in double quotes, or YAML misreads it")
        fields[key] = value
    return fields, match.group(2)


def check(skill_md, plugin_skills, readme):
    folder = skill_md.parent
    rel = folder.relative_to(ROOT).as_posix()
    try:
        fields, body = frontmatter(skill_md.read_text(encoding="utf-8"))
    except ValueError as error:
        return [str(error)]

    errors = []
    name = fields.get("name", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        errors.append("`name` must be lowercase-hyphenated, 64 characters at most")
    if name != folder.name:
        errors.append(f"`name` ({name}) must match the folder ({folder.name})")
    description = fields.get("description", "")
    if not 0 < len(description) <= MAX_DESCRIPTION:
        errors.append(f"`description` must be 1-{MAX_DESCRIPTION} characters")
    user_only = fields.get("disable-model-invocation") == "true"
    if not user_only and "Use when" not in description:
        errors.append("model-invoked skills need `Use when ...` in the description")
    policy = folder / "agents" / "openai.yaml"
    codex_off = policy.exists() and "allow_implicit_invocation: false" in policy.read_text()
    if user_only != codex_off:
        errors.append("disable-model-invocation and agents/openai.yaml disagree")
    if body.count("\n") > MAX_BODY_LINES:
        errors.append(f"body is over {MAX_BODY_LINES} lines")
    for doc in folder.rglob("*.md"):
        prose = re.sub(r"```.*?```", "", doc.read_text(encoding="utf-8"), flags=re.S)
        for target in re.findall(r"\]\(([^)#\s]+)", prose):
            if "://" not in target and not (doc.parent / target).exists():
                errors.append(f"{doc.name} links to missing file {target}")
    if f"./{rel}" not in plugin_skills:
        errors.append("not listed in .claude-plugin/plugin.json")
    if f"{rel}/SKILL.md" not in readme:
        errors.append("not linked from README.md")
    bucket = folder.parent
    if not (folder / "agents" / "openai.yaml").exists():
        errors.append("missing agents/openai.yaml")
    index = bucket / "README.md"
    if not index.exists() or f"./{name}/SKILL.md" not in index.read_text(encoding="utf-8"):
        errors.append(f"not linked from skills/{bucket.name}/README.md")
    if not (ROOT / "docs" / bucket.name / f"{name}.md").exists():
        errors.append(f"missing docs/{bucket.name}/{name}.md")
    router = ROOT / "skills" / "productivity" / "which-skill" / "SKILL.md"
    if name != "which-skill" and f"/{name}`" not in router.read_text(encoding="utf-8"):
        errors.append("which-skill does not route to it")
    return errors


def main():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    skills = sorted((ROOT / "skills").rglob("SKILL.md"))

    failures = [
        f"{path.relative_to(ROOT)}: {error}"
        for path in skills
        for error in check(path, plugin["skills"], readme)
    ]
    for listed in plugin["skills"]:
        if not (ROOT / listed / "SKILL.md").exists():
            failures.append(f"plugin.json lists {listed}, which has no SKILL.md")
    if not skills:
        failures.append("found no skills to check")

    if failures:
        print("\n".join(failures))
        sys.exit(1)
    print(f"{len(skills)} skills OK")
    if "OWNER/skills" in readme:
        print("WARNING: replace OWNER with the GitHub account before publishing")


if __name__ == "__main__":
    main()
