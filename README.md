<p align="center"><img src="assets/banner.svg" alt="Roro Jonggrang: one thousand small temples, 999 built and one left open" width="100%"></p>

<p align="center">
  <a href="https://github.com/Masriyan/Roro-Jonggrang/actions/workflows/validate.yml"><img src="https://github.com/Masriyan/Roro-Jonggrang/actions/workflows/validate.yml/badge.svg" alt="Validation status"></a>
  <img src="https://img.shields.io/badge/skills-13-b9a58a" alt="13 skills">
  <img src="https://img.shields.io/badge/version-1.0.0-b9a58a" alt="Version 1.0.0">
  <a href="https://agentskills.io/specification"><img src="https://img.shields.io/badge/format-Agent%20Skills-1d2421" alt="Agent Skills format"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1d2421" alt="MIT license"></a>
</p>

<p align="center">
  <a href="docs/PHILOSOPHY.md">Philosophy</a> · <a href="docs/METHODOLOGY.md">Methodology</a> · <a href="docs/HARNESSES.md">Harnesses</a>
</p>

Roro Jonggrang is a set of 13 skills that teach an AI coding agent to check software before it ships: quality assurance, quality control, audit and security review. Each run ends in one verdict, **PASS** or **HOLD**, backed by evidence and a list of what was not checked.

The skills work in Claude Code, Codex, opencode, Gemini CLI, Antigravity, Cursor, GitHub Copilot and Devin/Windsurf, and as plain instructions anywhere else.

## Why this exists

AI agents are quick to say that work is finished. "All tests pass" can mean that the test process crashed without a word. "No vulnerabilities found" can mean that nobody looked. "Ready to release" can describe a folder that differs from the archive users will download.

These skills come from daily work on building, auditing and releasing software with AI agents, including the releases where a fault got past the checks. Each lesson is written as a general method.

## The name

In a Javanese legend, Prince Bandung Bondowoso asks to marry Princess Roro Jonggrang. She does not want him, so she sets a condition: build a thousand temples in one night. With the help of spirits he nearly does it. Before the last temple is finished, she and the women of the court light fires in the east and pound rice as people do at daybreak. The spirits believe that morning has come and leave. The count stops at **999**. In anger he turns her to stone, and she becomes the statue that completes the last temple.

The method takes five ideas from the story:

| In the legend | In the method |
|---|---|
| 999 temples are not 1,000 | **Count.** "Everything" must be a list, and "almost" is not a pass |
| Firelight mistaken for sunrise | **Distrust the green light.** Check that a signal means what it seems to mean |
| One night to build it all | **Pressure changes what ships,** not what was verified |
| The princess faked the dawn | **The examiner must be honest too.** No invented findings, no hidden gaps |
| The statue | **Freeze the candidate.** If one byte changes, check again |

The full story, its versions and the history of the real temples are in [Philosophy](docs/PHILOSOPHY.md).

## Install

**As a plugin or extension.** This repository is its own marketplace:

```bash
# Claude Code
claude plugin marketplace add Masriyan/Roro-Jonggrang
claude plugin install roro-jonggrang@roro-jonggrang

# Codex
codex plugin marketplace add Masriyan/Roro-Jonggrang
codex plugin add roro-jonggrang@roro-jonggrang

# Gemini CLI
gemini extensions install https://github.com/Masriyan/Roro-Jonggrang

# Antigravity
agy plugin install https://github.com/Masriyan/Roro-Jonggrang

# GitHub Copilot CLI
copilot plugin install Masriyan/Roro-Jonggrang
```

**With the installer**, for opencode, Cursor, Devin/Windsurf and all of the above:

```bash
git clone https://github.com/Masriyan/Roro-Jonggrang.git
cd Roro-Jonggrang
bash install.sh --dry-run            # show what would happen
bash install.sh --target agents      # Codex, opencode, Gemini CLI, Cursor, Copilot and others
bash install.sh --target claude      # Claude Code
```

Add `--project /path/to/project` to install for one project only. The installer never replaces a skill you have changed unless you pass `--force`. Use one method per harness, otherwise the skills appear twice.

Windows, manual installation and harnesses without skill support are covered in [Harnesses](docs/HARNESSES.md).

## Use

Ask in your own words:

```text
Run the full release gate on this project. Audit only, do not change code.
```

```text
The tests are green but users keep finding bugs. Can we trust this suite?
```

```text
I am about to open-source this folder. Check that nothing private leaks.
```

More examples are in [Usage](docs/USAGE.md).

## The skills

| Skill | Use it when |
|---|---|
| [`rj-gate`](skills/rj-gate/SKILL.md) | You need the full audit and a go or no-go decision |
| [`rj-scope-inventory`](skills/rj-scope-inventory/SKILL.md) | Nobody knows exactly what there is to check |
| [`rj-offline-qa`](skills/rj-offline-qa/SKILL.md) | Tests could reach real services, mailboxes or targets |
| [`rj-test-integrity`](skills/rj-test-integrity/SKILL.md) | The suite is green and you plan to rely on it |
| [`rj-functional-qa`](skills/rj-functional-qa/SKILL.md) | Buttons, forms, roles, settings and jobs must really work |
| [`rj-visual-qa`](skills/rj-visual-qa/SKILL.md) | The interface changed |
| [`rj-resilience-qa`](skills/rj-resilience-qa/SKILL.md) | The product depends on other services or large data |
| [`rj-security-review`](skills/rj-security-review/SKILL.md) | You need to know what an attacker could do |
| [`rj-detection-quality`](skills/rj-detection-quality/SKILL.md) | The product scores, classifies or detects |
| [`rj-finding-verification`](skills/rj-finding-verification/SKILL.md) | Findings must be proven, rated or closed |
| [`rj-release-qc`](skills/rj-release-qc/SKILL.md) | An archive or patch is about to ship |
| [`rj-disclosure-hygiene`](skills/rj-disclosure-hygiene/SKILL.md) | Something private could become public |
| [`rj-escape-review`](skills/rj-escape-review/SKILL.md) | A fault reached users |

## The method

```mermaid
flowchart TD
    A[Count: scope, claims, inventory] --> B[Isolate: no route to third parties]
    B --> C[Trust: prove the tests can fail]
    C --> D[Examine: function, appearance, failure, attack, accuracy]
    D --> E[Judge: try to disprove each finding]
    E -->|fix in scope| F[Fix, freeze a new candidate]
    F --> C
    E -->|nothing blocking| G[Package: install and test the real archive]
    G --> H{Verdict}
    H -->|PASS| I[Release, then look for escapes]
    H -->|HOLD| J[List what would clear it]
    I --> A
```

| | Question | Object |
|---|---|---|
| **QA** | Can the way we work and test be trusted? | The process |
| **QC** | Does this exact artifact meet the criteria? | The product |
| **Security review** | What can someone do with it that we did not intend? | The attacker's view |
| **Audit** | Do the claims match the evidence? | All three |

Entry and exit criteria for every stage are in [Methodology](docs/METHODOLOGY.md). Qualification levels are in [Qualification](docs/QUALIFICATION.md).

## Bundled tools

Four small tools with no packages to install. The Python tools need Python 3.9 or newer.

| Tool | Purpose |
|---|---|
| [`require_summary.py`](skills/rj-test-integrity/scripts/require_summary.py) | Runs your tests and refuses a green result that has no test count |
| [`verify_package.py`](skills/rj-release-qc/scripts/verify_package.py) | Applies a release zip to a base and compares it with the candidate |
| [`leakscan.py`](skills/rj-disclosure-hygiene/scripts/leakscan.py) | Finds private terms and secrets without printing them |
| [`offline.sh`](skills/rj-offline-qa/scripts/offline.sh) | Runs a command with no network route (Linux) |

There is also a [browser probe](skills/rj-visual-qa/scripts/visual_probe.js) that finds overlapping text, clipped text and unnamed controls.

## Limits

- A skill is guidance for a model, not a sandbox. Your harness's permissions remain the real boundary.
- PASS means that the listed checks passed on one candidate. It does not mean free of faults or certified against a standard.
- The tools have automated tests. The skill texts have not been measured in a controlled comparison between models. Reports of where an agent ignored them are welcome.
- Test only systems you own or have permission to test.

## Contributing

See [Contributing](CONTRIBUTING.md), [Security policy](SECURITY.md), [Code of conduct](CODE_OF_CONDUCT.md) and [Changelog](CHANGELOG.md).

## License

[MIT](LICENSE) © 2026 Masriyan
