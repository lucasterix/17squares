"""run_sub.py -- rim siblings: member-centred window kids -> tied SEMI-Burns leaf (tsb.produce), certificates to disk.
usage: run_sub.py BRANCH OUT.jsonl CERTDIR [--ids-from FILE] [--limit N] [--dpos 1/100] [--dk 12] [--time-limit 120]
BRANCH in {f10c4, f11c3r1}: sibling classes data/sibcls_<BRANCH>.json, census e3 runs/conf_<BRANCH>.jsonl (read-only)."""
import os, sys, json, hashlib, argparse, resource
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import subnode, tsb

E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('branch'); ap.add_argument('out'); ap.add_argument('certdir')
    ap.add_argument('--limit', type=int, default=0); ap.add_argument('--dpos', default='1/100'); ap.add_argument('--dk', type=int, default=12)
    ap.add_argument('--time-limit', type=float, default=120); ap.add_argument('--max-surv', type=int, default=2000)
    ap.add_argument('--skip-done', action='store_true')
    a = ap.parse_args()
    sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_%s.json' % a.branch)))
    confs = [json.loads(l) for l in open(os.path.join(E3, 'conf_%s.jsonl' % a.branch))]
    done = set()
    if a.skip_done and os.path.exists(a.out):
        done = {json.loads(l)['sib'] for l in open(a.out)}
    os.makedirs(a.certdir, exist_ok=True)
    fo = open(a.out, 'a'); n = 0
    for rec in confs:
        nid = rec['id']
        if nid in done or nid not in sib:
            continue
        conf = subnode.load_conf(rec)
        Lm = F(rec['L'])
        wn, cuts = subnode.window_node(sib[nid], conf, F(a.dpos), a.dk)
        r = dict(sib=nid, branch=a.branch, L_minus_T=float(Lm - subnode.T), cuts=cuts)
        if wn is None:
            r.update(ok=False, reason='member not matched')
        else:
            ok, rr, txt = tsb.produce(nid + '#win', wn, max_surv=a.max_surv, time_limit=a.time_limit)
            r.update(ok=ok, **{k: rr.get(k) for k in ('reason', 'nsurv', 'nsemi', 'nfail', 'cpu', 'layer1_cpu', 'first_fail')})
            if ok:
                h = hashlib.sha1(nid.encode()).hexdigest()[:16]
                cf = os.path.join(a.certdir, 'tsb_%s_%s.json' % (a.branch, h))
                open(cf, 'w').write(txt)
                json.dump(dict(classes=wn), open(cf.replace('.json', '.node.json'), 'w'))
                r['cert'] = os.path.relpath(cf, ROOT)
        fo.write(json.dumps(r) + '\n'); fo.flush()
        print(json.dumps({k: r.get(k) for k in ('sib', 'L_minus_T', 'cuts', 'ok', 'reason', 'nsurv', 'nsemi', 'cpu')}), flush=True)
        n += 1
        if a.limit and n >= a.limit:
            break


if __name__ == '__main__':
    main()
