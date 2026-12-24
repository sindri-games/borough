#!/usr/bin/env bash
# Plays every tests/play/*.steps file headless against the pinned engine.
#   tests/play.sh [path/to/sindri] [shots dir]
# A steps file is play steps separated by whitespace; `#` starts a comment.
# A `# size: 390x844` line plays it at that size instead of 1280x720.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
sindri="${1:-sindri}"
shots="${2:-$here/target/shots}"
mkdir -p "$shots"

play() {
  local file="$1" name size steps
  name="$(basename "$file" .steps)"
  size="$(sed -n 's/^# size: //p' "$file")"
  steps="$(sed 's/#.*//' "$file" | tr '\n' ' ')"
  if "$sindri" play run "$here" --steps "$steps" --size "${size:-1280x720}" \
       --shots "$shots/$name" --format json >"$shots/$name.json"; then
    echo "pass $name"
    return 0
  fi
  echo "FAIL $name"
  python3 - "$shots/$name.json" <<'PY' || cat "$shots/$name.json"
import json, sys
report = json.load(open(sys.argv[1]))
for e in report.get("expectations", []):
    if not e["passed"]:
        print(f"  frame {e['frame']}: {e['step']} (was {e['actual']})")
for kind in ("failures", "problems"):
    for e in report.get(kind, [])[:5]:
        print(f"  {kind} frame {e['frame']}: {e['message']}")
if report.get("stopped"):
    print(f"  stopped: {report['stopped']}")
PY
  return 1
}
export -f play
export here sindri shots
# Two at a time: each run is its own process with its own save.
printf '%s\0' "$here"/tests/play/*.steps | xargs -0 -P 2 -I{} bash -c 'play "$1"' _ {}
