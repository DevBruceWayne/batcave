#!/usr/bin/env bash
set -euo pipefail

# Batcave Session-End Hook: re-indexes Markdown vault into SQLite FTS5
VAULT_DIR="${BATCAVE_VAULT:-$(pwd)}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

if [[ -f "${SCRIPT_DIR}/batcave.py" ]]; then
  python3 "${SCRIPT_DIR}/batcave.py" --vault "${VAULT_DIR}" sync >/dev/null
elif [[ -f "${VAULT_DIR}/batcave.py" ]]; then
  python3 "${VAULT_DIR}/batcave.py" --vault "${VAULT_DIR}" sync >/dev/null
fi
