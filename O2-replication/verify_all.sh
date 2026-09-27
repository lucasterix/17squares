#!/usr/bin/env bash
# O2-replication: unpack the data, overlay and relocate the checker sources, build all checkers, run every checker
# invocation (with a parallelism parameter) and write REPLICATION_RESULT.json (or SMOKE_RESULT.json with --smoke).
#
# Usage: bash verify_all.sh [-j N] [--smoke] [--items 01,04,...] [--nice N] [--mem-gb M]
#                           [--data FILE] [--skip-unpack] [--skip-build] [--no-verify-data] [--dry-run]
#                           [--filter REGEX]
#   -j N            parallel checker processes (default: number of cores)
#   --smoke         only the small smoke subset (a few CPU-minutes) instead of the full replication
#   --items LIST    comma list of item numbers or dir names (default: all)
#   --nice N        run every checker under nice -n N (default 0)
#   --mem-gb M      memory budget for concurrently running checkers (default 75 % of RAM)
#   --data FILE     data tarball (default data/replication_data.tar.gz)
#   --filter REGEX  only steps whose "<item>/<step>" matches REGEX (e.g. to repeat one step)
# Exit code 0 iff every selected item behaved exactly as expected.
set -uo pipefail
cd "$(dirname "$0")"
source lib/common.sh

ncores() { if command -v nproc >/dev/null 2>&1; then nproc; else sysctl -n hw.ncpu 2>/dev/null || echo 2; fi; }
J=$(ncores); SMOKE=(); ITEMS=""; NICE=0; MEM=0; DATA=data/replication_data.tar.gz
SKIP_UNPACK=0; SKIP_BUILD=0; VERIFY_DATA=1; DRY=(); FILTER=""
while [ $# -gt 0 ]; do
  case "$1" in
    -j) J=$2; shift 2 ;;
    --smoke) SMOKE=(--smoke); shift ;;
    --items) ITEMS=$2; shift 2 ;;
    --nice) NICE=$2; shift 2 ;;
    --mem-gb) MEM=$2; shift 2 ;;
    --data) DATA=$2; shift 2 ;;
    --skip-unpack) SKIP_UNPACK=1; shift ;;
    --skip-build) SKIP_BUILD=1; shift ;;
    --no-verify-data) VERIFY_DATA=0; shift ;;
    --dry-run) DRY=(--dry-run); shift ;;
    --filter) FILTER=$2; shift 2 ;;
    -h|--help) sed -n 2,17p "$0"; exit 0 ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
done
case "$WS" in *" "*) echo "ERROR: work path contains spaces: $WS (set REPL_WORK to a path without spaces)" >&2; exit 2 ;; esac
[ -x "$PY" ] || { echo "ERROR: $PY missing - run: bash setup.sh" >&2; exit 2; }
mkdir -p "$REPL_WORK" "$WS" "$REPL_OUT"
LOG="$REPL_OUT/verify_all.log"
exec > >(tee -a "$LOG") 2>&1
echo "== O2-replication verify_all $(date '+%Y-%m-%d %H:%M:%S %z')  jobs=$J nice=$NICE smoke=${#SMOKE[@]} items=${ITEMS:-all}"
echo "   WS=$WS  PY=$PY  NODE=${NODE:-none}  CXX=$CXX  CARGO=${CARGO:-none}"

# ---- item selection (dir names)
ALL_ITEMS=$(cd items && ls -d [0-9][0-9]-* | tr '\n' ' ')
SEL=""
if [ -z "$ITEMS" ]; then SEL=$ALL_ITEMS; else
  for w in ${ITEMS//,/ }; do
    m=""; for d in $ALL_ITEMS; do case "$d" in "$w"|"$(printf %02d "${w#0}")"-*|"$w"-*) m="$m $d" ;; esac; done
    [ -n "$m" ] || { echo "unknown item $w (known: $ALL_ITEMS)" >&2; exit 2; }
    SEL="$SEL $m"
  done
fi
SEL=$(echo $SEL | tr ' ' '\n' | awk '!s[$0]++' | tr '\n' ' ')
echo "   items: $SEL"

# ---- 1. data
DATA_SHA=""
if [ "$SKIP_UNPACK" = 0 ]; then
  [ -f "$DATA" ] || { echo "ERROR: data tarball $DATA not found (release asset, see README.md)" >&2; exit 2; }
  echo "== [1/5] data: checking SHA-256 of $DATA"
  DATA_SHA=$("$PY_SYS" -c "import hashlib,sys;h=hashlib.sha256();f=open(sys.argv[1],'rb')
for b in iter(lambda:f.read(1<<24),b''): h.update(b)
print(h.hexdigest())" "$DATA")
  WANT=$(awk '{print $1}' data/replication_data.tar.gz.sha256 2>/dev/null || true)
  if [ -n "$WANT" ] && [ "$DATA_SHA" != "$WANT" ]; then
    echo "ERROR: tarball SHA-256 $DATA_SHA != expected $WANT" >&2; exit 2
  fi
  echo "   sha256 $DATA_SHA ok"
  if [ -f "$WS/.unpacked_$DATA_SHA" ]; then
    echo "   already unpacked into $WS"
  else
    echo "   unpacking into $WS ..."
    tar -xzf "$DATA" -C "$WS" || { echo "ERROR: unpacking failed" >&2; exit 2; }
    if [ "$VERIFY_DATA" = 1 ]; then
      echo "   verifying the SHA-256 of every unpacked file (data/DATA_FILES.sha256)"
      "$PY_SYS" - "$WS" data/DATA_FILES.sha256 <<'EOF' || { echo "ERROR: data verification failed" >&2; exit 2; }
import hashlib, os, sys
ws, lst = sys.argv[1], sys.argv[2]
bad = n = 0
for line in open(lst):
    if not line.strip() or line.startswith("#"):
        continue
    h, p = line.rstrip("\n").split("  ", 1)
    fp = os.path.join(ws, p)
    try:
        d = hashlib.sha256()
        with open(fp, "rb") as f:
            for b in iter(lambda: f.read(1 << 24), b""):
                d.update(b)
        ok = d.hexdigest() == h
    except OSError:
        ok = False
    n += 1
    if not ok:
        bad += 1
        print("   MISMATCH/MISSING", p)
print("   %d files checked, %d bad" % (n, bad))
sys.exit(1 if bad else 0)
EOF
    fi
    touch "$WS/.unpacked_$DATA_SHA"
  fi
else
  echo "== [1/5] data: skipped (--skip-unpack)"
fi

# ---- 2. overlay + relocate the checker sources
echo "== [2/5] overlay + relocate checker sources into $WS"
SELC=$(echo $SEL | tr ' ' ',')
"$PY_SYS" lib/relocate.py --pkg "$REPL_PKG" --ws "$WS" --items "$SELC" --node "${NODE:-}" --python "$PY" || exit 2

# ---- 3. build
BUILDS="$REPL_OUT/builds.json"; echo "{}" > "$BUILDS"
FAILED_BUILDS=""
if [ "$SKIP_BUILD" = 0 ]; then
  echo "== [3/5] build"
  for it in $SEL; do
    mkdir -p "$REPL_OUT/$it"
    blog="$REPL_OUT/$it/build.log"
    t0=$(date +%s)
    "$PY_SYS" - "$REPL_PKG/items/$it/build.sh" "$blog" "$BUILDS" "$it" <<'EOF'
import json, os, subprocess, sys, time
script, log, builds, item = sys.argv[1:5]
t0 = time.time()
with open(log, "w") as fh:
    p = subprocess.Popen(["bash", script], stdout=fh, stderr=subprocess.STDOUT)
    _, st, ru = os.wait4(p.pid, 0)
rc = os.waitstatus_to_exitcode(st)
b = json.load(open(builds))
b[item] = dict(exit=rc, cpu_s=round(ru.ru_utime + ru.ru_stime, 1), wall_s=round(time.time() - t0, 1),
               log=os.path.relpath(log, os.path.dirname(builds)))
json.dump(b, open(builds, "w"), indent=1)
print("   build %-22s exit %d  (cpu %.1fs, wall %.0fs)" % (item, rc, b[item]["cpu_s"], b[item]["wall_s"]))
sys.exit(rc)
EOF
    [ $? = 0 ] || FAILED_BUILDS="$FAILED_BUILDS,$it"
  done
else
  echo "== [3/5] build: skipped (--skip-build)"
fi

# ---- 4. run
echo "== [4/5] run checkers (jobs $J)"
REPORT="$REPL_OUT/runner_report${SMOKE:+_smoke}.json"
"$PY_SYS" lib/runner.py --pkg "$REPL_PKG" --ws "$WS" --out "$REPL_OUT" -j "$J" --nice "$NICE" --mem-gb "$MEM" \
  --items "$SELC" --skip-items "${FAILED_BUILDS#,}" --report "$REPORT" --filter "$FILTER" \
  "${SMOKE[@]+"${SMOKE[@]}"}" "${DRY[@]+"${DRY[@]}"}"
[ ${#DRY[@]} -gt 0 ] && exit 0

# ---- 5. result JSON
echo "== [5/5] result"
if [ ${#SMOKE[@]} -gt 0 ]; then RES=SMOKE_RESULT.json; else RES=REPLICATION_RESULT.json; fi
"$PY" lib/finalize.py --pkg "$REPL_PKG" --out "$REPL_OUT" --runner-report "$REPORT" --builds "$BUILDS" \
  --result "$REPL_OUT/$RES" --data-sha256 "$DATA_SHA" --jobs "$J" "${SMOKE[@]+"${SMOKE[@]}"}"
rc=$?
echo "== done: $REPL_OUT/$RES  (logs in $REPL_OUT/<item>/)"
exit $rc
