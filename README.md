# omarchy-mtp

Mount and browse Android phones on Omarchy with one terminal command.

`phone` uses the desktop's existing GIO/GVFS MTP backend and opens the selected device in Folio by default. It does not run a service, change your shell configuration, or implement another MTP driver.

## Requirements

- Omarchy / Arch Linux, running in your normal graphical desktop session with user D-Bus and GVFS available.
- `gvfs-mtp`, `libmtp`, `gvfs`, `glib2` (GIO), `util-linux` (`setsid`), Bash and standard GNU command-line utilities.
- Folio, or another installed file manager such as Thunar.
- An unlocked MTP-capable device, a USB data cable and File Transfer mode.

## Install

From the extracted or cloned repository:

```bash
./install.sh
```

If dependencies are missing, review the package transaction before running:

```bash
./install.sh --deps
```

This explicitly allows `sudo pacman -S --needed` to install the required packages using your existing package databases. There is no automatic database refresh, full system upgrade or unattended confirmation. If your package databases and installed system are inconsistent, resolve that separately; do not refresh databases and selectively upgrade packages. For a manually configured system, `./install.sh --skip-deps` bypasses dependency checks only.

The command is installed into `~/.local/bin/phone`. If this directory is not in your `PATH`, use `~/.local/bin/phone` directly or add it using your shell's normal configuration. The installer never edits `.bashrc`, `.zshrc`, or Fish config. Bash is required to execute the script, but the calling shell can be Bash, Zsh or Fish.

The wrapper `./omarchy-mtp.sh --install` is equivalent to `./install.sh`. Reinstalling updates a previously marked omarchy-mtp executable; an unrelated file or symlink is refused.

### Migrating from the original shell-function prototype

If you previously defined a `phone` alias or function, it may take precedence over the new executable. Check with `type -a phone` in Bash. Inspect and remove only your own old definition from your shell configuration if you no longer need it. In the current Bash session, `unset -f phone` removes a function and `unalias phone` removes an alias (only run the relevant command). The installer deliberately does not delete old definitions for you.

## Usage

Unlock your phone, connect it over USB and select **File Transfer / MTP**. Approve the phone's access prompt if shown.

```bash
phone                         # mount and open in Folio
phone thunar                  # shorthand: open in Thunar
phone --fm thunar             # explicit file manager
phone --list                  # list MTP URIs and mount state
phone --status                # list, with exit 1 when no device is found
phone --device 2              # choose a device from the current list
phone --mount --device 2      # mount without opening
phone --path --device 2       # mount and print local GVFS path
phone --unmount --device 2    # unmount once transfers are finished
phone --uri --fm thunar       # use an MTP URI instead of a FUSE path
phone --help
```

The default file manager can also be set with `PHONE_FM=thunar phone` in Bash. `--fm` accepts a single executable name or path, not a shell command with arguments.

If more than one device is discovered, single-device commands require `--device NUMBER` or an exact URI copied from `phone --list`. Numbers can change as devices connect and disconnect; prefer the URI when scripting. Mounting an already-mounted device and unmounting a discovered but already-unmounted device are harmless no-ops.

`phone` requests GUI launch in a detached session, so the terminal is not occupied by the file manager. It reports the location of a private launch log. A successful launch request is not proof that the file manager actually opened a window; inspect the log if it does not. Logs remain under `${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-mtp` until you remove them.

## Uninstall

Finish active transfers and unmount your device if needed, then run:

```bash
./uninstall.sh
# or: ./omarchy-mtp.sh --uninstall
```

Only the marked `~/.local/bin/phone` executable is removed. Dependencies, logs, existing shell definitions and mounts are left untouched.

## How it works

```text
phone -> gio mount -li -> choose exact MTP URI
      -> gio mount (if necessary)
      -> gio info (resolve actual local GVFS path)
      -> setsid -> file manager
```

For `--uri`, the file manager receives the MTP URI directly. For `--unmount`, GIO receives the selected URI and no forced unmount is attempted. The CLI parses GIO's human-readable output with `LC_ALL=C`; its format is not a stable machine API, so incompatible GIO changes may require an update.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| No device found | Unlock phone, use a data-capable cable, select File Transfer, reconnect and run `gio mount -li`. |
| Mount failed | Approve access on the phone, close competing MTP applications, check your desktop D-Bus session. |
| No local GVFS path | Check `gio info 'mtp://…/'` and the `gvfsd-fuse` process. Try `phone --uri --fm thunar` with a GIO-aware manager. |
| File manager missing | Install your chosen manager separately or specify another executable. |
| GUI does not appear | Inspect the launch log printed by `phone`. |
| `phone` still calls an old function | Inspect shell command resolution (see migration section). |

Do not run the CLI with `sudo`; GVFS mounts belong to the graphical user session. MTP is not a normal block filesystem. File manager behavior, device support and file operation semantics depend on GVFS, libmtp and the phone firmware. iOS/AFC and PTP are out of scope.

## Development and validation

```bash
for f in bin/phone install.sh uninstall.sh omarchy-mtp.sh; do bash -n "$f" || break; done
python3 tests/test_phone.py
shellcheck bin/phone install.sh uninstall.sh omarchy-mtp.sh
```

Python is required for tests only. The test suite mocks GIO and the detached GUI launcher, and uses temporary home directories. Run as a non-root user to include installation tests. See [TESTING.md](TESTING.md) for the physical-device release checklist.

## References

- [ArchWiki: Media Transfer Protocol](https://wiki.archlinux.org/title/Media_Transfer_Protocol)
- [Arch package: gvfs-mtp](https://archlinux.org/packages/extra/x86_64/gvfs-mtp/)
- [GNOME GVFS documentation](https://wiki.gnome.org/Projects/gvfs/doc)
- [GLib GIO command implementation](https://github.com/GNOME/glib/blob/main/gio/gio-tool-info.c)

## License

MIT. See [LICENSE](LICENSE).
