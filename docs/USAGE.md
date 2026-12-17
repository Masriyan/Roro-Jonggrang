# Usage

Describe the task and the limits. The agent picks the skill from its description. You can also name a skill directly.

## Useful things to say

- **Audit or fix?** "Audit only, do not change code" or "fix what you confirm, then check again".
- **Which version?** A commit, tag or archive.
- **Which level?** Q1, Q2 or Q3 from [Qualification](QUALIFICATION.md).
- **What is off limits?** Production, third-party services, certain folders.

## Examples

### Before a release

```text
Use rj-gate on tag v2.4.0, level Q2. Audit only.
Production is off limits. Give me the verdict first.
```

### A green suite nobody trusts

```text
Use rj-test-integrity. Break the three most important behaviours in a scratch copy
and tell me which tests notice.
```

### After a redesign

```text
Use rj-visual-qa on all pages, 320 to 1920 px, light and dark.
Include open menus, dialogs and error states.
```

### A report from someone else

```text
Here is a scanner report. Use rj-finding-verification. Try to disprove each finding
before you rate it. Do not fix anything yet.
```

### A patch archive

```text
Use rj-release-qc on release.zip. It must install over 1.8 and 1.9
and must not touch config or data.
```

### Opening a private repository

```text
Use rj-disclosure-hygiene on ./public-copy. My private terms are in ~/private/terms.txt.
Also tell me if the text describes a private project without naming it.
```

### A bug that got through

```text
Users found a blank page yesterday. Use rj-escape-review:
why did our checks miss it, and which check would have caught it?
```

## What a good report looks like

A fictional invoice application:

> **HOLD**, candidate `3f9c1e2`, level Q2
>
> Functional checks pass. The release is held by one High finding.
>
> **1. HIGH: a member can download another customer's invoice.**
> Confirmed. `GET /export?id=` checks sign-in, not ownership. Signed in as A, the export of B's invoice returned the full PDF. Fix: check ownership in the shared loader. Retest: the same request returns 404, as do the CSV and email routes.
>
> **Checks:** 212 tests passed on both runtimes. 38 of 40 routes exercised. Visual QA: `NOT RUN`, no browser in this environment.
>
> **Not covered:** visual QA, the two payment callback routes, dependency review.

Note the second reason for HOLD: visual QA is required at Q2 and did not run.

## Using the tools without an agent

Run these from the repository folder:

```bash
python3 skills/rj-test-integrity/scripts/require_summary.py --min-tests 50 -- pytest
python3 skills/rj-release-qc/scripts/verify_package.py release.zip --candidate ./build --base ./v1 --protect config.ini
python3 skills/rj-disclosure-hygiene/scripts/leakscan.py ./public-copy --terms ~/private/terms.txt
bash skills/rj-offline-qa/scripts/offline.sh -- npm test
```
