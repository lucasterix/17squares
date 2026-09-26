"""18:05 restart re-prioritisation (only tasks with prio > 10, none of them done or running)."""
import os, json
Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'queue', 'tasks.jsonl')
L = [json.loads(l) for l in open(Q) if l.strip()]
out = []
for t in L:
    p = t.get('prio', 50)
    if p <= 10:
        out.append(t); continue
    k, v, Lt, pr = t.get('kind'), t.get('variant'), t.get('Ltag'), t.get('profile')
    if k == 'py' and t.get('id') == 'tables_Um1e-4_k64': t['prio'] = 11
    elif k == 'est' and Lt == 'Um1e-4' and v == 'd': t['prio'] = 13
    elif k == 'est' and Lt == 'Um1e-4' and v in ('b', 'c', 'e'):
        t['prio'] = 14; t['R'] = 2
    elif k == 'est' and Lt == 'Um1e-4' and v == 'comb': t['prio'] = 16
    elif k == 'py' and t.get('id') in ('tables_4.66_k64', 'tables_other_k64'): t['prio'] = 17
    elif k == 'est' and v == 'd' and Lt in ('4.640020', '4.66', 'Um2e-3'): t['prio'] = 18 if pr != 'E1' or Lt != '4.66' else 17.5
    elif k == 'est' and v == 'a' and Lt in ('4.640020', '4.66', 'Um2e-3'): t['prio'] = 30
    elif pr == 'Trump11': t['prio'] = 60
    out.append(t)
extra = []
for pr in ('E1', 'Burns'):
    base = dict(profile=pr, Ltag='Um1e-4', L=4.675430093604551, variant='a', N=10000, R=5)
    extra.append(dict(base, kind='sub', prio=15, d='auto', n_sub=30, cap=1000000, target_mean=2e4, N_pred=1000,
                      time_limit_sub=300))
    extra.append(dict(base, kind='ss', prio=15.5, R=3))
out += extra
tmp = Q + '.tmp'
open(tmp, 'w').write(''.join(json.dumps(t) + '\n' for t in out)); os.replace(tmp, Q)
print(len(out))
