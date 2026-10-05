"""Summary of tied B&B runs: python3 tbnb_stats.py [rundir ...] (default: all tbnb_*)"""
import sys, json, glob, collections, os
dirs = sys.argv[1:] or sorted(glob.glob('tbnb_*/events.jsonl'))
dirs = [d.replace('/events.jsonl', '') for d in dirs]
for d in dirs:
    nodes = {}; res = {}
    for l in open(os.path.join(d, 'events.jsonl')):
        try:
            e = json.loads(l)
        except ValueError:
            continue
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        else:
            res[e['res']['id']] = e['res']
    st = collections.Counter(r['status'] for r in res.values())
    op = [n for n in nodes if n not in res]
    secs = [r.get('secs', 0) for r in res.values() if r['status'] in ('excluded_lp', 'split', 'residual')]
    rep = os.path.join(d, 'cert', 'report.json')
    cert = ''
    if os.path.exists(rep):
        r = json.load(open(rep))
        ex = r.get('excluded', [])
        cert = 'cert: %d/%d exact PASS' % (sum(1 for e in ex if e.get('exact') == 'PASS'), len(ex))
    print('%-14s done %4d open %4d %s maxdepth %d meanLPsecs %.0f %s' % (
        d, len(res), len(op), dict(st), max((n.count('.') for n in nodes), default=0),
        sum(secs) / max(1, len(secs)), cert))
