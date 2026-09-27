# shellcheck shell=bash
# Sourced by every items/<nn>-<name>/run.sh.
#
# run.sh declares its checker invocations with
#   step [--mem GB] [--smoke|--smoke-only] [--cpu S] [--after STEP] NAME EXPECTED_EXIT CWD -- argv...
#   (EXPECTED_EXIT: an integer, or x = informational, not part of the verdict)
#   expect NAME 'fixed string that must appear in the step output'
# and ends with `finish`.
#
# LIST mode (REPL_MODE=list, used by lib/runner.py): the declarations are appended to $REPL_STEPFILE.
# Standalone (bash items/<item>/run.sh [-j N] [--smoke]): runs this item's steps through lib/runner.py.
#
# Variables available in run.sh: WS (workspace mirror = unpacked data + relocated sources), PY (python of the
# replication venv), NODE (node binary), ITEM (item dir name), ITEM_DIR, REPL_PKG.

set -u
ITEM_DIR="$(cd "$(dirname "${BASH_SOURCE[1]}")" && pwd)"
ITEM="$(basename "$ITEM_DIR")"
REPL_PKG="${REPL_PKG:-$(cd "$ITEM_DIR/../.." && pwd)}"
# shellcheck source=common.sh
source "$REPL_PKG/lib/common.sh"

_REPL_STANDALONE=0
if [ "${REPL_MODE:-}" != "list" ]; then
  _REPL_STANDALONE=1
  _REPL_ARGS=("$@")
  REPL_MODE=list
  mkdir -p "$REPL_OUT/$ITEM"
  REPL_STEPFILE="$REPL_OUT/$ITEM/_steps.tsv"
  : > "$REPL_STEPFILE"
fi

step() {
  local mem=1 flags=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --mem) mem=$2; shift 2 ;;
      --smoke) flags+=(smoke); shift ;;
      --smoke-only) flags+=(smoke_only); shift ;;
      --cpu) flags+=("cpu=$2"); shift 2 ;;
      --after) flags+=("after=$2"); shift 2 ;;
      *) break ;;
    esac
  done
  local name=$1 exp=$2 cwd=$3
  shift 3
  if [ "${1:-}" != "--" ]; then echo "step $name: missing -- before argv" >&2; exit 2; fi
  shift
  local q fl
  q=$(printf '%q ' "$@")
  fl=$(IFS=,; echo "${flags[*]:-}")
  printf 'STEP\t%s\t%s\t%s\t%s\t%s\t%s\n' "$name" "$exp" "$mem" "$fl" "$cwd" "$q" >> "$REPL_STEPFILE"
}

expect() {
  printf 'EXPECT\t%s\t%s\n' "$1" "$2" >> "$REPL_STEPFILE"
}

finish() {
  if [ "$_REPL_STANDALONE" = 1 ]; then
    local j=1 smoke=()
    set -- "${_REPL_ARGS[@]+"${_REPL_ARGS[@]}"}"
    while [ $# -gt 0 ]; do
      case "$1" in
        -j) j=$2; shift 2 ;;
        --smoke) smoke=(--smoke); shift ;;
        *) echo "usage: run.sh [-j N] [--smoke]" >&2; exit 2 ;;
      esac
    done
    exec "$PY_SYS" "$REPL_PKG/lib/runner.py" --pkg "$REPL_PKG" --ws "$WS" --out "$REPL_OUT" -j "$j" \
      --nice "${REPL_NICE:-0}" --items "$ITEM" "${smoke[@]+"${smoke[@]}"}" \
      --report "$REPL_OUT/$ITEM/runner_report.json"
  fi
}
