# Qualification

How much checking is enough? Choose the level **before** starting, based on what could go wrong. Write it in the report.

## Levels

| Level | Name | For | Required stages |
|---|---|---|---|
| **Q1** | Checked | Internal tool, prototype, documentation | 1, 3, 9 |
| **Q2** | Qualified | Anything other people use | Q1 plus 2, 4, 5, 6, 7, 10, 11 |
| **Q3** | Independently qualified | Personal data, money, security products, wide use | Q2 with an independent examiner, all claimed bases and runtimes, restore tested, field check after release |

Stage numbers are those in [Methodology](METHODOLOGY.md). Stage 8 is required at every level when the product classifies, scores or detects. A stage that does not apply is `N/A` with a reason.

Choose the higher level when in doubt, or when the product tells people that something is **safe**.

## Criteria

| Area | Qualified when | Not qualified when |
|---|---|---|
| Candidate | One hash from first check to release | Edited after checking |
| Tests | Real count, no failures, deliberate breaks caught | No summary, unexplained skips, rerun until green |
| Function | Every role, populated data, effect confirmed in the store | Administrator only, or status codes only |
| Appearance | Both themes, narrowest and widest width, open states | No browser was run |
| Failure | Each dependency failed alone, unknown shown as unknown | A failed source displays as clean |
| Security | Boundaries tested, cases listed, gaps stated | Scanner output only |
| Accuracy | Raw error counts on labelled data | "Looks right" |
| Package | Applied to every claimed base, identical to candidate | Tested only in the working tree |
| Disclosure | Zero hits, images seen | Scan without a list of private terms |
| Report | "Not covered" filled in | "Everything checked" |

## Minimum per change

A full gate for each small edit is not realistic. Match the checks to the change:

| Change | At least |
|---|---|
| Text or documentation | Links, disclosure |
| Style | Visual matrix of affected pages, plus pages that share the rule |
| Logic | Failing test first, full suite, affected flows |
| Query or job | Production-size data, query plan, interruption |
| Input, sign-in, permission, upload, outbound request | Security review of the path and its siblings |
| Rule, score or threshold | Per-item diff on the corpus |
| Dependency | Reachability of known faults, full suite, license |
| Packaging | Release QC on every base |

## Expiry

A qualification belongs to one candidate in one environment. It ends when the code, configuration, runtime or an important dependency changes.
