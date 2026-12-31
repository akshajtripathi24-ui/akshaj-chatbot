#!/bin/bash
# The full bug check. It stops at the first thing that fails: bash tools/check.sh <python>
set -eo pipefail
cd "$(dirname "$0")/.."
PY="${1:-python3}"
# The two slow ones run beside the rest
LOGS="$(mktemp -d)"
"$PY" -W ignore -X utf8 pc/tests/test_video.py > "$LOGS/video" 2>&1 & VIDEO=$!
if command -v kicad-cli > /dev/null; then "$PY" -W ignore -X utf8 pc/tests/make_board.py > "$LOGS/boards" 2>&1 & BOARDS=$!; fi
npm test 2>&1 | grep -E "^not ok|^# (pass|fail)"
node tests/browser/website.mjs | grep -vE "^ok|^$"
"$PY" -W ignore pc/tests/test_pc.py 2>&1 | grep -E "FAIL|ERROR|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_features.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_connect_chat.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_workshop.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_school.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_studio.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_home.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_keep.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_coding.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_science.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_puzzles.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_writing.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_making.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_weblab.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_tunes.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_training.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_platform.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_accuracy.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_makers.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_pictures.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_convert.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_everyday.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_accounts.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
"$PY" -W ignore -X utf8 pc/tests/test_personal.py 2>&1 | grep -E "FAIL|Error|^Ran|^OK"
node tests/browser/chatpage.mjs "$PY" | grep -vE "^ok|^$"
node tests/browser/pc.mjs "$PY" | grep -vE "^ok|^$"
for job in "$VIDEO video" ${BOARDS:+"$BOARDS boards"}; do
  set -- $job
  if wait "$1"; then echo "$2: $(grep -E "^Ran" "$LOGS/$2")"; else grep -E "FAIL|Error|^Ran" "$LOGS/$2"; exit 1; fi
done
rm -rf "$LOGS" pc/brain/data; find pc -name __pycache__ -prune -exec rm -rf {} +
echo "Everything passed."
