"""Discard a subtree of a tied B&B run so it is recomputed: prune_subtree.py RUNDIR NODE_ID
Removes the result of NODE_ID and all node/result lines of its descendants from events.jsonl
(backup events.jsonl.bak_prune_<time>).  NODE_ID itself stays as an open node; on restart tbnb.py
evaluates it again.  Stop the run first.  lib/ and rows/ files of removed nodes are left in place
(unused; overwritten when recomputed)."""
import sys, json, os, time, shutil
rundir, nid = sys.argv[1], sys.argv[2]
evf = os.path.join(rundir, 'events.jsonl')
bak = evf + '.bak_prune_%d' % int(time.time())
shutil.copy(evf, bak)
pre = nid + '.'
keep = []; drop_n = drop_r = 0; found = False
for line in open(bak):
    e = json.loads(line)
    if e['kind'] == 'node':
        i = e['node']['id']
        if i == nid:
            found = True
        if i.startswith(pre):
            drop_n += 1; continue
    elif e['kind'] == 'result':
        i = e['res']['id']
        if i == nid or i.startswith(pre):
            drop_r += 1; continue
    keep.append(line)
assert found, 'node %s not in %s' % (nid, evf)
open(evf, 'w').writelines(keep)
print('pruned', nid, ': removed %d node lines, %d result lines; backup %s' % (drop_n, drop_r, bak))
