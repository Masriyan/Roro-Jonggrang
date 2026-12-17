---
name: rj-disclosure-hygiene
description: Use when publishing or sharing anything outside the team (open-sourcing a repository, changelog, release notes, documentation, screenshots, archives, error messages, public API fields), or when private project names, client names, secrets or internal details must not leak.
license: MIT
---

# Disclosure Hygiene

## Overview

Everything published is read by someone looking for a way in. **Tell users what changed for them. Keep how it works inside to yourself.**

## Scan the files

Write private terms (project names, clients, domains, hostnames, usernames, emails) one per line in a file **outside** the folder you will publish. The list is itself a leak.

```bash
python3 scripts/leakscan.py ./to-publish --terms ~/private/terms.txt
```

The script searches file names, text, and the contents of zip archives for those terms and for common secret formats. It prints the location and a label, never the value or the term. It exits with 1 on any hit and says how many files it read.

It cannot read images, PDFs or the git history. Check those separately:

- Images: look at each one. Address bars, usernames, tabs, notifications, metadata.
- History: `git log -p --all` contains everything ever committed. Publish from a new repository if the old one held private material.
- Commit author names and email addresses.

## Read for meaning

A scan misses a description that identifies something without naming it. Ask whether a person who knows the owner could recognise it from:

- exact counts, dates, version numbers or an unusual feature list
- a host, region, customer type or incident that only one project had
- copied comments, test data, paths or sample output

Rewrite as a general lesson with a neutral example. Do not just change the name.

## Public changelog

| Write | Leave out |
|---|---|
| What the user can do now | File, class, table and setting names |
| What was wrong, from the user's side | How to trigger it on an older version |
| What the user must do | Host, provider, limits, internal tools |
| "Security improvements. Please update." plus an advisory when users must act | Exact mechanics before users have had time to update |

Keep operator detail in a private note. Apply the same care to error pages, API fields, headers and status pages. Do not use this to hide an incident from people affected by it: they must be told.

## Report

Files read, hits by type and location, items checked by eye, items not checked.

## If something already leaked

Rotate the secret first. Then remove it. Assume copies exist: deleting the file or rewriting history does not undo a disclosure.
