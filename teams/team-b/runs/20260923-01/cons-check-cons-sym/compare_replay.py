"""Compare a short replay log with the recorded per-start log (fields except timing).
python compare_replay.py REPLAY_results.jsonl RECORDED_results.jsonl.gz"""
import gzip, json, sys
op = gzip.open if sys.argv[1].endswith(".gz") else open
rep = [json.loads(l) for l in op(sys.argv[1], "rt", encoding="utf-8") if l.strip()]
orig = []
with gzip.open(sys.argv[2], 'rt', encoding='utf-8') as f:
    for l in f:
        if len(orig) >= len(rep):
            break
        orig.append(json.loads(l))
def strip(r):
    r = dict(r)
    for k in ('ms',):
        r.pop(k, None)
    if isinstance(r.get('deep'), dict):
        r['deep'] = {k: v for k, v in r['deep'].items() if k != 'ms'}
    return r
n = len(rep)
same = sum(1 for a, b in zip(rep, orig) if strip(a) == strip(b))
first_diff = next((i for i, (a, b) in enumerate(zip(rep, orig)) if strip(a) != strip(b)), None)
out = {'replay_records': n, 'identical_except_ms': same, 'first_diff_index': first_diff,
       'last_replay_rec_is_partial_episode_possible': True,
       'min_Lf_replay': min(r['Lf'] for r in rep), 'min_Lf_recorded_prefix': min(r['Lf'] for r in orig)}
if first_diff is not None:
    out['diff_replay'] = strip(rep[first_diff]); out['diff_recorded'] = strip(orig[first_diff])
print(json.dumps(out, indent=1))
