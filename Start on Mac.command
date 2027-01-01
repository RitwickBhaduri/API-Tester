#!/bin/bash
cd "$(dirname "$0")" || exit 1
if ! python3 --version >/dev/null 2>&1; then
  echo "Python 3 is needed once. Click Install in the window that appears, then open this file again."
  xcode-select --install
  read -r -p "Press Enter to close."
  exit 1
fi
python3 api-tester.py
