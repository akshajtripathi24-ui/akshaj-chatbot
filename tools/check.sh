#!/bin/bash
# The full bug check. It stops at the first thing that fails: bash tools/check.sh <python>
set -eo pipefail
cd "$(dirname "$0")/.."
PY="${1:-python3}"
npm test 2>&1 | grep -E "^not ok|^# (pass|fail)"
node tests/browser/website.mjs | grep -vE "^ok|^$"
"$PY" -W ignore pc/tests/test_pc.py 2>&1 | grep -E "FAIL|ERROR|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_features.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_connect_chat.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_workshop.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_school.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_convert.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_everyday.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_accounts.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_personal.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
if command -v kicad-cli > /dev/null; then "$PY" -W ignore -X utf8 pc/tests/make_board.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"; fi
node tests/browser/pc.mjs "$PY" | grep -vE "^ok|^$"
rm -rf pc/brain/data; find pc -name __pycache__ -prune -exec rm -rf {} +
echo "Everything passed."
