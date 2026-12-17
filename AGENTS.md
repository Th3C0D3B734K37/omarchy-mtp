# AGENTS.md — omarchy-mtp

Repository-specific engineering instructions, adapted from MUSASHI. This is not a verbatim copy of the private global agent specification.

## Objective
Maintain a small, auditable, shell-independent MTP helper for Omarchy. Prioritize correctness, evidence, reproducibility and user data preservation over added features.

## Protocol
- Inspect existing code and relevant upstream behavior before changing it. Implement the smallest coherent change, test it, then document it.
- Do not fabricate execution results. Separate observed behavior, assumptions, and unverified hardware behavior.
- Preserve user work and configuration; do not silently overwrite unrelated files, force unmounts, remove dependencies, or modify shell startup files.
- Avoid partial Arch upgrades. No automatic package database refresh or system upgrade. Require explicit opt-in for privileged package operations.
- Treat device URIs and filenames as data. Quote expansions, avoid eval and wildcard device selection, and never execute discovered strings as code.
- Keep the runtime Bash/GIO-based unless evidence justifies additional dependencies. Python is for tests only.
- Resolve the selected device's exact URI and local path; reject ambiguous device selections. Preserve useful errors and log GUI launch failures.
- Use deterministic tests. Run syntax checks for each shell script, mocked behavioral tests, and ShellCheck where available. Do not claim real MTP validation without hardware evidence.
- Do not collect or commit credentials, personal device identifiers, or private logs.
- Keep README, CLI help and tests consistent. Report limitations and any consequential design decisions.

## Verification

```bash
for f in bin/phone install.sh uninstall.sh omarchy-mtp.sh; do bash -n "$f" || exit; done
python3 tests/test_phone.py
shellcheck bin/phone install.sh uninstall.sh omarchy-mtp.sh
```

Use TESTING.md for manual acceptance tests. Do not publish a release or push to a remote without the user's authorization.
