![agent-skills](assets/banner.svg)

# agent-skills

> Reusable orchestration skill for delegating engineering batches to Codex CLI.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![validate-skills](https://img.shields.io/github/actions/workflow/status/shengyy/agent-skills/validate-skills.yml?label=validate-skills)](https://github.com/shengyy/agent-skills/actions/workflows/validate-skills.yml)

Built on the [Agent Skills](https://github.com/anthropics/skills) format and installable via [`skills`](https://www.npmjs.com/package/skills) CLI or direct symlink.

## Install

```bash
# Install globally with skills CLI
bunx skills add shengyy/agent-skills -g --skill codex-construction

# Prerequisites
bun add -g @openai/codex
codex login
```

## Skill

| Skill | Description |
|---|---|
| [`codex-construction`](skills/codex-construction/SKILL.md) | Brief-driven delegation: the main agent writes an outcome-focused brief, delegates implementation to `codex exec` in the background with watchdog monitoring, and accepts work strictly by running real verification commands. Hard-codes only red lines and field-tested `codex` CLI behavior (`exec`, `resume`, stdin brief delivery, effort tiers, fast mode, and failure recovery). |

## Validate

```bash
python3 scripts/validate_skills.py
```

## License

[MIT](LICENSE)
