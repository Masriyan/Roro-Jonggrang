# Working in this repository

This repository holds skills for AI coding agents: QA, QC, audit and security review. These instructions are for agents that **edit the collection**. To use the skills in another project, see [docs/HARNESSES.md](docs/HARNESSES.md).

## Layout

- `skills/rj-*/SKILL.md`: the skills, the only source. No copies per harness.
- `skills/*/scripts`: tools, standard library only. `skills/*/references`: longer material.
- `docs/`: method and guides.
- `plugin.json`, `.claude-plugin/`, `.agents/plugins/`, `gemini-extension.json`: manifests. Keep the version the same in all of them, the badge and the changelog.
- `adapters/`: text for harnesses without skill support.

Skills: `rj-gate`, `rj-scope-inventory`, `rj-offline-qa`, `rj-test-integrity`, `rj-functional-qa`, `rj-visual-qa`, `rj-resilience-qa`, `rj-security-review`, `rj-detection-quality`, `rj-finding-verification`, `rj-release-qc`, `rj-disclosure-hygiene`, `rj-escape-review`.

## Rules

1. Never name or describe a private project, client, host or incident. Use neutral, invented examples.
2. Write everything in English.
3. Every rule states something an agent can do and someone can check.
4. A `description` starts with "Use when" and lists situations. It does not summarise the steps.
5. Each skill must work when installed alone.
6. When a skill is added, renamed or removed, update the README, this file, the adapter, the gate's stage table, the badge and the changelog.
7. Do not add a `GEMINI.md`: the Gemini extension would load it for every user.
8. Fix a tool with a failing test first.

## Before you finish

```bash
python3 scripts/validate.py
python3 skills/rj-test-integrity/scripts/require_summary.py --min-tests 20 -- python3 -m unittest discover -s tests -v
python3 skills/rj-disclosure-hygiene/scripts/leakscan.py . --terms /path/outside/this/repo/terms.txt
```
