# Lonewolf Agent Skills

[![License: MIT](https://img.shields.io/github/license/wlhtzjy/lonewolf-agent-skills)](LICENSE)
![Skills](https://img.shields.io/badge/skills-12-blue)
[![GitHub stars](https://img.shields.io/github/stars/wlhtzjy/lonewolf-agent-skills)](https://github.com/wlhtzjy/lonewolf-agent-skills/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/wlhtzjy/lonewolf-agent-skills)](https://github.com/wlhtzjy/lonewolf-agent-skills/commits/main)

Open skills for running AI agents safely and cheaply, distilled from daily production use.

- **lonewolf-injection-guard** — screening untrusted content (web pages, emails, files, tool output) for prompt injection before an agent acts on it.
- **lonewolf-model-file-scanner** — checking model files (pickle and friends) for unsafe payloads before loading.
- **lonewolf-skill-manager** — auditing, installing and regression-checking third-party agent skills.
- **lonewolf-compute-budget** — budgeting agent compute: filter before reading, script before model, batch before loop.
- **lonewolf-roleplay** — distilling text into playable worlds: persona cards, storylines, snapshots, branching.
- **lonewolf-multimodal-craft** — image/video/voice production craft: prompt libraries, realism checks, packaging and QA for short-form content.
- **lonewolf-netsec** — authorized security auditing: scope gates, evidence chains, mechanical brakes.
- **lonewolf-teaching** — teaching complex topics in plain language with analogies and cases.
- **lonewolf-web-frontend** — web frontend craft: design systems, anti-generic-AI-look checks, delivery QA.
- **lonewolf-workflow-discipline** — agent workflow discipline: anti-sycophancy, verification gates, handoff memos.
- **lonewolf-skill-regression** — regression-checking skills after edits so fixes do not break triggers.
- **lonewolf-data-analysis** — metric diagnostics, KPI design, market sizing, dashboard metric models, and pre-share analysis validation.

Companion tool: [agent-skill-scanner](https://github.com/JianYingZhang/agent-skill-scanner) — offline static scanner for agent skill packages.

Each zip contains a SKILL.md plus references/evals. MIT licensed.

See [CHANGELOG.md](CHANGELOG.md) for the update history of each skill.
