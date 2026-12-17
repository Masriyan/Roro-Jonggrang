---
name: rj-gate
description: Use when asked for a full audit, QA/QC pass, release readiness check or go/no-go decision on a software project, or when someone asks "is this safe to ship?" and more than one kind of check is needed.
license: MIT
---

# Release Gate

## Overview

Run the whole Roro Jonggrang method and end with one verdict. **A verdict covers one frozen candidate, and only what was checked on it.** 999 temples are not 1,000.

## Rules that hold in every stage

1. **Evidence or it did not happen.** Each PASS names the command or action, the candidate it ran on, and the observed result.
2. **Three check states:** `PASS`, `FAIL`, `NOT RUN` (with the reason). A check that could not run is never left out and never counted as a pass.
3. **Audit and fix are separate jobs.** When asked to audit, report. Change code only when the request includes fixing.
4. **Stay in scope.** No scans, probes or requests against systems the owner has not authorised. Production is read-only unless the owner says otherwise.
5. **No secret values in output.** Name the file and the key, never the value.

## Stages

| # | Stage | Skill | Exit condition |
|---|---|---|---|
| 1 | Scope and count | `rj-scope-inventory` | Candidate frozen, claims listed, inventory counted |
| 2 | Isolate | `rj-offline-qa` | Test environment proven unable to reach third parties |
| 3 | Trust the instruments | `rj-test-integrity` | Suite proven able to fail; skips and crashes are visible |
| 4 | Function | `rj-functional-qa` | Each role and control exercised with populated data |
| 5 | Appearance | `rj-visual-qa` | Every view and open state seen at agreed widths and themes |
| 6 | Failure | `rj-resilience-qa` | Each dependency failed on purpose; large data measured |
| 7 | Attack | `rj-security-review` | Trust boundaries tested; clean areas and gaps listed |
| 8 | Accuracy | `rj-detection-quality` | Error rates measured on labelled data |
| 9 | Judge findings | `rj-finding-verification` | Every finding has a status, severity and evidence |
| 10 | Package | `rj-release-qc` | The archive itself installed and tested |
| 11 | Disclosure | `rj-disclosure-hygiene` | Public text and files leak nothing private |

Choosing stages:

- Stages 1, 3 and 9 always run.
- If there is no user interface, mark stage 5 `N/A`.
- If the product does not classify, score or detect anything, mark stage 8 `N/A`.
- If nothing is being released, mark stages 10 and 11 `N/A`.
- After a release, or when a bug reached users, use `rj-escape-review`.

If a named skill is not installed, do the stage from its exit condition and say so in the report.

## The fix loop

When fixing is in scope: reproduce, write a failing test, fix, see it pass, **then rerun the full set on a new frozen candidate**. Any edit after a check invalidates the checks that edit could affect. Stop the loop when one complete pass finds nothing that blocks release.

## Verdict

Use exactly one:

| Verdict | When |
|---|---|
| **PASS** | No open Critical or High, no required check `FAIL` or `NOT RUN` |
| **HOLD** | Anything else. List the exact items that would turn it into PASS |

The owner may accept a risk and ship on HOLD. Record who accepted what. Do not rename the verdict to PASS.

"Functional checks PASS, release HOLD" is a normal and useful result. Keep the two apart.

## Output

Fill in [references/report-template.md](references/report-template.md). Severity and status definitions are in [references/severity.md](references/severity.md).

Put the verdict first, then blockers, then the rest. "Not covered" is a required section. If it is empty, the report is wrong.

## Red flags: stop and go back

- "The tests pass, so it is ready." Tests passing is stage 3 and part of stage 4.
- "It is only a small edit after QA." New candidate, rerun.
- "I could not run the browser, but the CSS looks fine." That is `NOT RUN`.
- "The deadline is tonight." The deadline changes what ships, not what was verified.
- "No findings" with no list of what was examined.
