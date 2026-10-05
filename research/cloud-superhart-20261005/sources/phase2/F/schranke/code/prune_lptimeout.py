"""Re-evaluate splits taken after an LP time-out (lp_timeout, no LP information): prune_lptimeout.py RUNDIR [--dry]
(adapted from prune_it0.py; with G_BOUND these LPs are bounded and usually solve).  Original doc:
Re-evaluate early splits taken at LP iteration 0: prune_it0.py RUNDIR [--dry]
Before the fix in capped_lp.run_capped (early split only on an 'Optimal' LP), an unbounded first LP
(a class without sampled rows) returned a meaningless objective and could trigger an immediate
split.  Such results have status 'split' and lp_iters == 0.  For every topmost such node, its result
and all node/result lines of its descendants are removed (backup events.jsonl.bak_lpto_<time>); the
node stays open and is evaluated again.  Stop the run first.  Validity is unaffected either way
(splits always cover the node); this only removes wasted subtrees."""
import sys, json, os, time, shutil
rundir = sys.argv[1]; dry = '--dry' in sys.argv
evf = os.path.join(rundir, 'events.jsonl')
lines = open(evf).readlines()
nodes = {}; res = {}
for l in lines:
    e = json.loads(l)
    if e['kind'] == 'node':
        nodes[e['node']['id']] = e['node']
    else:
        res[e['res']['id']] = e['res']
sus = {k for k, r in res.items() if r['status'] == 'split' and r.get('lp_timeout')}


def has_sus_ancestor(k):
    p = nodes[k].get('parent')
    while p:
        if p in sus:
            return True
        p = nodes[p].get('parent')
    return False


top = sorted(k for k in sus if not has_sus_ancestor(k))
pre = tuple(k + '.' for k in top); topset = set(top)
keep = []; dn = dr = 0
for l in lines:
    e = json.loads(l)
    i = e['node']['id'] if e['kind'] == 'node' else e['res']['id']
    if i.startswith(pre):
        dn += e['kind'] == 'node'; dr += e['kind'] == 'result'; continue
    if e['kind'] == 'result' and i in topset:
        dr += 1; continue
    keep.append(l)
print('lp_timeout splits %d, topmost %d; would remove %d node lines, %d result lines' % (len(sus), len(top), dn, dr))
if not dry and top:
    bak = evf + '.bak_lpto_%d' % int(time.time()); shutil.copy(evf, bak)
    open(evf, 'w').writelines(keep); print('written; backup', bak)
