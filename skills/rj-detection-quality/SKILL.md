---
name: rj-detection-quality
description: Use when a product classifies, scores, matches or detects things (scanners, rules, risk scores, fraud or spam filters, lookalike matching, AI judgements), when false positives are reported, or before changing a rule, threshold or verdict.
license: MIT
---

# Detection Quality

## Overview

A detector is a claim about the world. **Measure how often it is wrong, on things you know the answer to.** Accusing something harmless and clearing something harmful are both faults.

## Measure first

1. **Build a benign holdout with provenance.** Items that are harmless for a reason you can state, such as files from signed packages that still verify. Keep it out of rule writing.
2. **Build a labelled positive set** with source and hash. If you do not have one, recall is unknown. Say so.
3. **Record the baseline:** every item, score, label and verdict.
4. Report raw counts. "2 of 500" is honest. "0.00" is rounding.

## Change safely

Run the full corpus before and after, then diff **per item**. Explain every changed verdict by tracing it to the rule and the evidence. Check that tightening a rule did not lose a true detection. A wording or label change must not move a score unnoticed.

## Where false positives come from

| Pattern | Fix |
|---|---|
| Short substring inside a longer word | Word boundaries, longer context |
| Looks like the thing (number table, version like an IP, property name like a domain) | Validate structure: checksum, known suffix, range |
| Common word treated as a brand or name | Match the whole label, plus a second signal |
| Generic strings added up to a high score | Cap weak evidence; require one strong item |
| Platform indicator on the wrong platform | Show it, lower its weight |
| Reflected input read as proof | Remove the echo, then compare |

**Severe labels need corroboration:** two independent pieces of evidence, or one that is conclusive by itself.

## Validate independently

Confirm a detection by running a new check with a fresh random marker, not by reading the first result again. Use evidence that only the real condition can produce. Test a vulnerable fixture and its corrected twin: the twin must not be confirmed.

A model's opinion is an opinion. Label it, and keep it out of the confirmed count.

## Keep these apart

- **Extracted** vs **malicious**: finding a URL does not make it bad.
- **Coverage** vs **risk**: "could not open the archive" is not "low risk".
- **Confidence** vs **severity**.
- **Known fact** vs **inference**, in the text the user reads.

## Report

Set sizes and provenance, raw false positives and negatives by type, the per-item diff, examples of each remaining error, and what has no measurement.

## Common mistakes

- Tuning on the holdout. It is then no longer a holdout.
- Fixing one reported false positive with a special case, and not searching for its family.
