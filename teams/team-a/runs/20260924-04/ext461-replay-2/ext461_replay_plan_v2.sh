#!/bin/bash
# ext461-code APPROVED OFFLINE REPLAY PLAN for EXT461 -- v2 COPY for ext461-replay-2 (run 20260924-04).
# Changed ONLY as the brief orders: (1) external steps use ext461_guard_v2.py (killpg EPERM fix, OBJ-R1),
# (2) step 04 guard 14400 s (was 3600), (3) --jobs 2 (was 1). Preflight/postflight are the approved,
# unchanged ext461-code scripts (hash-checked by the worker before use).
# (Kleddamag/17-squares-certified-bound v1.0.0, commit a499e2c739ce7853fa04c8bcdc85caf1c2b01b37,
#  certificate sha256 0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec).
#
# Usage (bash, not zsh):
#   /bin/bash ext461_replay_plan.sh RUN_DIR print   # show every command, execute nothing
#   /bin/bash ext461_replay_plan.sh RUN_DIR setup   # fresh copy + own preflight (no EXT461 code runs)
#   /bin/bash ext461_replay_plan.sh RUN_DIR run     # external steps 02-08 (about 20-40 min; run in background)
#   /bin/bash ext461_replay_plan.sh RUN_DIR post    # own postflight + output hashes (no EXT461 code runs)
#   (optional 3rd argument: nosandbox -- see below; the default is the sandboxed run)
# RUN_DIR must be a NEW directory under $E/runs/ext461-replay/ (e.g. .../ext461-replay/r1; never reuse).
# Every external command runs through ext461_guard.py: fixed empty CWD, whitelisted environment,
# proxy tripwire, sandbox-exec denying outbound IP, process-group timeout.
set -euo pipefail
E=/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461
HERE=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260924-03/ext461-code
GUARD=/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260924-04/ext461-replay-2/ext461_guard_v2.py
OWNPY=/opt/homebrew/bin/python3
VPY=$E/.venv/bin/python
NODE_REAL=/opt/homebrew/Cellar/node/26.0.0/bin/node
JS_SRC=$E/exact_parent_side_scan.js
RESULT_SHA=b145b1ebbb2d3a0dccba62ee7b5ed64403bf0542ce5e8ee87113977df917faa4
JOBS=2   # v2: brief-ordered; four compute processes (2 Python pool workers + 2 node) while both engines run.
RUN=${1:?RUN_DIR}
PHASE=${2:?PHASE}
# Optional 3rd argument "nosandbox": ONLY if step 04 failed at start-up because of the sandbox itself
# (an "Operation not permitted" error before any checker output), rerun ALL phases in a NEW RUN_DIR with it.
NOSB=()
case "${3:-}" in "") ;; nosandbox) NOSB=(--no-sandbox);; *) echo "3rd argument must be empty or nosandbox"; exit 2;; esac
case "$RUN" in "$E"/runs/*) ;; *) echo "RUN_DIR must lie under $E/runs/"; exit 2;; esac
SRC=$RUN/src; CWD=$RUN/cwd; HOMED=$RUN/home; TMPD=$RUN/tmp; BIN=$RUN/bin; LOGS=$RUN/logs; OUT=$RUN/out
VOUT=$OUT/verify
DRY=0; [ "$PHASE" = print ] && DRY=1
x() { if [ $DRY = 1 ]; then printf '%q ' "$@"; echo; else "$@"; fi; }
G() { local name=$1 t=$2; shift 2
      x "$OWNPY" "$GUARD" --cwd "$CWD" --home "$HOMED" --tmp "$TMPD" --bin "$BIN" \
        --timeout "$t" --log "$LOGS/$name.log" ${NOSB[@]+"${NOSB[@]}"} -- "$@"; }

setup() {
  if [ $DRY = 0 ] && [ -e "$RUN" ]; then echo "RUN_DIR exists; choose a fresh one"; exit 2; fi
  x mkdir -p "$CWD" "$HOMED" "$TMPD" "$BIN" "$LOGS" "$OUT"
  x /bin/cp -Rp "$E/repo" "$SRC"
  x ln -s "$NODE_REAL" "$BIN/node"
  x "$OWNPY" "$HERE/ext461_preflight.py" --src "$SRC" --venv "$E/.venv" --source-js "$JS_SRC" \
      --bin "$BIN" --cwd "$CWD" --home "$HOMED" --tmp "$TMPD" --verify-out "$VOUT" --record "$LOGS/01-preflight.json"
}

run() {
  if [ $DRY = 0 ]; then
    grep -q '"status": "PREFLIGHT PASS"' "$LOGS/01-preflight.json"
    [ ! -e "$SRC/.cache" ]   # separate statements: set -e ignores non-final members of && lists
    [ ! -e "$VOUT" ]
  fi
  # 02: release integrity (external, stdlib, read-only).
  G 02-check_integrity 300 "$VPY" "$SRC/check_integrity.py"
  # 03: OFFLINE reconstruction of the secondary checker (MUST precede 04; never omit --source).
  G 03-prepare_secondary 300 "$VPY" "$SRC/prepare_secondary.py" --source "$JS_SRC"
  if [ $DRY = 0 ]; then
    [ "$(shasum -a 256 "$SRC/.cache/secondary_mixed_scan.js" | cut -d' ' -f1)" = "$RESULT_SHA" ]
    cmp "$SRC/.cache/secondary_mixed_scan.js" "$E/runs/ext461-code/secondary_mixed_scan.reconstructed.js"
  fi
  # 04: the complete two-engine replay (fresh output dir; never -O).
  G 04-verify 14400 "$VPY" "$SRC/verify.py" --jobs "$JOBS" --output "$VOUT"
  # 05-07: stdlib controls, retained upper packing, structural audit (writes beside itself, inside SRC copy).
  G 05-independent_controls 1800 "$VPY" "$SRC/independent_controls.py" "$SRC/global-certificate.json" --output "$OUT/controls.json"
  G 06-verify_upper 300 "$VPY" "$SRC/verify_upper.py" "$SRC/upper-packing-certificate.json"
  G 07-schema_audit 600 "$VPY" "$SRC/audits/audit_candidate_schema.py" "$SRC/global-certificate.json"
  x cmp "$SRC/audits/average4-global-schema-independent-audit.json" "$E/repo/audits/average4-global-schema-independent-audit.json"
  # 08: integrity again (detects any modification of checker files during the run).
  G 08-check_integrity_post 300 "$VPY" "$SRC/check_integrity.py"
}

post() {
  x "$OWNPY" "$HERE/ext461_postflight.py" --verify-out "$VOUT" --src "$SRC" --source-js "$JS_SRC" \
      --controls "$OUT/controls.json" --logs "$LOGS" --shipped "$E/repo/evidence/release-replay" \
      --record "$LOGS/09-postflight.json"
  if [ $DRY = 0 ]; then
    shasum -a 256 "$VOUT/RESULT.json" "$VOUT/python.json" "$VOUT/secondary/RESULT.json" "$OUT/controls.json" \
      > "$LOGS/10-output-hashes.txt"
    cat "$LOGS/10-output-hashes.txt"
  else
    echo "shasum -a 256 $VOUT/RESULT.json $VOUT/python.json $VOUT/secondary/RESULT.json $OUT/controls.json > $LOGS/10-output-hashes.txt"
  fi
}

case "$PHASE" in
  setup) setup;;
  run) run;;
  post) post;;
  print) echo '# setup'; setup; echo '# run'; run; echo '# post'; post;;
  *) echo "PHASE must be setup|run|post|print"; exit 2;;
esac
echo "PHASE $PHASE DONE"
