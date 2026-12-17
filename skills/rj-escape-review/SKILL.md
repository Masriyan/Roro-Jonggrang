---
name: rj-escape-review
description: Use when a bug, outage or vulnerability reached users after QA passed, after a release to check it in the field, or when the same kind of mistake keeps coming back.
license: MIT
---

# Escape Review

## Overview

Ask two questions about every fault that got out: why did it exist, and **why did the gate let it through?** The second answer improves the next release. Blame improves nothing.

## After each release

1. Compare deployed files with the release.
2. Open the main flows at phone and desktop size, read-only.
3. Read the server error log since deployment. It finds real faults faster than any suite.
4. Check that each scheduled job has run and each dataset is fresh.
5. Check with production data volume.

## For each escape

| Field | Content |
|---|---|
| Fault | What the user saw |
| Since | The release that introduced it, which may be older than the last one |
| Root cause | The condition, not the line |
| Found by | User, owner, log, review |
| **Why the gate missed it** | See below |
| Gate change | A check that would have caught it, now added and **shown to catch it** |

## Why gates miss things

| Reason | Gate change |
|---|---|
| Fixture smaller or neater than real data | Production-size, messy fixture |
| State needs an action (open menu, overlay) | Add open states to the capture list |
| Check ran but looked at nothing | Print and require the examined count |
| Tool measures something else (links, not spacing) | Add the missing measurement, or an eye check |
| Only one role, theme, width or runtime | Extend the matrix |
| Fixed in one place, sibling missed | Search for the pattern as part of the fix |
| Global change, local damage | Visit the pages that relied on the old behaviour |
| Nobody owned the age of the data | Freshness alarm |
| Known and skipped | Record as accepted risk, with a name |

## Follow through

- Add the check before closing the review. Run it against the faulty version and see it fail.
- If the same class returns twice, stop adding checks and change the design so that it cannot happen.
- Delete checks that never find anything and cost a lot.
- Include your own process mistakes: tests written late, stale builds, claims made before checking.

## Output

The table, the gate changes with proof, and one paragraph: what the last gate claimed and what turned out to be true.
