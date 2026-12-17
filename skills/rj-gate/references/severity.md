# Severity and status

Rate the effect that was shown, in the product's real deployment. Not the worst case of the category.

| Severity | Meaning | Release |
|---|---|---|
| **Critical** | Remote takeover, mass data exposure or loss, usable without special access | Blocks |
| **High** | Serious harm to users or data with realistic conditions; a core function is down; a live secret is exposed | Blocks |
| **Medium** | Real harm with limiting conditions; a feature gives wrong results; a workaround exists | Fix or record acceptance |
| **Low** | Minor harm, hardening, cosmetic fault that affects use | Schedule |
| **Info** | Observation, no action needed | None |

Raise one level if the product reports **clean, safe or done** when it does not know. People act on that answer.

| Status | Meaning |
|---|---|
| **Confirmed** | Reproduced, or a complete deterministic code path is cited line by line |
| **Plausible** | Evidence points to it; one named fact is still missing |
| **Refuted** | Tested and false. Keep it in "considered and dropped" |
| **By design** | Real behaviour, intended, with the reason and its limit written down |

Operational faults (configuration, hosting, leftover files) get the same scale. Label them `operational` so the right person fixes them.
