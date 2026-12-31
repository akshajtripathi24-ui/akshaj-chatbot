#!/bin/bash
# The full bug check: bash tools/check.sh <python>
# Each test gets its own copy of the app, and three run at the same time. The one that times answers, and the ones with a real browser, come after them.
cd "$(dirname "$0")/.."
PY="$(command -v "${1:-python3}")"; ROOT="$PWD"; LOGS="$(mktemp -d)"; export PY ROOT LOGS

one() {                                                          # one <name>: runs it, says how it went, and keeps the log if it failed
  local start=$SECONDS ok=0 log="$LOGS/$1.log"
  case "$1" in
    npm) npm test > "$log" 2>&1 || ok=1 ;;
    website | chatpage | pages | pc | browsers) node "tests/browser/$1.mjs" "$PY" $([ "$1" = browsers ] && echo pc chromium) > "$log" 2>&1 || ok=1 ;;
    *) mkdir "$LOGS/$1" && cp -r pc "$LOGS/$1/pc" && (cd "$LOGS/$1" && "$PY" -W ignore -X utf8 "pc/tests/$1.py") > "$log" 2>&1 || ok=1; rm -rf "${LOGS:?}/$1" ;;
  esac
  local said; said="$(grep -E "^Ran |^# pass|passed, " "$log" | tail -1)"
  [ -n "$said" ] || ok=1                                         # (a test that says nothing didn't run)
  if [ $ok = 0 ]; then echo "ok   $1: $said ($((SECONDS - start)) s)"; else echo "FAIL $1"; grep -E "^not ok|FAIL|Error|^Ran|, in test" "$log" | cut -c1-400 | head -30; touch "$LOGS/failed"; fi
}
export -f one
rm -rf pc/brain/data; find pc -name __pycache__ -prune -exec rm -rf {} +
FIRST="test_video $(command -v kicad-cli > /dev/null && echo make_board) test_features test_makers test_assistant test_pictures test_platform npm website"        # (the slow ones start first)
for f in pc/tests/test_*.py; do n="$(basename "$f" .py)"; case " $FIRST test_everyday " in *" $n "*) ;; *) FIRST="$FIRST $n" ;; esac; done
printf '%s\n' $FIRST | xargs -P 3 -I{} bash -c 'one {}'
one test_everyday
one chatpage; one pages; one browsers; one pc                                            # (they share the pretend AI's address)
rm -rf pc/brain/data; find pc -name __pycache__ -prune -exec rm -rf {} +
if [ -e "$LOGS/failed" ]; then echo "Something failed. Logs: $LOGS"; exit 1; fi
rm -rf "$LOGS"; echo "Everything passed."
