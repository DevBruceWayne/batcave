#!/usr/bin/env bash
set -euo pipefail

# Batcave Session-Start Hook: emits a compact <=450 token startup brief
VAULT_DIR="${BATCAVE_VAULT:-$(pwd)}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

if [[ -f "${SCRIPT_DIR}/batcave.py" ]]; then
  python3 "${SCRIPT_DIR}/batcave.py" --vault "${VAULT_DIR}" brief --max-tokens 450
elif [[ -f "${VAULT_DIR}/batcave.py" ]]; then
  python3 "${VAULT_DIR}/batcave.py" --vault "${VAULT_DIR}" brief --max-tokens 450
fi
