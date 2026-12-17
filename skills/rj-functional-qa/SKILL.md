---
name: rj-functional-qa
description: Use when checking that an application's features, buttons, forms, settings, roles, exports or jobs really work, after a change that touches user flows, or when a control "does nothing", a setting has no effect or a feature works only for some accounts.
license: MIT
---

# Functional QA

## Overview

**Check the effect, not the click.** A button that shows "Saved" has passed only when the change is there after a reload, in the store, for the right account.

## Pass 1: static pairing

Every control needs a partner. Search the code for orphans on either side:

| Control | Partner |
|---|---|
| Submit button with a name or value | Server code that reads it |
| Form action | Handler |
| State-changing form | Anti-forgery token, checked on the server |
| Toggle | Code that reads the value **and** a way to send "off" |
| `data-*` attribute, element ID | Script or style that uses it |
| Script selector | A page that contains the element |
| Internal link | A page that exists |
| Setting | Code whose behaviour changes |

## Pass 2: run it, per role

Cover signed out, normal user, another normal user, and administrator. For each flow:

1. Happy path with realistic, **populated** data. Confirm after reload and in the store.
2. Empty state, one item, many items, very long text.
3. Wrong input: missing, wrong type, an array where a string is expected, unusual Unicode.
4. Repeat: double click, back button, refresh after submit, two tabs.
5. Direct URL while signed out, as the wrong role, and while the feature flag is **off**.
6. Interrupted: session expired half way, dependency down.

## Pass 3: numbers and text

- Totals equal the sum of their parts. Cards, charts, tables and exports agree.
- Filters and counts cover the full set, not the first page.
- Time zones, day boundaries, partial weeks, year changes.
- "Last updated" is true.
- Exports open in the target program and match the screen.

## Pass 4: the parts nobody opens

Emails (capture them locally), scheduled jobs, error pages, password reset, unsubscribe, deletion, first run on an empty installation, and upgrade from the previous version with existing data.

## Report

List flows by role with `PASS`, `FAIL` or `NOT RUN`. Include the orphan counts from pass 1, including zeros: "31 actions, 0 without a handler".

## Common mistakes

- Testing only as administrator.
- Checking that a page returns 200 and calling the feature tested.
- A script that disables the submit button before the form is sent, so its value is lost. It looks fine and does nothing.
- Clicking state-changing controls on production. Use a test copy.
