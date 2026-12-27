#!/usr/bin/env bash
# Explicit owner invocation only. A dedicated loopback Comfy process exits with this script.
set -euo pipefail
cd "$(dirname "$0")"
export F3_HOME="${F3_HOME:-$HOME/.local/share/f3-factory}"
: "${F3_HOURLY:?Set actual hourly rate}" "${F3_BUDGET:?Set generation cap}"
py="$F3_HOME/venv/bin/python"
"$py" -c 'import socket,os; s=socket.socket(); s.bind(("127.0.0.1",int(os.getenv("F3_PORT","8188")))); s.close()'
bash comfy.sh >"$F3_HOME/comfy-$(date +%s).log" 2>&1 &
service=$!
trap 'kill "$service" 2>/dev/null || true; wait "$service" || true' EXIT
for i in {1..120}; do
  kill -0 "$service" || { echo "Comfy startup failed. Check log in $F3_HOME"; exit 1; }
  if "$py" -c 'from workflows import api; api("system_stats")' 2>/dev/null; then
    bash smoke.sh --gpu "${1:-mock/smoke.csv}"
    exit 0
  fi
  sleep 2
done
echo "Comfy startup timed out"
exit 1
