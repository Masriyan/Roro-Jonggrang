#!/usr/bin/env bash
# Run a command with loopback networking only (Linux, unprivileged user namespaces).
# Usage: bash offline.sh -- COMMAND [ARGS...]
# Refuses to run the command unless isolation is proven.
set -euo pipefail

if [ "${1:-}" = "--inside" ]; then
  shift
  ip link set lo up
  # IPv6 keeps unreachable and loopback entries even when isolated, so look at interfaces as well.
  if ip -o link show up | grep -vqE '^[0-9]+: lo:' || ip route show | grep -q .; then
    echo "offline.sh: an outside route exists, refusing to run" >&2
    exit 3
  fi
  echo "offline.sh: isolated, loopback only" >&2
  exec "$@"
fi

[ "${1:-}" = "--" ] && shift
[ $# -gt 0 ] || { echo "usage: bash offline.sh -- COMMAND [ARGS...]" >&2; exit 2; }
for tool in unshare ip; do
  command -v "$tool" >/dev/null || { echo "offline.sh: '$tool' not found; use a container with networking disabled" >&2; exit 2; }
done
self=$(readlink -f "$0")
exec unshare --user --map-root-user --net -- bash "$self" --inside "$@"
