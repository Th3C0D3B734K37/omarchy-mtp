#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
case ${1:-} in
  --uninstall) shift; exec "$root/uninstall.sh" "$@" ;;
  --install) shift; exec "$root/install.sh" "$@" ;;
  --help|-h) printf 'Usage: ./omarchy-mtp.sh [--install [--deps|--skip-deps] | --uninstall]\n' ;;
  *) exec "$root/install.sh" "$@" ;;
esac
