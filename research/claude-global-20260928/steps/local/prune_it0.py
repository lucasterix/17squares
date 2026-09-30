"""Re-evaluate early splits taken at LP iteration 0: prune_it0.py RUNDIR [--dry]
Before the fix in capped_lp.run_capped (early split only on an 'Optimal' LP), an unbounded first LP
(a class without sampled rows) returned a meaningless objective and could trigger an immediate
split.  Such results have status 'split' and lp_iters == 0.  For every topmost such node, its result
and all node/result lines of its descendants are removed (backup events.jsonl.bak_it0_<time>); the
node stays open and is evaluated again.  Stop the run first.  Validity is unaffected either way
(splits always cover the node); this only removes wasted subtrees."""
import sys, json, os, time, shutil
if '--legacy' not in sys.argv and '--dry' not in sys.argv:
    # since the capped_lp fix (29.09.) an it-0 split is a legitimate early split (Optimal LP, M >= need + EARLY_SPLIT);
    # the criterion below would now discard valid subtrees (30.09.: f11_c2 508 nodes / 18.6 CPU-h, f10_c0 138 / 9.5,
    # f10_c2 180 / 7.1; bug-data/RESULT.md)
    sys.exit('prune_it0.py: one-time cleanup for runs before the capped_lp fix; use --dry to inspect, --legacy to force')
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
sus = {k for k, r in res.items() if r['status'] == 'split' and r.get('lp_iters') == 0}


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
print('suspect it-0 splits %d, topmost %d; would remove %d node lines, %d result lines' % (len(sus), len(top), dn, dr))
if not dry and top:
    bak = evf + '.bak_it0_%d' % int(time.time()); shutil.copy(evf, bak)
    open(evf, 'w').writelines(keep); print('written; backup', bak)
