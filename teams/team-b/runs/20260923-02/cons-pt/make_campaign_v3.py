"""Create a campaign directory for pt_runner_v1/v2 (make_campaign_v3: runner from the template key "runner"; pins ptcore_v1 and v2): per-process specs (seed differs), pinned hashes.
usage: python make_campaign_v1.py CAMPAIGN_ID TEMPLATE.json SEED1 SEED2 SEED3 [key=json_value ...]"""
import json, sys, os, hashlib, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
def sha(p): return hashlib.sha256(open(os.path.join(HERE, p), 'rb').read()).hexdigest()
cid, tpl, *rest = sys.argv[1:]
seeds = [int(x) for x in rest if '=' not in x]
over = dict(x.split('=', 1) for x in rest if '=' in x)
base = json.load(open(os.path.join(HERE, tpl)))
base['campaign_id'] = cid
for k, v in over.items():
    cur = base; ks = k.split('.')
    for kk in ks[:-1]: cur = cur[kk]
    cur[ks[-1]] = json.loads(v)
d = os.path.join(HERE, 'campaigns', cid)
os.makedirs(d, exist_ok=False)  # never overwrite a campaign
runner = base.get('runner', 'pt_runner_v1.js')
files = ['ptcore_v1.js', 'ptcore_v2.js', 'slp_v1.js', runner, 'make_campaign_v3.py']
if base.get('penalty', {}).get('A', 0) > 0 or base.get('labelRefs') or base.get('seedPenalty', {}).get('on'):
    files += ['refs/refs_v1.json']
pins = {f: sha(f) for f in files}
for i, s in enumerate(seeds, 1):
    sp = dict(base); sp['seed'] = s
    json.dump(sp, open(os.path.join(d, 'spec_p%d.json' % i), 'w', encoding='utf-8', newline='\n'), indent=1)
json.dump({'campaign_id': cid, 'template': tpl, 'overrides': over, 'seeds': seeds, 'pinned_sha256_worktree_bytes_LF': pins,
           'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}, open(os.path.join(d, 'pins.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
with open(os.path.join(d, 'run.sh'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('#!/bin/sh\n# run from the cons-pt directory; one process per spec\n')
    for i in range(1, len(seeds) + 1):
        f.write('node ' + runner + ' --spec campaigns/%s/spec_p%d.json --out campaigns/%s/p%d > campaigns/%s/p%d.log 2>&1 &\n' % (cid, i, cid, i, cid, i))
    f.write('wait\n')
print(d, pins)
