<!-- SPDX-License-Identifier: CC-BY-4.0 -->

# Working through a Surface 2 conversion with AI

This is a self-service experiment. The host does not offer individual Linux troubleshooting. There is no support queue or automated AI responder. You can use ChatGPT or another assistant to compare your device with this record. A reader without an assistant can follow the same checks.

## What to give your assistant

Share the README and the relevant pages from [boot](docs/boot.md), [prerequisites](docs/prerequisites.md), [display](docs/display.md) or [touch](docs/touch.md). If the assistant cannot open the repository, paste the relevant section. Include the exact model, current operating system, what is physically visible and the last step that worked. Remove usernames, IP addresses, device IDs unique to your machine and private paths. Never share a password, recovery key, SSH key, disk image or complete backup.

## Starter prompt

> Help me evaluate the experimental surface2-linux notes for my own tablet. My exact model is ___. My current OS is ___. My goal is ___. I have reached ___ and I see ___.
>
> Start by confirming the model and recovery options. Compare my setup with the project prerequisites and distinguish tested observations from hypotheses. Give me one read-only check at a time, explain what it will tell us, and wait for my result. Do not assume access to my computer. Do not reuse someone else's disk numbers or GPIO assignments. Before proposing any change, explain the risk, the backup needed, the test for success and how to undo it. Stop if the hardware, kernel or tree differs. Do not automate disk changes, boot changes or GPIO writes.

## Choose the next check

| Symptom | Evidence to collect first |
| --- | --- |
| No logo | Check charging and firmware startup before investigating Linux. |
| Kernel waits for root | Compare the intended Linux partition with the boot argument locally. Never publish the identifiers. |
| Dark screen | Record whether the console appeared and whether SSH still works. A screenshot cannot prove that the panel is lit. |
| Touchscreen listed but no input | Compare the [touch interrupt counts](docs/touch.md#verify-without-driving-the-pin) before and after touching the glass. |
| Module mismatch | Compare the running release, build configuration and [module requirements](docs/prerequisites.md). Never force-load a module. |

## For future AI-assisted maintenance

Start with the [release checklist](REVIEW.md). Inspect the proposed changes and keep code and test results separate. Recheck paths, licence notices, checksums and links before publishing. A successful source check or emulation run is not a tablet test. Ask a person to verify what appears on the panel and what happens when the glass is touched. Record regressions as well as successes.

If you have a reproducible correction or independent hardware result, see the [reporting guide](REVIEW.md#reporting-a-test). Responses and future updates are best effort.
