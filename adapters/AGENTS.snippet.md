## Quality gate (Roro Jonggrang)

Before one of the tasks below, read the matching file and follow it. Read only what the task needs. Adjust the path if the skills live elsewhere.

| Task | Read |
|---|---|
| Full audit, release decision | `tools/roro-jonggrang/rj-gate/SKILL.md` |
| Scope and inventory | `tools/roro-jonggrang/rj-scope-inventory/SKILL.md` |
| Running tests that could reach real services | `tools/roro-jonggrang/rj-offline-qa/SKILL.md` |
| Relying on a green test suite | `tools/roro-jonggrang/rj-test-integrity/SKILL.md` |
| Features, forms, roles, settings | `tools/roro-jonggrang/rj-functional-qa/SKILL.md` |
| Interface changes | `tools/roro-jonggrang/rj-visual-qa/SKILL.md` |
| Dependencies, large data, failures | `tools/roro-jonggrang/rj-resilience-qa/SKILL.md` |
| Security review | `tools/roro-jonggrang/rj-security-review/SKILL.md` |
| Rules, scores, detection | `tools/roro-jonggrang/rj-detection-quality/SKILL.md` |
| Confirming, rating or closing findings | `tools/roro-jonggrang/rj-finding-verification/SKILL.md` |
| Release archives and deployment | `tools/roro-jonggrang/rj-release-qc/SKILL.md` |
| Publishing anything | `tools/roro-jonggrang/rj-disclosure-hygiene/SKILL.md` |
| A fault that reached users | `tools/roro-jonggrang/rj-escape-review/SKILL.md` |

Always:

- Give evidence for each PASS. Report checks that could not run as `NOT RUN`.
- Do not change code during an audit-only request.
- Do not print secret values.
- Do not test systems without the owner's permission.
