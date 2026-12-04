#!/usr/bin/env bash
set -euo pipefail
root=$(git rev-parse --show-toplevel)
# The project's Python: AGENTS_PYTHON first, then a virtual environment at
# .project/venv, then .venv, then python3 on PATH. The same order holds in the
# other inherited commands. Bytecode is never written into the source tree.
python=${AGENTS_PYTHON:-}
if [[ -z "$python" ]]; then
  if [[ -x "$root/.project/venv/bin/python3" ]]; then
    python=$root/.project/venv/bin/python3
  elif [[ -x "$root/.venv/bin/python3" ]]; then
    python=$root/.venv/bin/python3
  else
    python=python3
  fi
fi
export PYTHONDONTWRITEBYTECODE=1
exec "$python" -I "$root/.agents/scripts/shared/content_registry.py" --root "$root" "$@"
