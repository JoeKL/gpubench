#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# publish.sh: import gpubench records into the feed, check it, commit and push.
#
#   dashboard/publish.sh [--api API] [--note TEXT] [--source URL] [--no-push] LIST_OR_RECORD...
#
# Each argument is a record directory, or a list file written by tools/bench.sh
# (records/last-bench.txt: "<label> <record dir>" per line, relative to the
# list's folder; the label gl-native
# or gl-zink names the GL path). The site reads the feed from this branch on
# GitHub, so a push publishes the data without a Pages deploy. --api names the
# API of the record directories that follow it when their meta.json does not.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
NOTE=(); SOURCE=(); PUSH=1; RECS=(); API=""
add() { # record [api]
  [ -f "$1/meta.json" ] && [ -f "$1/results.jsonl" ] || { echo "publish.sh: $1 is not a record" >&2; exit 2; }
  RECS+=("$1|${2:-}")
}
while [ $# -gt 0 ]; do
  case "$1" in
    --note) NOTE=(--note "$2"); shift 2;;
    --source) SOURCE=(--source "$2"); shift 2;;
    --no-push) PUSH=0; shift;;
    --api) API=$2; shift 2;;
    -h|--help) sed -n '3,10p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *)
      if [ -d "$1" ]; then add "$1" "$API"
      elif [ -f "$1" ]; then
        base=$(cd "$(dirname "$1")" && pwd)
        while read -r label rec; do
          [ -n "$rec" ] || continue
          case "$rec" in /*) ;; *) rec="$base/$rec";; esac
          case "$label" in gl-native|gl-zink) add "$rec" "$label";; *) add "$rec";; esac
        done < "$1"
      else echo "publish.sh: no such record or list $1" >&2; exit 2
      fi
      shift;;
  esac
done
[ ${#RECS[@]} -gt 0 ] || { echo "publish.sh: nothing to import" >&2; exit 2; }
ids=()
for item in "${RECS[@]}"; do
  rec=${item%|*}; api=${item#*|}
  out=$(python3 "$HERE/import-record.py" "$rec" ${api:+--api "$api"} ${NOTE[@]+"${NOTE[@]}"} ${SOURCE[@]+"${SOURCE[@]}"})
  echo "$out"; ids+=("$(echo "$out" | sed "s/: [0-9]* rows$//")")
done
node --test "$HERE/comparison.test.mjs" >/dev/null
git -C "$HERE" add site/data/benchmarks.json
if git -C "$HERE" diff --cached --quiet; then echo "feed unchanged"; exit 0; fi
git -C "$HERE" commit -q -s -m "dashboard: add $(IFS=,; echo "${ids[*]}" | sed 's/,/, /g')"
git -C "$HERE" log -1 --oneline
[ "$PUSH" = 1 ] && git -C "$HERE" push -q origin HEAD:gpu-dashboard && echo "pushed; live after GitHub's cache refresh"
