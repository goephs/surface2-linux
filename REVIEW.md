<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Experimental release checklist

This release shares source and observations from one Microsoft Surface 2. It is intended for review and independent testing. No support for unattended installation is claimed.

## GitHub settings

- Intended location: `goephs/surface2-linux`. Suggested description: Experimental Surface 2 Linux notes, touchscreen and desktop startup, with AI-assisted troubleshooting. Tested on one Tegra 4 tablet.
- Suggested topics: `surface2`, `tegra`, `armv7`, `linux`, `touchscreen`, `bookworm`.
- Suggested support policy: keep Issues and Discussions off initially if no one can triage them. Direct readers to [self-service troubleshooting](SUPPORT.md). The repository does not run a support bot.

## Before pushing

- Read the [credits](AUTHORS.md), [licence scope](LICENSE) and [source inventory](SOURCES.md). Confirm the public identity and review all commit metadata with `git log --format=fuller main`.
- Run `python3 tools/check.py` in a clean checkout. Review `git ls-tree -r --name-only main` and `git remote -v`. The automated check only inspects indexed content.
- Publish only the reviewed main branch. Keep local draft history, recovery files and hardware outputs out of releases. Never push all branches or mirror this working repository.
- Mark the first GitHub release as a **pre-release**. Use the [release notes](docs/publication.md). Avoid attaching compiled modules or boot media.

## Independent work still needed

- Review ownership of GPIO 108 with a kernel maintainer. The panel driver owns the same line. Test cleanup, suspend, battery operation and another device before recommending wider use.
- Rebuild against a complete matching ARM kernel build tree and confirm the exact source lineage of the baseline DTB. See [verified input files](docs/prerequisites.md).
- Compare a Windows restart with a cold start. Investigate USB host power, shutdown and intermittent display failures separately.

## Reporting a test

Include model, kernel release, tree variant, AC or battery, boot method, visible desktop, elapsed time, before and after interrupt counts and the physical gesture. Describe recovery if it failed. Redact usernames, hostnames, network addresses, unique disk identifiers and serial numbers. Do not attach complete logs or firmware dumps.
