---
name: rj-resilience-qa
description: Use when a page or job depends on databases, third-party APIs, caches or large datasets, when adding a panel to an existing page, when production shows timeouts, 500 errors or pages cut off half way, or when a failed source could be shown as "nothing found".
license: MIT
---

# Resilience QA

## Overview

Two rules:

1. **A failing part fails alone.** One broken panel never takes the page with it.
2. **Unknown is not clean.** "We could not check" and "we checked and found nothing" are different answers, in the data, the screen, the export and the score.

## Break each dependency

For every upstream source, store and optional helper, force each failure and record what the user sees:

| Failure | Expected |
|---|---|
| Connection refused, DNS failure | That part says "unavailable"; the rest works |
| Accepts, then never answers | Time limit reached, same result |
| 401, 403, 429, 500 | Treated as failure, not as an empty result |
| 200 with an HTML error or challenge page | Recognised as failure |
| 200 with a changed or wrapped shape | Recognised as failure and logged |
| Partial pages or a short count | Marked incomplete, not cached as complete |
| Helper missing or throws | Panel falls back; sections below still render |
| Store locked, read-only or full | Clear message, no data loss |
| Cache empty on first run | Honest empty state |

Check the body, not just the status code. When output is cut off mid-page, suspect a fatal error that was hidden from the screen. Read the server's error log.

## Rendering rules

- No network or DNS calls while rendering a page. Fetch in a job, read from a cache.
- Isolate each panel, and log what it caught. Silent catching hides the fault from you as well.
- A page that calls a new helper ships together with that helper.

## Scale

Small fixtures hide slow queries. Build data at production size, or larger, then:

- Read the query plan of every query used in rendering. Look for full scans, especially `OR` with a leading-wildcard `LIKE`.
- Measure time and peak memory against the real host's limits, not the laptop's.
- Give render work a deadline. Move heavy work to a job.
- Run two jobs at once, kill one half way, run it again. No duplicates, no stuck lock.

## Freshness

For each job and dataset: how would anyone know it stopped? Show the age, and alert when it passes a limit. Keep the last good copy when a refresh fails, and show its date.

## Report

A table of dependency × failure × what the user saw. Any case that displayed clean, safe, zero or a good score from a failed source is at least **High** if people act on it.

## Common mistakes

- Testing only "server down". Hanging and wrong-shape responses are more common and worse.
- Averaging over sources that did not answer.
- Retrying a rate-limited source without backing off.
