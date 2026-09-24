"""cons-check-cons-pt: compare a prefix replay (run in cons-check-cons-pt/replay/ with byte-identical copies
of the pinned runner files) with the producer's original campaign logs.

usage (from cons-check-cons-pt/replay): python ../compare_replay_v1.py ORIG_PROC_DIR REPLAY_DIR SWEEPS
"""
import json
import sys

U_F = 4.6755300936045509516
orig_dir, rep_dir, n = sys.argv[1], sys.argv[2], int(sys.argv[3])


def load(p):
    with open(p, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]


def canon(r, drop=()):
    r = dict(r)
    for k in drop:
        r.pop(k, None)
    return json.dumps(r, sort_keys=True)


orig = [r for r in load(orig_dir + '/polish.jsonl') if r['sweep'] < n]
rep = load(rep_dir + '/polish.jsonl')
same_pol = len(orig) == len(rep) and all(canon(a) == canon(b) for a, b in zip(orig, rep))
to = {r['sweep']: canon(r, ('wall_s',)) for r in load(orig_dir + '/trace.jsonl')}
tr = load(rep_dir + '/trace.jsonl')
same_tr = all(to.get(r['sweep']) == canon(r, ('wall_s',)) for r in tr)
ul = [r for r in rep if abs(r['L_out'] - U_F) <= 1e-9]
print(json.dumps({'orig': orig_dir, 'replay': rep_dir, 'sweeps': n, 'polishes_orig_prefix': len(orig), 'polishes_replay': len(rep),
                  'polish_records_identical': same_pol, 'trace_lines': len(tr), 'trace_identical_excl_wall_s': same_tr,
                  'replay_U_level_polishes': len(ul), 'replay_first_U_level_sweep': min((r['sweep'] for r in ul), default=None),
                  'replay_below_Ufloat': sum(1 for r in rep if r['L_out'] < U_F)}))
