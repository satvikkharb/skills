# Skills for working with AI agents

Small, composable [Agent Skills](https://agentskills.io) that each fix one way agents go wrong. Read them, edit them, make them yours.

## Installation (30-second setup)

A plugin is managed for you. [skills.sh](https://skills.sh) copies editable files into your project. Pick one per agent, because installing both gives you every skill twice.

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace add satvikkharb/skills
claude plugin install skills-buildup@skills-buildup
```

Skills appear as `/skills-buildup:<name>`.

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add satvikkharb/skills
codex plugin add skills-buildup@skills-buildup
```

</details>

<details>
<summary><strong>GitHub Copilot CLI</strong></summary>

```bash
copilot plugin marketplace add satvikkharb/skills
copilot plugin install skills-buildup@skills-buildup
```

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

```bash
gemini skills install https://github.com/satvikkharb/skills.git --path skills/engineering
gemini skills install https://github.com/satvikkharb/skills.git --path skills/productivity
```

</details>

<details>
<summary><strong>Any other agent, or editable files</strong></summary>

```bash
npx skills@latest add satvikkharb/skills
```

</details>

Then type `/which-skill` if you are not sure where to start. For `/push-wo-ai`, run it once in each repo you push from.

## Why these skills exist

### 1. The agent built the wrong thing

You had one thing in mind and the request allowed three.

**The fix** is [`/scope-work`](./skills/engineering/scope-work/SKILL.md): the agent looks first, then asks only what changes the work.

### 2. "Done!" (it wasn't)

The claim comes from reading the code, not from running it.

**The fix** is [`/prove-done`](./skills/engineering/prove-done/SKILL.md): no success claim without fresh evidence.

### 3. The wrong account, with a robot as co-author

Personal and work projects on one machine, and every commit signed by a tool.

**The fix** is [`/push-wo-ai`](./skills/engineering/push-wo-ai/SKILL.md): one identity per repo, enforced by git hooks.

### 4. Context gets lost between agents

Subagents get one-line briefs and new sessions start from zero.

**The fix** is [`/brief-agent`](./skills/productivity/brief-agent/SKILL.md) and [`/hand-off`](./skills/productivity/hand-off/SKILL.md).

### 5. Instructions that don't bind

A prompt or skill reads well to its author and does nothing to the model.

**The fix** is [`/write-skill`](./skills/productivity/write-skill/SKILL.md), [`/eval-skill`](./skills/productivity/eval-skill/SKILL.md) and [`/review-prompt`](./skills/engineering/review-prompt/SKILL.md).

### 6. You don't understand the codebase

A new repo, and no picture of how a request travels through it.

**The fix** is [`/architect`](./skills/engineering/architect/SKILL.md): a map you can click through, with every step tied to code.

### 7. Your best work is missing from your resume

You built something hard, and the resume says "worked on backend".

**The fix** is [`/portfolio`](./skills/engineering/portfolio/SKILL.md): three specific bullets, each traced to code you wrote.

## Reference

**User-invoked** skills run only when you type them. **Model-invoked** skills can also be picked up by the agent when the task fits.

### Engineering

Skills for code work.

**User-invoked**

- **[portfolio](./skills/engineering/portfolio/SKILL.md)**: Find the three strongest resume bullets in a project, each tied to code you wrote.
- **[architect](./skills/engineering/architect/SKILL.md)**: Map an unfamiliar codebase as a clickable localhost diagram, from high-level (0) to low-level design (3).

**Model-invoked**

- **[push-wo-ai](./skills/engineering/push-wo-ai/SKILL.md)**: Commit and push under the right account, with no AI attribution. Set up once per repo, enforced by git hooks.
- **[scope-work](./skills/engineering/scope-work/SKILL.md)**: Settle what to build before building it, with one batch of questions that each carry a recommended answer.
- **[prove-done](./skills/engineering/prove-done/SKILL.md)**: Back every "done", "fixed" or "passing" with output produced after the last change.
- **[review-prompt](./skills/engineering/review-prompt/SKILL.md)**: Find what will make a prompt, tool description or rubric misfire, and rewrite it.

### Productivity

General workflow tools, not tied to code.

**User-invoked**

- **[which-skill](./skills/productivity/which-skill/SKILL.md)**: Ask which skill fits your situation. A router over this repo.
- **[eval-skill](./skills/productivity/eval-skill/SKILL.md)**: Compare runs with and without a skill to see whether it does anything.
- **[hand-off](./skills/productivity/hand-off/SKILL.md)**: Save the session as a note a fresh agent can resume from.

**Model-invoked**

- **[write-skill](./skills/productivity/write-skill/SKILL.md)**: Write or tighten a skill so it triggers and gets followed.
- **[brief-agent](./skills/productivity/brief-agent/SKILL.md)**: Write a subagent brief that stands on its own.

## Writing your own

Read [the patterns guide](docs/PATTERNS.md), copy [the template](skills/productivity/write-skill/TEMPLATE.md), then see [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

The repo layout follows [mattpocock/skills](https://github.com/mattpocock/skills). The writing patterns also draw on [anthropics/skills](https://github.com/anthropics/skills), [obra/superpowers](https://github.com/obra/superpowers), [trailofbits/skills](https://github.com/trailofbits/skills), [openai/skills](https://github.com/openai/skills) and [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills).

## License

[MIT](LICENSE)
