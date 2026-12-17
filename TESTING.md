# Verification

## Automated evidence for v0.1.0

- Bash syntax checks: passed for all four executable scripts.
- Python unittest suite: 27 tests passed, run as unprivileged `nobody` in a Linux container. The earlier test invocation timed out near completion; a complete rerun using system Python passed.
- ShellCheck: not installed in the authoring environment; configured in GitHub Actions but not run locally.
- Physical phone, Omarchy graphical session, real GIO, Folio and real detached GUI behavior: not tested in the authoring environment.

The mocked tests exercise discovery, URI preservation, selection, mounting, unmounting, missing device or manager, launch arguments and private logs, install/reinstall/uninstall, collision handling, and dependency check refusal. They do not establish compatibility with a particular phone or file manager.

## Manual acceptance checklist (before release)

Run in a normal Omarchy graphical session, not as root.

- [ ] `./install.sh` installs without touching shell configuration; `type -a phone` resolves the expected command.
- [ ] `phone --list` with no phone reports no device; `phone --status` exits nonzero.
- [ ] Connect an unlocked Android phone using File Transfer; `phone --list` reports an MTP URI.
- [ ] `phone --mount` mounts, `phone --path` prints an accessible path and `phone --status` reports mounted.
- [ ] `phone` opens the correct device in Folio; closing the terminal does not close the file manager.
- [ ] Copy a disposable file to the phone, verify its contents, then copy it back and compare checksums. Do not test on irreplaceable data.
- [ ] `phone --fm thunar` and `phone --uri --fm thunar` work if Thunar is installed.
- [ ] Connect two devices: selection is required, and each selected mount path corresponds to the correct phone.
- [ ] Finish transfers, close open files, and run `phone --unmount`; verify with `phone --status`, then unplug safely.
- [ ] Verify a missing executable reports an error and an unavailable FUSE path provides useful guidance.
- [ ] Reinstall and uninstall; confirm dependencies and shell configuration remain intact.

Record Omarchy, GIO/GVFS, Folio and Android versions and redacted results before tagging a release. Do not publish device serial numbers.
