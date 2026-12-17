---
name: rj-test-integrity
description: Use when a test suite or CI run is green and that result will be relied on, when tests pass but users still find bugs, when a run ends with no summary, when tests are flaky or skipped, or when judging whether QA results can be trusted.
license: MIT
---

# Test Integrity

## Overview

In the legend the workers stopped because a fire in the east looked like sunrise. **A green result is a signal. Find out whether the sun is up.**

## Prove the suite can fail

Pick the three most important behaviours. For each one, break the code on purpose in a scratch copy, run the suite and confirm a test fails for that reason. Restore it. If nothing fails, that behaviour is untested whatever the coverage number says.

## False dawn checklist

| Signal | What to check |
|---|---|
| Exit code 0 | Is there a summary line with a count above zero? A process can die silently |
| Empty output | Crash, wrong path, or a filter that matched nothing |
| Count dropped since last run | Tests removed, skipped or no longer discovered |
| Group runs pass | Run the **full** suite; shared state and old fixtures break only there |
| "0 problems found" | Did the checker look? Print how many items it examined |
| Fixture-based check passes | Does the fixture contain the case? A seed written to the wrong store tests an empty page |
| Test written after the code | Does it assert the requirement, or copy current behaviour? |
| Expected values | Derived independently, or pasted from the output? |
| Everything mocked | One test must cross the real boundary |
| Page returns 200 | Is the body complete? Output may be cut off after the header was sent |
| Flaky test, rerun until green | Record the name and cause. Replace timing asserts with the property itself |
| Works here | Run on the oldest and newest supported runtime |

## Guard the run

The bundled script runs a command and fails unless a real summary appears:

```bash
python3 scripts/require_summary.py --min-tests 200 -- npm test
```

It fails when the exit code is non-zero, no summary is found, any test failed, or fewer tests ran than expected. Use `--pattern` with named groups `passed` and `failed` for other formats.

## Find the gaps

Rank files by **untested statements times risk**, not by percentage. Entry points, permission checks, money, deletion and parsing of outside data come first. One harness that runs the real application against a local fixture is worth more than many small mocks.

Give a fixture site both a faulty case and a **corrected twin**. The check must flag the first and stay silent on the second.

## Report

State the command, runtime versions, passed / failed / skipped, the deliberate breaks you tried and which test caught each one, and the untested areas by name.

## Common mistakes

- Changing an assertion to make it pass without showing that the old expectation was wrong.
- Running QA on a tree that is still being edited.
- Trusting a checker's alarm without looking. Tools give false positives too; fix the tool, then rerun.
