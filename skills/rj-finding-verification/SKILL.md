---
name: rj-finding-verification
description: Use when findings from a scanner, reviewer, AI agent or earlier report need to be confirmed, rated or triaged, before reporting or fixing a suspected bug or vulnerability, and before claiming that something is fixed.
license: MIT
---

# Finding Verification

## Overview

A finding is a hypothesis. **Try to prove it wrong. Report what survives.**

## For each finding

1. **Restate it** in one sentence: this input, at this place, causes this effect for this person.
2. **Find the missing link.** Is the code reached? Can the attacker control the value? Does an earlier layer stop it? Does the framework already handle it?
3. **Reproduce** on the frozen candidate with the smallest harmless case. A complete deterministic path, cited line by line, also counts.
4. **Run the control.** The same steps without the trigger must not show the effect.
5. **Assign a status:** Confirmed, Plausible (name the missing fact), Refuted or By design.
6. **Rate the effect you saw**, not the category. Definitions are in `rj-gate`.
7. **Merge duplicates** by root cause. List all affected places under one finding.

Use a reviewer who did not write the code and has not seen the author's reasoning. If you are both author and reviewer, say so in the report.

## Findings from others

Earlier reports, scanners and agents are often right and sometimes not. Reproduce each one before fixing it. Fixing an invalid finding adds risk for no benefit. Keep refuted items with the reason.

## Verifying a fix

1. The reproduction ran and **failed** before the fix. If you never saw it fail, you cannot say it was fixed.
2. The same reproduction now passes.
3. Variants pass: other encodings, roles, entry points and siblings.
4. The full suite passes on the new candidate.
5. Normal use still works.

"Fixed" needs 1 to 5. With fewer, write "changed, not verified" and name what is missing.

## Red flags

| Thought | Do this |
|---|---|
| "This is a well-known bad pattern" | Show that it is reachable here |
| "Probably exploitable" | Plausible, with the missing fact |
| "The scanner says High" | Rate it yourself |
| "I read the fix, it looks right" | Run the reproduction |
| "It is hard to reproduce, mark it Critical to be safe" | Difficulty is not severity |
| "More findings look more thorough" | Noise hides the important one |

## Output

One row per finding: ID, status, severity, evidence, root cause, places affected. Then the refuted list.
