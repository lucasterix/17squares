"""Adapter: bnb2.py (claude-global-20260928/steps/code) nodes -> handover node JSON (format a3a-semi-handover/1).

bnb2 keeps nodes in memory as dict(id, parent, depth, classes, libs, warm, cache) and logs them to
RUNDIR/events.jsonl as {"kind": "node", "node": {...}}; results as {"kind": "result", "res": {"id", "status", ...}}.
A residual leaf has status 'residual'.  A class is dict(name, n, box=[x0,x1,y0,y1] (Fraction strings,
centre box at side T), k0, k1 (slice of FULL = make_intervals(0, THI, 1/6000)), signs).

Only the class list is copied (libs/warm/cache are LP bookkeeping and play no role in the node claim).
"""
import json
import os
from fractions import Fraction as Fr

T_STR = '4675530093604551/1000000000000000'
CHAIN = {'t_lo': '0', 't_hi': '20711/50000', 'width': '1/6000', 'n': 2486}
FORMAT = 'a3a-semi-handover/1'


def node_from_bnb2(nd, source=None):
    cls = []
    for c in nd['classes']:
        cls.append(dict(name=str(c['name']), n=int(c['n']), box=[str(Fr(str(v))) for v in c['box']],
                        k0=int(c['k0']), k1=int(c['k1']), signs=sorted(int(s) for s in c['signs'])))
    out = dict(format=FORMAT, id=str(nd.get('id', '?')), side_T=T_STR, chain=dict(CHAIN), classes=cls)
    if source:
        out['source'] = source
    return out


def residual_nodes(rundir):
    """all residual leaves of a bnb2 run directory, as handover nodes."""
    evf = os.path.join(rundir, 'events.jsonl')
    nodes, results = {}, {}
    root = json.load(open(os.path.join(rundir, 'root.json')))
    nodes['r'] = dict(id='r', classes=root['classes'])
    for line in open(evf):
        e = json.loads(line)
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        elif e['kind'] == 'result':
            results[e['res']['id']] = e['res']
    return [node_from_bnb2(nodes[nid], source='%s:%s' % (evf, nid))
            for nid, r in results.items() if r.get('status') == 'residual' and nid in nodes]


def request(node, labels, g, r='3/100', L_min='466001/100000'):
    return dict(format=FORMAT, node=node, labels={str(k): v for k, v in labels.items()}, g=g, r=str(r), L_min=str(L_min))


if __name__ == '__main__':
    import sys
    rd = sys.argv[1]
    outd = sys.argv[2]
    os.makedirs(outd, exist_ok=True)
    rs = residual_nodes(rd)
    for nd in rs:
        fn = os.path.join(outd, 'node_%s.json' % nd['id'].replace('/', '_'))
        json.dump(nd, open(fn, 'w'), indent=1)
    print('residual nodes', len(rs))
