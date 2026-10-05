"""Complement kids of the carve below one rim sibling (from the e2e tied run's events): each complement kid is tested
by the tied enumeration (tg10 images + n2 nogoods): 0 survivors = EMPTY (closed by nogoods; certificate format of
tsb with no survivors), else SEMI witnesses on all survivors (tsb.produce), else open.  Budget per kid: max_surv 200,
10 s.  usage: complements.py RUNDIR SIB_ID OUT.jsonl"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tsb
rundir, sid, out = sys.argv[1:4]
nodes = {}; res = {}
for l in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(l)
    if e['kind'] == 'node':
        nodes[e['node']['id']] = e['node']
    else:
        res[e['res']['id']] = e['res']
# carve path: split results with op sb3-carve below sid; complements = children not on the path
path = [k for k, r in res.items() if r.get('op') == 'sb3-carve' and k.startswith(sid)]
comp = []
for k in sorted(path, key=len):
    kids = sorted([c for c in nodes if c.startswith(k + '.') and c.count('.') == k.count('.') + 1], key=lambda c: int(c.rsplit('.', 1)[1]))
    comp += [c for c in kids if c not in path and res.get(c, {}).get('status') is None and not any(p.startswith(c) for p in path)]
fo = open(out, 'w'); stat = {}
for c in comp:
    t0 = time.time()
    ok, rr, txt = tsb.produce(c, nodes[c]['classes'], max_surv=200, time_limit=10)
    if ok and rr.get('nsurv') == 0:
        v = 'EMPTY'
    elif ok:
        v = 'SEMI'
    else:
        v = 'open:' + str(rr.get('reason') or 'semi-fail')
    stat[v.split(':')[0]] = stat.get(v.split(':')[0], 0) + 1
    fo.write(json.dumps(dict(kid=c, depth=c.count('.'), verdict=v, nsurv=rr.get('nsurv'), cpu=rr.get('cpu'))) + '\n'); fo.flush()
print(json.dumps(dict(complements=len(comp), **stat)))
