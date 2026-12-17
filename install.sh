#!/usr/bin/env bash
set -euo pipefail
marker='# Managed by omarchy-mtp (phone executable)'
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
dest=$HOME/.local/bin/phone
mode=check
fail() { printf 'install: %s\n' "$*" >&2; exit 1; }
case ${1:-} in
  '') ;;
  --deps) mode=deps ;;
  --skip-deps) mode=skip ;;
  --help|-h) printf 'Usage: ./install.sh [--deps | --skip-deps]\n'; exit 0 ;;
  *) fail 'Unknown option; see --help.' ;;
esac
(($# <= 1)) || fail 'Too many arguments.'
((EUID != 0)) || fail 'Run as your normal user, not root.'
owned() { [[ -f $dest && ! -L $dest ]] && [[ $(sed -n '2p' -- "$dest") == "$marker" ]]; }
check_dest() {
  if [[ -e $dest || -L $dest ]]; then owned || fail "Refusing to overwrite unrelated file: $dest"; fi
}
check_dest
if [[ $mode != skip ]]; then
  command -v pacman >/dev/null || fail 'Arch pacman not found. Install GIO/GVFS MTP manually, then use --skip-deps.'
  if ! pacman -Q gvfs-mtp libmtp glib2 gvfs util-linux >/dev/null 2>&1 || ! command -v gio >/dev/null || ! command -v setsid >/dev/null; then
    if [[ $mode == deps ]]; then
      # No database refresh, unattended upgrades or --noconfirm.
      sudo pacman -S --needed gvfs-mtp libmtp glib2 gvfs util-linux
      if ! command -v gio >/dev/null || ! command -v setsid >/dev/null; then
        fail 'Required commands still unavailable.'
      fi
    else
      fail 'Missing dependencies. Review and run ./install.sh --deps (uses sudo pacman), or install them yourself.'
    fi
  fi
fi
mkdir -p -- "$(dirname -- "$dest")"
tmp=$(mktemp "${dest}.tmp.XXXXXXXX")
trap 'rm -f -- "$tmp"' EXIT
install -m 0755 -- "$root/bin/phone" "$tmp"
check_dest
# For first installation, no-clobber protects against a concurrent creation.
if [[ ! -e $dest && ! -L $dest ]]; then
  ln -- "$tmp" "$dest" || fail 'Destination appeared during installation; refusing to overwrite.'
else
  mv -T -- "$tmp" "$dest"
fi
printf 'Installed: %s\n' "$dest"
case :$PATH: in *:"$HOME/.local/bin":*) ;; *) printf 'Add ~/.local/bin to PATH in your shell, or invoke %s directly.\n' "$dest" ;; esac
printf 'Run phone --help. No shell configuration was modified.\n'
