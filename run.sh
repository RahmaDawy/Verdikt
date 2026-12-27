#!/usr/bin/env bash
# Starts AI Idea Court on macOS and Linux.
cd "$(dirname "$0")" || exit 1

for candidate in python3 python3.14 python3.13 python3.12 python3.11 python; do
  if command -v "$candidate" >/dev/null 2>&1 &&
     "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 11))' >/dev/null 2>&1; then
    exec "$candidate" run.py
  fi
done

echo
echo "Python 3.11 or newer was not found."
echo "Install it from https://www.python.org/downloads/ then open a new terminal and run this again."
exit 1
