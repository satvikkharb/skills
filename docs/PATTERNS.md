# Patterns for efficient, effective skills

Drawn from six public skill repositories (about 220 `SKILL.md` files) studied in December 2026. These are judgements from reading them, not benchmark results.

## How a skill costs tokens

| Layer | Loaded | So |
| --- | --- | --- |
| `name` + `description` | Every turn (model-invoked only) | Fight for every word |
| `SKILL.md` body | When the skill fires | Keep what every run needs |
| Sibling files and scripts | When pointed to | Put branch-specific detail here |

## Patterns

1. **Start from an observed failure.** If the agent already does it, the skill is a no-op. (superpowers, Matt Pocock's scope rules)
2. **Choose the invoker deliberately.** User-invoked skills cost no context but you must remember them. Model-invoked ones are the reverse. (mattpocock)
3. **Description = what it is + when to use it.** Use the user's words and symptoms. Leave out the procedure, or the agent follows the summary and skips the body. (superpowers)
4. **Record only what the model would get wrong.** Gotchas and their consequences, not tutorials. (anthropics `xlsx`)
5. **Give each step a checkable finish line.** It is the main defence against stopping early. (mattpocock)
6. **Explain why.** Reasons generalise; shouted MUSTs get over-applied. (anthropics `skill-creator`)
7. **Say what to do.** Prohibitions suit hard guardrails; for output shape, give a recipe. (superpowers)
8. **Disclose by branch.** Link each reference with the condition for reading it, one level deep.
9. **Script the deterministic parts.** Cheaper and more reliable than prose. (anthropics `webapp-testing`)
10. **Compose small skills.** Put shared discipline in one model-invoked skill and have others call it by name. (mattpocock)
11. **Gate irreversible actions** behind a preflight check and the user's approval. (openai `gh-fix-ci`)
12. **Test against a baseline** in a fresh context, several runs each. (anthropics, superpowers)

Leading words deserve their own note: one familiar term ("tracer bullet", "red") can carry a paragraph of instruction, because the model already knows what it means. (mattpocock)

## Anti-patterns

- "When to use" only in the body, which is read after the choice is made.
- The same rules restated as principles, then checklist, then tips.
- Descriptions stuffed with synonyms for one trigger.
- Dangerous defaults such as `git add -A`, or fetching instructions from a moving URL at run time.
- Depending on a skill that may not be installed.
- Unquoted `: ` in frontmatter, which breaks YAML so the skill can be skipped.

## Sizes

Across 172 skills (anthropics, openai, trailofbits, vercel-labs) the median was 188 lines and 329 description characters. The [spec](https://agentskills.io/specification) caps descriptions at 1024 characters and advises bodies under 500 lines. In this repo, aim under 100 lines.

## Portability

`name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools` are the open-spec fields. `disable-model-invocation` and `argument-hint` are Claude Code extensions that some upload targets reject.
