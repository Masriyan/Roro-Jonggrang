---
name: rj-scope-inventory
description: Use when starting an audit, QA pass or review of a codebase or release, when it is unclear what is in scope or which version is being checked, or when a project claims a number of features, pages, modules or checks that nobody has counted.
license: MIT
---

# Scope and Inventory

## Overview

Count the temples before judging them. **You cannot say "everything was checked" until "everything" is a list.**

## Steps

1. **Write down permission and limits.** What may be touched, what is read-only, what is off limits. Is the request audit only, or audit and fix? If permission to test a live system is not stated, treat it as not given.
2. **Freeze the candidate.** Record the commit, tag or archive hash. If there is no version control, copy the tree and hash it. Test the copy. Never test a tree someone is still editing: results from two versions get mixed.
3. **Check it is the right tree.** Compare it with the other places the code lives (main branch, release branch, deployed copy). Work gets lost when a release is cut from a tree that lacks the last fix.
4. **Inventory from the code, not the documentation:**
   - entry points: routes, pages, commands, jobs, webhooks, public files
   - roles, including signed out
   - every input: parameters, uploads, headers, imported files, upstream responses
   - stores: databases, caches, logs, temporary files
   - outbound calls and who receives what
   - secrets: where they live, never their values
   - switches: feature flags and what happens when each is off
   - bundled datasets and the date of each one
5. **List the claims.** Take every promise from the README, the interface, comments and release notes: "validated before execution", "no tracking", "40 modules", "works offline". Each becomes a check.
6. **Match claims to code.** Implemented and called, implemented but never called, or missing.
7. **Rank by exposure times damage.** Spend the time there first.

## Output

| Item | Type | Exposure | Claim | In code | Checked by | Result |
|---|---|---|---|---|---|---|

Every row ends with a result or `NOT RUN`. Report coverage as a count: "41 of 44 routes exercised; 3 not run because ...".

## What this catches

| Looks like | Often is |
|---|---|
| A protective function with a good docstring | Dead code. Search for callers |
| A setting in the admin screen | Saved, never read |
| A feature flag set to off | Menu hidden, URL still works |
| "Checked before execution" | Checked in one path out of several |
| A dataset behind a lookup | Months old, with no refresh and no date shown |
| A clean version number | Manifest from the previous release |

## Common mistakes

- Sampling, then writing "all". Write "sampled 12 of 80".
- Taking the count from the README.
- Leaving out jobs, error pages, emails and exports because they are not in the menu.
