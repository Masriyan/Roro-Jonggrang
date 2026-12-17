---
name: rj-security-review
description: Use when reviewing an application or change for exploitable flaws before release, auditing code and deployed configuration, or when new parameters, uploads, outbound requests, roles, sign-in, admin actions or API keys were added.
license: MIT
---

# Security Review

## Overview

Find what an attacker can do, show it, and state what was not examined. **A missing best practice is not a vulnerability until you can name who is harmed and how.**

Only review systems the owner is authorised to have tested. Use harmless markers. Never run destructive payloads, and stop at the minimum proof.

## Steps

1. **Draw the trust boundaries:** visitor, member, member of another organisation, staff, upstream service, host, build pipeline. Ask of each crossing: who is trusted here, and what checks it?
2. **Review code and deployed configuration.** They differ. A safe default in code can be overridden in production.
3. **Follow data** from every input in the inventory to every sink. Then reverse it: list each dangerous sink and trace back.
4. **Work through** [references/checklist.md](references/checklist.md). Record each line as finding, clean (with the cases tried) or not covered.
5. **Test abuse, not only injection:** free resource use, invitation and reset flows, repeated actions, making the server send requests or mail for someone else.
6. **Test each finding** with `rj-finding-verification`.
7. **Look for siblings.** One flaw usually has the same pattern elsewhere. Search the codebase, and fix at the shared point where possible.

## Questions that find the most

| Question | Why |
|---|---|
| Is the check called on **every** path to the action? | Guards exist but are bypassed by jobs, APIs and old routes |
| Does the check ask "allowed?" or only "signed in?" | Object-level access is missed most often |
| What happens when the check itself fails? | It must refuse. Look for a fallback that turns verification off |
| What does the switch do when off? | The menu disappears, the endpoint remains |
| Does each redirect hop get validated again? | First URL checked, second followed blindly |
| Which address does the limiter see? | Headers can be forged unless the proxy is verified |
| Where can a stored key be sent? | "Test connection" with a new URL can send the saved key to it |
| What do errors and logs contain? | Keys in query strings end up in messages and exports |
| What else is in the web root? | Archives, reports, backups, dumps |

## Output

For each finding: severity and status as defined in `rj-gate`, location, steps, observed effect, fix and retest. Then two required lists:

- **Checked and clean**, with the cases tried: "blocked 12 private and reserved address forms, including mapped IPv6".
- **Not covered**, stated plainly: "templates sampled, not fully traced".

If a live secret is found, report its location and recommend rotation at the provider. Deleting the line is not enough. Never print the value.

## Common mistakes

- Pasting scanner output. Every line needs a person or agent to confirm it.
- Reporting the category's worst case instead of the effect you showed.
- Reviewing only the diff when the diff calls into old code.
- Stopping at "input is escaped" without asking in which context.
- Writing the fix during an audit-only request.
