"""ladder.py -- window-size ladder for the member kid (all squares separated): largest (dpos, dk) that closes.
usage: ladder.py BRANCH OUT.jsonl N [stride]"""
import os, sys, json, math
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import subnode, tsb
import sbh_core as SB
E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'
LAD = [(F(1, 100), 12), (F(1, 50), 25), (F(3, 100), 50), (F(1, 20), 50), (F(1, 20), 100)]
br, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); stride = int(sys.argv[4]) if len(sys.argv) > 4 else 1
sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_%s.json' % br)))
confs = [json.loads(l) for l in open(os.path.join(E3, 'conf_%s.jsonl' % br))][::stride][:N]
fo = open(out, 'a')
for rec in confs:
    nid = rec['id']; cf = subnode.load_conf(rec); cl = sib[nid]
    w = SB.search(subnode.point_node(cf), max_split=0)
    r = dict(sib=nid, dL=float(F(rec['L']) - SB.T), in_chart=w is not None, lad=[])
    if w:
        pocket = set(int(v) for v in w['pieces'][0]['pi'].values())
        for dp, dk in LAD:
            wn, keep, cuts, core = subnode.window_sep(cl, cf, pocket, dp, dk, which='all', angles=True)
            ok, rr, txt = tsb.produce(nid, wn, max_surv=500, time_limit=15, keep=keep)
            r['lad'].append([float(dp), dk, cuts, ok, rr.get('nsurv'), rr.get('reason'), rr.get('cpu')])
            if not ok:
                break
    fo.write(json.dumps(r) + '\n'); fo.flush()
    print(json.dumps(dict(sib=nid[-20:], dL=round(r['dL'], 5), ch=r['in_chart'], lad=[(l[0], l[1], l[2], l[3], l[4]) for l in r['lad']])), flush=True)
