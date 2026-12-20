#!/usr/bin/env bash
# Ejecuta desde cualquier directorio (Ubuntu, Linux, Colab con Bash).
set -euo pipefail
RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$RAIZ"
python3 scripts/pipeline_e5.py --modo "${1:-portable}"
