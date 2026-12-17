# Methodology

## Principles

1. **Evidence before claims.** A result names the check, the candidate and the observation.
2. **The instrument is checked before the product.** A suite that cannot fail proves nothing.
3. **Unknown is its own answer.** Not clean, not zero, not left out.
4. **A finding must survive an attempt to disprove it.**
5. **The package is the product.** Users install the archive, not the working tree.
6. **A gate that misses something gets changed.**

## Terms

| Term | Meaning here |
|---|---|
| QA | Checks that the way of working and testing produces trustworthy results |
| QC | Checks that one exact artifact meets the criteria |
| Security review | Checks what someone can do against the intent of the product |
| Audit | Compares claims with evidence, across all of these |
| Candidate | One commit, tag or archive, identified by its hash |
| Gate | A criterion that stops the release when it is not met |

## Stages

| # | Stage | Enter when | Exit when | Evidence |
|---|---|---|---|---|
| 1 | [Scope and count](../skills/rj-scope-inventory/SKILL.md) | A request exists | Limits agreed, candidate frozen, inventory and claims listed | Candidate hash, inventory table |
| 2 | [Isolate](../skills/rj-offline-qa/SKILL.md) | Stage 1 done | No outside route, data is a copy, credentials are fake | Output of the isolation check |
| 3 | [Trust the instruments](../skills/rj-test-integrity/SKILL.md) | Isolation proven | Full suite gives a real count, deliberate breaks are caught | Summary per runtime, list of breaks |
| 4 | [Function](../skills/rj-functional-qa/SKILL.md) | Suite trusted | Flows run per role with populated data | Flow table, orphan counts |
| 5 | [Appearance](../skills/rj-visual-qa/SKILL.md) | Pages render | Page × width × theme × state covered | Screenshots, probe output |
| 6 | [Failure](../skills/rj-resilience-qa/SKILL.md) | Dependencies listed | Each one failed on purpose, large data measured | Dependency × failure table, timings |
| 7 | [Attack](../skills/rj-security-review/SKILL.md) | Boundaries listed | Checklist complete, clean areas and gaps listed | Findings, cases tried |
| 8 | [Accuracy](../skills/rj-detection-quality/SKILL.md) | Product classifies or scores | Errors measured on labelled data | Counts, per-item diff |
| 9 | [Judge](../skills/rj-finding-verification/SKILL.md) | Findings exist | Each has a status, severity and evidence | Findings table, refuted list |
| 10 | [Package](../skills/rj-release-qc/SKILL.md) | No blocking finding | Archive applied to each base equals the candidate, suite passes on the result | Archive hash, comparison |
| 11 | [Disclosure](../skills/rj-disclosure-hygiene/SKILL.md) | Public text and files ready | No hits, images checked by eye | Scan summary |
| 12 | [Verdict](../skills/rj-gate/SKILL.md) | All above have a result | One report, one verdict | Gate report |
| 13 | [Escapes](../skills/rj-escape-review/SKILL.md) | Released | Field check done, each escape changed the gate | Escape table |

Stages 4 to 8 can run in any order. Stages that do not apply are marked `N/A` with a reason.

## The loop

```mermaid
flowchart LR
    R[Reproduce] --> T[Write a failing test] --> F[Fix] --> P[See it pass] --> N[Freeze a new candidate] --> A[Run the full set again]
    A -->|new blocker| R
    A -->|clean pass| V[Verdict]
```

The loop closes when one **complete** pass on one unchanged candidate finds nothing that blocks release. Partial passes on different candidates do not add up.

## Verdict

**PASS** needs no open Critical or High finding and no required check that failed or did not run. Everything else is **HOLD**, with the conditions that would clear it. The owner may release on HOLD by accepting the risk in writing. The verdict stays HOLD.

Severity and status are defined in [severity.md](../skills/rj-gate/references/severity.md). The report format is in [report-template.md](../skills/rj-gate/references/report-template.md).

## Roles

| Role | Does | Does not |
|---|---|---|
| Owner | Sets scope, accepts risk, approves release and deployment | Rename a verdict |
| Author | Builds and fixes | Act as the only judge of their own work |
| Examiner | Checks, tries to disprove, reports | Change code during an audit |

One person or agent may hold several roles on a small project. The report then says that the examination was not independent. A fresh session that has not seen the author's reasoning is better than none.

## Related standards

The method can be used next to these references. It does not certify conformity with any of them.

- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/) and [ASVS](https://owasp.org/www-project-application-security-verification-standard/) for depth in stage 7
- [WCAG](https://www.w3.org/WAI/standards-guidelines/wcag/) for accessibility in stage 5
- [NIST Secure Software Development Framework](https://csrc.nist.gov/projects/ssdf) for the development process around the gate
- [SLSA](https://slsa.dev/) for build provenance in stage 10
