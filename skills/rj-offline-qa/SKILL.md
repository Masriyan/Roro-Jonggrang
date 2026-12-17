---
name: rj-offline-qa
description: Use when running tests, QA or demos of software that calls external services, sends email or webhooks, scans targets or uses API keys, or when test output shows real-looking third-party data that fixtures did not contain.
license: MIT
---

# Offline QA

## Overview

**QA must not be able to reach anyone who did not agree to it.** Being careful is not a control. Remove the route.

## Set up

1. Run inside an environment with loopback only. On Linux:

   ```bash
   bash scripts/offline.sh -- npm test
   ```

   The script makes a private network namespace and checks that no outside route exists before it runs your command. Elsewhere use a container with networking disabled (`docker run --network none ...`).
2. Work on a **copy** of the project with an empty data directory. Never point QA at live data.
3. Replace every credential with a fake one, even offline.
4. Capture mail to a file. Send webhooks to a local listener.
5. Use reserved names: `example.com`, `example.test`, `*.invalid`, and the documentation ranges `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`.
6. Serve upstream responses from local fixtures: one good, one failing, one slow, one malformed.

Make the harness **refuse to start** when a route exists. A rule in a document is forgotten on the day someone calls the script directly.

## Signs that a run was online

Stop and investigate if you see:

- real company facts, real identifiers or current dates that no fixture contains
- a 401 from a provider you believed was unreachable: it received your request
- a run that is much faster or slower than the offline one

If it happened, tell the owner what was sent, to whom and when. Then fix the harness.

## When live checks are needed

Some faults show only with the real service. Get the owner's approval for that service. Use one request, the smallest scope and a test account. Mark the result `live` and keep it apart from the offline results.

## Report

State how isolation was enforced and how you proved it. If it could not be enforced, every check that might have left the machine is `NOT RUN`.

## Common mistakes

- Blocking HTTP in the test client only. Subprocesses, DNS and mail still leave.
- Testing against "some public site". Its owner did not agree.
- No timeout. In an offline run, an unanswered host must fail quickly, as it should in the field.
