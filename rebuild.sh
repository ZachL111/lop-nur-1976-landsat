#!/bin/sh
# One command: works out the results again from the files kept in data/, review/ and results/, draws the figures, writes the README and the paper,
# and checks the paper against the results. code/rebuild.py says which results are taken as they are.
#   ./rebuild.sh
# Needs Python 3.12 or newer and, the first time, the internet for seven packages. Set PYTHON to use a particular one.
set -e
cd "$(dirname "$0")"
# the list of packages is copied into .venv only after they are all installed, so a first run that broke off is repeated
if ! cmp -s requirements.txt .venv/installed.txt; then
  found=""
  for p in "$PYTHON" python3.12 python3.13 python3.14 python3 /opt/homebrew/bin/python3.1[2-9] /usr/local/bin/python3.1[2-9] "$HOME"/.local/*/python*/bin/python3.1[2-9]; do
    [ -n "$p" ] || continue
    if "$p" -c 'import sys; sys.exit(sys.version_info < (3, 12))' >/dev/null 2>&1; then found="$p"; break; fi
  done
  if [ -z "$found" ]; then echo "Python 3.12 or newer is needed. Set PYTHON=/path/to/python3.12 and run again."; exit 2; fi
  "$found" -m venv --clear .venv
  .venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements.txt
  cp requirements.txt .venv/installed.txt
fi
exec .venv/bin/python code/rebuild.py "$@"
