"""run_triage.py -- SEMI-Burns handover applied to the rim siblings (tied tbnb nodes of d1/e3, read-only copies).
Per sibling:
  D   direct: the tied SEMI leaf (tsb.produce) on the sibling itself; skipped with verdict FAIL-structural when fewer
      than 8 squares lie in classes whose t-range is narrow enough for any chart (width <= 4 r_a,max = 8 deg) --
      then no survivor can carry a witness (every survivor's untied class keeps the tied t-range).
  M   census member (e3 conf, exact, L-T < 0.03) -> point node -> SEMI witness (g, pi) [FLOAT locating only]
  P   pocket window, positions only (classes holding a pocket square narrowed to +-dpos around the member images)
  W   pocket window, positions +-dpos and t +-dk cells (few splits: only pocket classes)
  X   full window (all classes, +-0.01, +-12 cells) if W fails
PASS verdicts write certificates (format excluded_semiburns_tied/1) for check_tsb.py.
usage: run_triage.py BRANCH OUT.jsonl CERTDIR [--limit N] [--skip-done]"""
import os, sys, json, math, hashlib, argparse
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import subnode, tsb
import sbh_core as SB

E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'
DEG8 = math.tan(math.radians(4.0))       # t-width of 8 deg (theta = 2 atan t)


def narrow_count(classes):
    n = 0
    for c in classes:
        a, b = int(c['k0']) / 6000, min(int(c['k1']) / 6000, 20711 / 50000)
        if 2 * (math.atan(b) - math.atan(a)) <= math.radians(8.0):
            n += int(c['n'])
    return n


def save(certdir, tag, nid, node, txt):
    h = hashlib.sha1(nid.encode()).hexdigest()[:16]
    cf = os.path.join(certdir, 'tsb_%s_%s.json' % (tag, h))
    open(cf, 'w').write(txt)
    json.dump(dict(classes=node), open(cf[:-5] + '.node.json', 'w'))
    return os.path.relpath(cf, ROOT)


def run_tsb(tag, nid, node, certdir, tl, keep=None, core=None):
    if core is not None:
        ok, rr, txt = tsb.produce_core(nid, node, core, max_surv=2000, time_limit=tl, keep=keep)
    else:
        ok, rr, txt = tsb.produce(nid, node, max_surv=2000, time_limit=tl, keep=keep)
    r = dict(ok=ok, **{k: rr.get(k) for k in ('reason', 'nsurv', 'nsemi', 'npartial', 'nfull', 'nfail', 'cpu')})
    if not ok and rr.get('first_fail'):
        r['diag'] = rr['first_fail']['diag']
    if ok:
        r['cert'] = save(certdir, tag, nid, node, txt)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('branch'); ap.add_argument('out'); ap.add_argument('certdir')
    ap.add_argument('--limit', type=int, default=0); ap.add_argument('--skip-done', action='store_true')
    ap.add_argument('--dpos', default='1/50'); ap.add_argument('--dk', type=int, default=25)
    ap.add_argument('--tl', type=float, default=20)
    a = ap.parse_args()
    sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_%s.json' % a.branch)))
    lp = [json.loads(l) for l in open(os.path.join(ROOT, 'data', 'sib2_%s.jsonl' % a.branch))]
    lp_ids = [r['id'] for r in lp if r['status'] == 'LP']
    conf = {}
    for l in open(os.path.join(E3, 'conf_%s.jsonl' % a.branch)):
        r = json.loads(l); conf[r['id']] = r
    done = set()
    if a.skip_done and os.path.exists(a.out):
        done = {json.loads(l)['sib'] for l in open(a.out)}
    os.makedirs(a.certdir, exist_ok=True)
    fo = open(a.out, 'a'); n = 0
    for nid in lp_ids:
        if nid in done:
            continue
        cl = sib[nid]; r = dict(sib=nid, branch=a.branch, nclasses=len(cl))
        nn = narrow_count(cl); r['narrow_squares'] = nn
        if nn < 8:
            r['D'] = dict(ok=False, reason='structural: %d < 8 squares with t-range <= 8 deg' % nn)
        else:
            r['D'] = run_tsb(a.branch + '_D', nid, cl, a.certdir, a.tl)
        if nid in conf:
            cf = subnode.load_conf(conf[nid]); r['L_minus_T'] = float(F(conf[nid]['L']) - SB.T)
            pn = subnode.point_node(cf)
            w = SB.search(pn, max_split=0)
            if w is None:
                r['M'] = dict(in_chart=False)
            else:
                p = w['pieces'][0]; pocket = set(int(v) for v in p['pi'].values())
                r['M'] = dict(in_chart=True, layer=p['layer'], g=p['g'])
                dp = F(a.dpos)
                for tag, kw, mode in (('Pp', dict(which='pocket', angles=False, dpos=dp, dk=a.dk), 'core'),
                                      ('Cw', dict(which='pocket', angles=True, dpos=dp, dk=a.dk), 'core'),
                                      ('Cf', dict(which='all', angles=True, dpos=dp, dk=a.dk, dpos_free=F(1, 10), dk_free=0), 'core'),
                                      ('Xs', dict(which='all', angles=True, dpos=F(1, 100), dk=12), 'plain')):
                    if tag == 'Xs' and (r.get('Cw', {}).get('ok') or r.get('Cf', {}).get('ok')):
                        continue
                    wn, keep, cuts, core = subnode.window_sep(cl, cf, pocket, **kw)
                    if wn is None:
                        r[tag] = dict(ok=False, reason='nomatch'); continue
                    r[tag] = dict(cuts=cuts, ncore=len(core), **run_tsb(a.branch + '_' + tag, nid + '#' + tag, wn, a.certdir, a.tl,
                                                                         keep, core if mode == 'core' else None))
        fo.write(json.dumps(r) + '\n'); fo.flush()
        print(json.dumps(dict(sib=nid[-24:], dL=r.get('L_minus_T'), D=r['D'].get('ok'), M=r.get('M', {}).get('in_chart'),
                              **{t: (r[t].get('ok'), r[t].get('cuts'), r[t].get('npartial', r[t].get('nsurv')), r[t].get('cpu')) for t in ('Pp', 'Cw', 'Cf', 'Xs') if t in r})), flush=True)
        n += 1
        if a.limit and n >= a.limit:
            break


if __name__ == '__main__':
    main()
