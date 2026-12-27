#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export F3_HOME="${F3_HOME:-$HOME/.local/share/f3-factory}"
py="$F3_HOME/venv/bin/python"
case "${1:-}" in
  --mock)
    "$py" factory.py generate --input mock/smoke.csv
    "$py" factory.py qc ;;
  --gpu)
    : "${F3_HOURLY:?Set the actual hourly rate}" "${F3_BUDGET:?Set a total generation cost cap}"
    file="${2:-mock/smoke.csv}"
    "$py" factory.py plan --smoke --input "$file" --batch "${F3_BATCH:-smoke}"
    "$py" factory.py generate --smoke --input "$file" --gpu --confirm --hourly "$F3_HOURLY" --budget "$F3_BUDGET" --minutes "${F3_MINUTES:-30}" --max-jobs "${F3_JOB_LIMIT:-12}" --batch "${F3_BATCH:-smoke}" ;;
  *) echo 'Use --mock or --gpu [csv]'; exit 2 ;;
esac
