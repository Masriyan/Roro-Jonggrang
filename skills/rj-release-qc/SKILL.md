---
name: rj-release-qc
description: Use when building, checking or approving a release archive, patch, installer or deployment, when an update could overwrite configuration or data, or when code passed tests but the packaged artifact has not been installed and tested.
license: MIT
---

# Release QC

## Overview

QA examined the work. QC examines **the exact bytes that ship**. Passing tests in the working tree say nothing about a file that was left out of the archive.

## Build

1. Clean, committed tree. Build from the commit, not from the folder.
2. Choose files by **allowlist**. Never ship configuration with real values, data, logs, caches, reports, agent notes or test passwords.
3. Version, manifest and changelog agree with the candidate.
4. The build stops at the first failed check. A check that only prints is not a gate.

## Prove the archive

For **every** base version you claim to support:

1. Take a clean copy of that base, with marker files in the protected locations (configuration, data).
2. Apply the archive the way a user would.
3. Compare with the candidate tree. Zero differences.
4. Protected files are unchanged.
5. Run the full suite **on the result**, on the oldest and newest supported runtime.
6. Start it and open the main pages.

The bundled script covers steps 1 to 4 for zip archives:

```bash
python3 scripts/verify_package.py release.zip --candidate ./candidate --base ./base-1.4 \
  --protect config.php --protect data --ignore tests
```

It also rejects unsafe paths, symbolic links and commonly forbidden files, and prints the SHA-256. An overlay cannot delete files. Files removed since the base show up as differences: ship a removal step.

## Before handing over

- Secret scan of the archive contents, including the project's own known values (`rj-disclosure-hygiene`).
- Checksum file made from the final bytes and verified again.
- Install notes: supported bases, steps, configuration to add, how to check it worked, **how to go back**.
- Backup and restore tried, not only described.
- Data migration run on a copy of realistic data, twice.

## Deploy

Deployment needs the owner's explicit approval, for this release. Back up, upload, then compare the hashes of the deployed files with the archive. Check the version, the main flows, the jobs and the error log. Report "deployed" only after the comparison.

## Report

Archive name and SHA-256, bases tested, differences, suite results per runtime, and what still waits for staging or production.

## Common mistakes

- Rebuilding after QA "with one small fix". New bytes, new QC.
- Uploading a preview before its QA is finished. Previews get installed.
- A manifest left over from the last version.
- File permissions that only the builder can read.
