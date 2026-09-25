#!/usr/bin/env python3
"""reconcile46198: non-author reconciliation of replay46198 against the primary global gate.

Team A run 20260925-08, queue A-20260925-023 rev 1.  Standard library only;
all comparisons are exact integers / Fractions.  No re-sweep: this reads the
replay's JSONL records, the frozen primary outputs (git show a0672b0:...) and
the certificate.  It imports no producer or kernel code.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/reconcile46198/reconcile.py
Writes reconcile46198/reconcile.out.json and prints a one-line verdict per check.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from fractions import Fraction as Fr

ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-team-a'
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
PIN = 'a0672b0'
MP = 'research/master/global-geometry-20260925/'
RUN = os.path.join(ROOT, 'teams/team-a/runs/20260925-08')
REP = os.path.join(RUN, 'replay46198')
OUT = os.path.join(RUN, 'reconcile46198', 'reconcile.out.json')
CERT_SHA = '55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056'
KERN_SHA = '46da35473a7ca416e60ea60ac40dc6fb5af11f9192dfcb1a3bbdebd476a049df'
KERN_ADMITTED = 'research/master/progress-review-20260924/inputs/a/ext461-indep/indep_sweep.py'
NROWS_EXPECTED = 7853


def gshow(path):
    return subprocess.run([GIT, '-C', ROOT, 'show', PIN + ':' + path],
                          check=True, capture_output=True).stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


res = {}
fails = []


def verdict(name, ok, detail):
    res[name] = {'pass': bool(ok), 'detail': detail}
    if not ok:
        fails.append(name)
    print(('PASS ' if ok else 'FAIL ') + name + ' :: ' + json.dumps(detail)[:400])


# ---------------------------------------------------------------- 1. hashes
cert_local = open(os.path.join(REP, 'inputs/candidate_46198.json'), 'rb').read()
kern_local = open(os.path.join(REP, 'inputs/indep_sweep.py'), 'rb').read()
cert_blob = gshow(MP + 'candidate_46198.json')
kern_blob = gshow(KERN_ADMITTED)
meta = open(os.path.join(REP, 'out/run_meta.txt')).read()
h = {'cert_local': sha(cert_local), 'cert_blob_a0672b0': sha(cert_blob),
     'kernel_local': sha(kern_local), 'kernel_admitted_blob_a0672b0': sha(kern_blob),
     'cert_bytes_identical': cert_local == cert_blob,
     'kernel_bytes_identical': kern_local == kern_blob,
     'run_meta_cert_line': (CERT_SHA + '  inputs/candidate_46198.json') in meta,
     'run_meta_kernel_line': (KERN_SHA + '  inputs/indep_sweep.py') in meta}
gate_A = json.loads(gshow(MP + 'global_gate/range-0-3926.json'))
gate_B = json.loads(gshow(MP + 'global_gate/range-3926-7853.json'))
runj = json.loads(gshow(MP + 'global_gate/RUN.json'))
checks = json.loads(gshow(MP + 'GLOBAL_CANDIDATE_CHECKS.json'))
h['primary_gate_cert_sha'] = [gate_A['certificate_sha256'], gate_B['certificate_sha256'],
                              runj['certificate_sha256'], checks['certificate_sha256']]
h['checks_independent_kernel_sha256'] = checks.get('independent_kernel_sha256')

# ------------------------------------------------------------- read records
recs, malformed = [], []
for part in ('A', 'B'):
    with open(os.path.join(REP, 'out/full%s.jsonl' % part)) as fh:
        for ln, line in enumerate(fh, 1):
            try:
                r = json.loads(line)
                if not isinstance(r, dict) or type(r.get('row')) is not int:
                    raise ValueError('no int row')
                recs.append((part, ln, r))
            except Exception as e:  # noqa: BLE001
                malformed.append([part, ln, str(e)[:80]])
prefix_bad = [r['row'] for _, _, r in recs if r.get('sha256') != CERT_SHA[:16]]
h['row_records_sha_prefix'] = CERT_SHA[:16]
h['row_records_sha_prefix_mismatch'] = len(prefix_bad)
ok1 = (h['cert_local'] == CERT_SHA and h['cert_blob_a0672b0'] == CERT_SHA
       and h['kernel_local'] == KERN_SHA and h['kernel_admitted_blob_a0672b0'] == KERN_SHA
       and h['cert_bytes_identical'] and h['kernel_bytes_identical']
       and h['run_meta_cert_line'] and h['run_meta_kernel_line']
       and all(s == CERT_SHA for s in h['primary_gate_cert_sha'])
       and h['checks_independent_kernel_sha256'] == KERN_SHA and not prefix_bad and recs)
verdict('1_hashes', ok1, h)

# ----------------------------------------------------------- 2. invocation
sh = open(os.path.join(REP, 'run_replay.sh')).read()
ksrc = kern_local.decode()
inv = {
    'rm_before_run': 'rm -f out/fullA.jsonl out/fullB.jsonl' in sh
                     and sh.index('rm -f out/fullA.jsonl') < sh.index('--range 0 3927'),
    'cmd_A': '$PY $K $CERT --range 0 3927 --spot 0 --out out/fullA.jsonl' in sh,
    'cmd_B': '$PY $K $CERT --range 3927 7853 --spot 0 --out out/fullB.jsonl' in sh,
    # comment lines excluded: the script's own header says 'Never python -O.'
    'no_python_O': re.search(r'python3?\s+-O|\$PY\s+-O', '\n'.join(
        x for x in sh.splitlines() if not x.lstrip().startswith('#'))) is None,
    'python_O_only_in_comment': [x for x in sh.splitlines() if '-O' in x],
    'kernel_range_semantics_line': 'rows = list(range(*args.range))' in ksrc,
    'kernel_resume_path_exists': "with open(args.out) as fh:" in ksrc and 'if k in done:' in ksrc,
    'kernel_other_cache': any(s in ksrc for s in ('pickle', 'shelve', 'lru_cache')),
}
rowsA = list(range(0, 3927))
rowsB = list(range(3927, 7853))
inv['half_open_A'] = [rowsA[0], rowsA[-1], len(rowsA)]
inv['half_open_B'] = [rowsB[0], rowsB[-1], len(rowsB)]
inv['partition_exact'] = sorted(rowsA + rowsB) == list(range(NROWS_EXPECTED))
inv['primary_ranges'] = [gate_A['requested_range'], gate_B['requested_range']]
ok2 = (inv['rm_before_run'] and inv['cmd_A'] and inv['cmd_B'] and inv['no_python_O']
       and inv['kernel_range_semantics_line'] and not inv['kernel_other_cache']
       and inv['partition_exact'])
verdict('2_invocation', ok2, inv)

# ------------------------------------------------------------- 3. coverage
cert = json.loads(cert_local)
ncert = len(cert['entries'])
from collections import Counter
cnt = Counter(r['row'] for _, _, r in recs)
dups = sorted(k for k, v in cnt.items() if v > 1)
gaps = sorted(set(range(ncert)) - set(cnt))
extra = sorted(k for k in cnt if not 0 <= k < ncert)
partA = [r['row'] for p, _, r in recs if p == 'A']
partB = [r['row'] for p, _, r in recs if p == 'B']
cov = {'cert_entries': ncert, 'records': len(recs), 'distinct_rows': len(cnt),
       'duplicates': dups[:20], 'n_duplicates': len(dups), 'gaps': gaps[:20],
       'n_gaps': len(gaps), 'extra': extra[:20], 'malformed': malformed[:20],
       'n_malformed': len(malformed),
       'A_rows_in_order_0_3926': partA == rowsA, 'B_rows_in_order_3927_7852': partB == rowsB}
ok3 = (ncert == NROWS_EXPECTED and len(recs) == ncert and len(cnt) == ncert
       and not dups and not gaps and not extra and not malformed
       and cov['A_rows_in_order_0_3926'] and cov['B_rows_in_order_3927_7852'])
verdict('3_coverage', ok3, cov)

by = {r['row']: r for _, _, r in recs}

# ------------------------------------------------------ 4. per-row validity
bad4 = []
for k in range(ncert):
    r = by.get(k)
    if r is None:
        bad4.append([k, 'missing'])
        continue
    probs = []
    if r.get('argmin_verified') is not True:
        probs.append('argmin_verified')
    if r.get('witness_agree') is not True:
        probs.append('witness_agree')
    if r.get('containment_min_quadratic_positive') is not True:
        probs.append('containment')
    if r.get('witness_fail_locate') != 0:
        probs.append('witness_fail_locate')
    if r.get('witnesses') != 1:           # --spot 0: argmin witness only
        probs.append('witnesses=%r' % r.get('witnesses'))
    if type(r.get('min_units')) is not int:
        probs.append('min_units type')
    if not (isinstance(r.get('slabs_meeting_D'), int) and r['slabs_meeting_D'] > 0):
        probs.append('slabs_meeting_D')
    if probs:
        bad4.append([k, probs])
# cross-check the stdout logs (row, min, argmin_verified, witness_agree)
logmis = []
nlog = 0
for part in ('A', 'B'):
    for line in open(os.path.join(REP, 'out/full%s.log' % part)):
        f = line.split()
        if len(f) != 5:
            logmis.append([part, line.strip()[:60]])
            continue
        nlog += 1
        k, m = int(f[0]), int(f[1])
        r = by.get(k)
        if r is None or r['min_units'] != m or f[2] != 'True' or f[3] != 'True':
            logmis.append([part, k])
logtxt = open(os.path.join(REP, 'out/fullA.log')).read() + open(os.path.join(REP, 'out/fullB.log')).read()
v4 = {'rows_with_problem': bad4[:20], 'n_rows_with_problem': len(bad4),
      'log_lines': nlog, 'log_mismatch': logmis[:20], 'n_log_mismatch': len(logmis),
      'FAIL_or_Traceback_in_logs': ('FAIL' in logtxt) or ('Traceback' in logtxt),
      'max_argmin_dist_to_domain_edge_approx_is_float_info_only': True}
ok4 = not bad4 and not logmis and nlog == ncert and not v4['FAIL_or_Traceback_in_logs']
verdict('4_per_row_validity', ok4, v4)

# ----------------------------------------------------- 5. exact agreement
prim = {}
pdup = []
for g in (gate_A, gate_B):
    for r in g['rows']:
        if r['row'] in prim:
            pdup.append(r['row'])
        prim[r['row']] = r['minimum_units']
mism = []
for k in range(ncert):
    a = by.get(k, {}).get('min_units')
    b = prim.get(k)
    if type(a) is not int or type(b) is not int or a != b:
        mism.append([k, a, b])
# primary own consistency: histogram and minimum equal the row list
def hist_of(g):
    return dict(Counter(str(r['minimum_units']) for r in g['rows']))
pcons = {
    'primary_rows': len(prim), 'primary_dup': pdup,
    'primary_rows_exact_0_7852': sorted(prim) == list(range(NROWS_EXPECTED)),
    'A_hist_consistent': hist_of(gate_A) == gate_A['histogram'],
    'B_hist_consistent': hist_of(gate_B) == gate_B['histogram'],
    'A_min_consistent': min(r['minimum_units'] for r in gate_A['rows']) == gate_A['minimum_units'],
    'B_min_consistent': min(r['minimum_units'] for r in gate_B['rows']) == gate_B['minimum_units'],
    'status': [gate_A['status'], gate_B['status']], 'complete': [gate_A['complete'], gate_B['complete']],
    'escape_rows': [gate_A['escape_rows'], gate_B['escape_rows']],
    'range_eq_requested': [gate_A['range'] == gate_A['requested_range'], gate_B['range'] == gate_B['requested_range']],
    'parent_side': [gate_A['parent_side'], gate_B['parent_side']],
    'run_exit_codes': [x['exit_code'] for x in runj['runs']], 'run_timeouts': [x['timeout'] for x in runj['runs']],
    'selected_rows_in_checks_agree': [[s['row'], s['min_units'] == prim[s['row']] == by[s['row']]['min_units']]
                                      for s in checks.get('independent_selected_rows', [])],
}
v5 = {'mismatches': mism[:50], 'n_mismatches': len(mism), 'rows_compared': ncert, 'primary': pcons}
ok5 = (not mism and not pdup and pcons['primary_rows_exact_0_7852']
       and pcons['A_hist_consistent'] and pcons['B_hist_consistent']
       and pcons['A_min_consistent'] and pcons['B_min_consistent']
       and pcons['status'] == ['PASS_EXACT_MOVABLE_SUPPORT_SCAN'] * 2 and pcons['complete'] == [True, True]
       and pcons['escape_rows'] == [[], []] and all(pcons['range_eq_requested'])
       and pcons['parent_side'] == [cert['A']] * 2 and pcons['run_exit_codes'] == [0, 0]
       and pcons['run_timeouts'] == [False, False]
       and all(x[1] for x in pcons['selected_rows_in_checks_agree']))
verdict('5_exact_agreement', ok5, v5)

# ------------------------------------------------------------- 6. threshold
Gam = cert['minimum_units']
M = cert['budget_units']
vals = [by[k]['min_units'] for k in range(ncert)]
gmin = min(vals)
argrows = [k for k in range(ncert) if vals[k] == gmin]
below = [k for k in range(ncert) if vals[k] < Gam]
L, A, bnd = Fr(cert['L']), Fr(cert['A']), Fr(cert['bound'])
old = Fr(461300, 99853)
v6 = {'certificate_minimum_units': Gam, 'budget_units': M, 'cert_budget_eq_primary': M == gate_A['budget_units'] == gate_B['budget_units'],
      'rows_below_certificate_minimum': below[:20], 'n_below': len(below),
      '17*Gamma_cert - M': 17 * Gam - M,
      'global_min_replay': gmin, 'global_min_rows': argrows,
      '17*global_min - M': 17 * gmin - M,
      'second_smallest_distinct': sorted(set(vals))[1],
      'checks_minimum_units': checks['minimum_units'], 'checks_surplus': checks['counting_surplus_units'],
      'L': str(L), 'A': str(A), 'bound': str(bnd), 'L_over_A_eq_bound': L / A == bnd,
      'bound_eq_23099/5000': bnd == Fr(23099, 5000),
      'gain_over_EXT461': str(bnd - old), 'gain_positive': bnd > old}
ok6 = (not below and 17 * Gam > M and gmin == 1000020517 and 17 * gmin - M == 1921433
       and v6['cert_budget_eq_primary'] and checks['minimum_units'] == gmin
       and checks['counting_surplus_units'] == 1921433 and v6['L_over_A_eq_bound']
       and v6['bound_eq_23099/5000'] and v6['gain_positive'])
verdict('6_threshold', ok6, v6)

# --------------------------------------------------- 7. termination and cost
prog = open(os.path.join(REP, 'out/progress.log')).read()
samples = re.findall(r'elapsed=(\d+)s cpu_total=(\d+)s rowsA=\s*(\d+) rowsB=\s*(\d+)', prog)
endm = re.search(r'end (\S+) exitA=(\d+) exitB=(\d+) elapsed=(\d+)s cpu_total=(\d+)s rowsA=\s*(\d+) rowsB=\s*(\d+)', meta)
v7 = {'CAP_REACHED_in_meta': 'CAP REACHED' in meta, 'CAP_REACHED_in_progress': 'CAP REACHED' in prog,
      'end_line': endm.group(0) if endm else None,
      'exitA': int(endm.group(2)) if endm else None, 'exitB': int(endm.group(3)) if endm else None,
      'elapsed_s': int(endm.group(4)) if endm else None, 'cpu_total_s_sampled': int(endm.group(5)) if endm else None,
      'rows_meta': [int(endm.group(6)), int(endm.group(7))] if endm else None,
      'progress_samples': len(samples),
      'progress_max_cpu_s': max(int(s[1]) for s in samples) if samples else None,
      'progress_max_elapsed_s': max(int(s[0]) for s in samples) if samples else None,
      'progress_monotone': all(int(samples[i][1]) <= int(samples[i + 1][1]) and int(samples[i][0]) < int(samples[i + 1][0])
                               for i in range(len(samples) - 1)),
      'sum_row_seconds_kernel_reported': round(sum(by[k]['seconds'] for k in range(ncert)), 1),
      'cap_cpu_s': 6000, 'cap_wall_s': 7200}
ok7 = (endm is not None and not v7['CAP_REACHED_in_meta'] and not v7['CAP_REACHED_in_progress']
       and v7['exitA'] == 0 and v7['exitB'] == 0 and v7['rows_meta'] == [3927, 3926]
       and v7['elapsed_s'] < 7200 and v7['cpu_total_s_sampled'] + 2 * 20 < 6000
       and v7['progress_monotone'])
verdict('7_termination_cost', ok7, v7)

res['overall'] = 'ALL_PASS' if not fails else 'FAIL:' + ','.join(fails)
json.dump(res, open(OUT, 'w'), indent=1, sort_keys=True)
print('OVERALL', res['overall'])
sys.exit(0 if not fails else 1)
