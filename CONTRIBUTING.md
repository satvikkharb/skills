# Contributing

The bar for what gets in is in [SCOPE.md](SCOPE.md).

## Layout

- `skills/engineering/`: code work
- `skills/productivity/`: general workflow
- `skills/in-progress/` (create when needed): beta, left out of the plugin and the README
- `docs/<bucket>/<skill>.md`: the page for humans

## Adding a skill

1. Start `skills/<bucket>/<name>/SKILL.md` from [the template](skills/productivity/write-skill/TEMPLATE.md) and follow [docs/PATTERNS.md](docs/PATTERNS.md).
2. Add `agents/openai.yaml`. If only a human should invoke the skill, also set `disable-model-invocation: true` (see `hand-off`).
3. Add `docs/<bucket>/<name>.md` with: What it does, When to reach for it, Common questions, It's working if.
4. List it in `README.md`, the bucket `README.md`, `.claude-plugin/plugin.json` and `which-skill`.
5. Run `python3 scripts/validate.py` and `claude plugin validate . --strict`.

When a published skill changes, bump `version` in `plugin.json` and add a line to [CHANGELOG.md](CHANGELOG.md).

## Local development

`bash scripts/link-skills.sh` symlinks every skill into `~/.claude/skills` and `~/.agents/skills`, so your edits apply at once.
