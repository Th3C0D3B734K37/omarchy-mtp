#!/usr/bin/env bash
set -euo pipefail
dest=$HOME/.local/bin/phone
marker='# Managed by omarchy-mtp (phone executable)'
if (($#)); then
  if [[ $# == 1 && ( $1 == --help || $1 == -h ) ]]; then printf 'Usage: ./uninstall.sh\n'; exit 0; fi
  printf 'uninstall: unknown arguments\n' >&2; exit 1
fi
((EUID != 0)) || { printf 'Run as your normal user, not root.\n' >&2; exit 1; }
if [[ ! -e $dest && ! -L $dest ]]; then printf 'Already uninstalled.\n'; exit 0; fi
if [[ ! -f $dest || -L $dest ]] || [[ $(sed -n '2p' -- "$dest") != "$marker" ]]; then
  printf 'Refusing to remove unrelated file: %s\n' "$dest" >&2; exit 1
fi
rm -- "$dest"
printf 'Removed %s. Dependencies, mounts, and logs left untouched.\n' "$dest"
