#!/usr/bin/env bash
# SMOKE TEST (about 2 CPU-minutes, 2 cores; after setup.sh, before the production run).  env: PY (default ./venv/bin/python)
#
# Part A (required): two valley cells at level 1 with a small node cap, then the full check on them.
#   cells 42:33 and 45:28 (largest FLOAT margins of the valley, 0.0063074 / 0.0063070), --max-level 1 --l1-cap 2000.
#   Expected: both CLOSED at L1 (Mac reference, Apple M5 under load: 42:33 1411 nodes, 45:28 1233 nodes, 14-17 CPU-s each;
#   other platforms may differ slightly in node counts, never in the verdict); far checker --partial exit 0 on both cells;
#   nc_far2.py: NC1, NC2, NC3m, NC4, NC5, NC7 rejected, NC6 accepted (informational) -> EXIT 0; nc_bf skipped (no L3 roots).
# Part B (composition self-test, a cell outside the valley, 39:37 = theta [49,50], gamma [47,48]) with tiny caps
#   (L1 60, L2 40) so that all three levels and the certificate merge are exercised:
#   Expected: L1 capped (61 nodes); halves h_078_074, h_078_075, h_079_075 close at L2, h_079_074 is capped (41 nodes) and
#   its 4 quarter cells close at L3 (96 nodes = 32 orthant roots each); cell CLOSED at L3; the merged 1-degree certificate
#   passes the unchanged far checker (615 tree entries, 308 node certificates, exit 0); the local checker passes the 4 raw
#   quarter files (exit 0); nc_far2 EXIT 0; nc_bf: NC2-NC8 rejected, NC9 informational; its fixed-target NC1 (4.6790) is not a
#   false statement on this quarter (H_L3 > 4.6790 there) and is replaced by NC1q (target min H_L3 + 5e-4: rejected).
# Last line: "SMOKE TEST PASSED" (exit 0) or "SMOKE TEST FAILED: ..." (exit 1).
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PY:-$ROOT/venv/bin/python}"
S="$ROOT/smoke"
rm -rf "$S"; mkdir -p "$S"
cd "$ROOT"
t0=$(date +%s)
echo "=== Part A: valley cells 42:33 and 45:28, level 1, node cap 2000"
printf '42:33\n45:28\n' > "$S/cells_A.txt"
"$PY" -B code/o1run.py start --work "$S/A" --cells "$S/cells_A.txt" -j 2 --max-level 1 --l1-cap 2000
"$PY" -B code/o1run.py status --work "$S/A"
"$PY" -B code/o1check.py --work "$S/A" -j 2 --nc-lines 2 --full no; rcA=$?
echo "=== Part B: composition self-test, cell 39:37, caps L1 60 / L2 40 / L3 3000"
printf '39:37\n' > "$S/cells_B.txt"
"$PY" -B code/o1run.py start --work "$S/B" --cells "$S/cells_B.txt" -j 2 --l1-cap 60 --l2-cap 40 --quiet
"$PY" -B code/o1run.py status --work "$S/B"
"$PY" -B code/o1check.py --work "$S/B" -j 2 --nc-lines 1 --full no; rcB=$?
echo "=== summary (wall $(( $(date +%s) - t0 )) s)"
"$PY" -B - "$S" "$rcA" "$rcB" <<'EOF'
import json, sys
S, rcA, rcB = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bad = []
def get(p):
    return json.load(open('%s/%s/results/RESULT.json' % (S, p)))
A, B = get('A'), get('B')
for tag, r, rc in (('A', A, rcA), ('B', B, rcB)):
    c = r['cells']
    print('Part %s: check exit %d | %s | closed per level %s | primary nodes %d, CPU %.1f s | far exit codes %s | local exit codes %s'
          % (tag, rc, r['verdict'], c['closed_per_level'], r['nodes']['total_primary'], r['cpu']['primary_cpu_h'] * 3600,
             r['checker']['far_partial']['exit_codes'], r['checker']['local_partial']['exit_codes'] or '-'))
    for name, v in r['negative_controls'].items():
        if 'skipped' in v:
            print('   %s: skipped (%s)' % (name, v['skipped']))
            continue
        res = v.get('result') or {}
        def lab(k, w):
            if k == 'original':
                return 'accepted (as it must)' if w.get('rc') == 0 else 'REJECTED'
            if w.get('rc') not in (0, None):
                return 'rejected'
            if w.get('informational'):
                return 'accepted (informational)'
            if k.startswith('NC1') and name == 'nc_bf' and not v.get('nc1_fixed_target_valid'):
                return 'accepted (n/a here, see NC1q)'
            return 'ACCEPTED (misbehaves)'
        print('   %s: exit %s -> %s' % (name, v.get('rc'), ', '.join('%s %s' % (k.split('_')[0], lab(k, w))
              for k, w in res.items() if isinstance(w, dict) and 'rc' in w)))
        if 'NC1q' in v:
            print('   nc_bf NC1q (target %.6f): %s%s' % (v['NC1q']['target'], 'rejected' if v['NC1q']['ok'] else 'ACCEPTED',
                  '' if v.get('nc1_fixed_target_valid') else ' (fixed NC1 not applicable here: FLOAT min H_L3 %.6f)' % v['float_min_H_on_quarter']))
    if rc != 0:
        bad.append('check %s exit %d' % (tag, rc))
if A['cells']['closed_per_level'] != {'1': 2, '2': 0, '3': 0}:
    bad.append('A: expected both cells closed at L1, got %s (OPEN: %s)' % (A['cells']['closed_per_level'], A['cells']['open']))
if A['negative_controls']['nc_far2'].get('rc') != 0:
    bad.append('A: nc_far2 misbehaves')
if B['cells']['closed_per_level'] != {'1': 0, '2': 0, '3': 1}:
    bad.append('B: expected the cell closed at L3 (mixed L2/L3), got %s' % B['cells']['closed_per_level'])
if not (B['negative_controls']['nc_far2'].get('rc') == 0 and B['negative_controls']['nc_bf'].get('ok')):
    bad.append('B: negative controls misbehave')
if B['checker']['local_partial']['exit_codes'] and max(B['checker']['local_partial']['exit_codes'].values()) != 0:
    bad.append('B: local checker rejected')
print('SMOKE TEST PASSED' if not bad else 'SMOKE TEST FAILED: ' + '; '.join(bad))
sys.exit(0 if not bad else 1)
EOF
