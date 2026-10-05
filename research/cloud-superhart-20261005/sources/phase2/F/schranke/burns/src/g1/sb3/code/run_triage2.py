"""run_triage2.py -- SEMI-Burns handover on the rim siblings (final triage).  Per LP sibling of the branch:
  D   direct: tied SEMI leaf on the sibling as it is.  Structural FAIL (no enumeration) when fewer than 8 squares lie in
      classes whose t-range is <= 8 deg wide: every survivor's untied class keeps the tied t-range, and no chart layer
      admits a pocket square with an angle set wider than 4 r_a <= 8 deg.
  M   e3 census member (exact, L-T < 0.03) located in the chart? (FLOAT locating of (g, pi) only)
  PS  position splits only: every square of the member kid separated and localised to +-0.02 in x and y, t-ranges
      untouched -> structural test as in D (then tied SEMI leaf if the structure allows).
  XS  member kid with position AND angle splits, ladder (dpos, dk) = (1/100, 12), (1/50, 25), (3/100, 50): tied SEMI
      leaf (tsb.produce, exact); the largest passing window's certificate is written for check_tsb.py.
  UN  the same member as an UNTIED node (2c-style boxes, no image ambiguity), ladder (1/100,12) (1/50,25) (3/100,50)
      (1/25,50): exact two-path handover (sbh_core + sbh_check).
usage: run_triage2.py BRANCH OUT.jsonl CERTDIR [--limit N] [--skip-done]"""
import os, sys, json, math, hashlib, argparse
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import subnode, tsb
import sbh_core as SB
import sbh_check as SBC

E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'
LAD_T = [(F(1, 100), 12), (F(1, 50), 25), (F(3, 100), 50)]
LAD_U = [(F(1, 100), 12), (F(1, 50), 25), (F(3, 100), 50), (F(1, 25), 50)]


def narrow_count(classes):
    n = 0
    for c in classes:
        a, b = int(c['k0']) / 6000, min(int(c['k1']) / 6000, 20711 / 50000)
        if 2 * (math.atan(b) - math.atan(a)) <= math.radians(8.0):
            n += int(c['n'])
    return n


def untied_member(conf, dpos, dk):
    """untied node around the member in its own frame (boxes exact, cells from FLOAT tilts; a node, not a proof)"""
    out = []
    for (x, y, c, s) in conf:
        th = 2 * math.atan(float(subnode.canon_tilt(c, s)))
        if th > math.pi / 4:
            th -= math.pi / 2
        tt = math.tan(th / 2); kk = abs(tt) * 6000
        k0 = max(0, math.floor(kk) - dk); k1 = min(subnode.NFULL, math.ceil(kk) + dk)
        sg = [-1, 1] if k0 == 0 else ([1] if tt > 0 else [-1])
        out.append(dict(name='u', n=1, box=[str(max(F(0), x - dpos)), str(min(subnode.T, x + dpos)),
                                            str(max(F(0), y - dpos)), str(min(subnode.T, y + dpos))], k0=k0, k1=k1, signs=sg))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('branch'); ap.add_argument('out'); ap.add_argument('certdir')
    ap.add_argument('--limit', type=int, default=0); ap.add_argument('--skip-done', action='store_true')
    a = ap.parse_args()
    sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_%s.json' % a.branch)))
    lp = [json.loads(l) for l in open(os.path.join(ROOT, 'data', 'sib2_%s.jsonl' % a.branch))]
    lp_ids = [r['id'] for r in lp if r['status'] == 'LP']
    conf = {}
    src = 'f11c3r1' if a.branch == 'f11c3r2' else a.branch           # r.2: r.1 census members, membership re-checked exactly
    for l in open(os.path.join(E3, 'conf_%s.jsonl' % src)):
        r = json.loads(l)
        if a.branch == 'f11c3r2':
            r = dict(r, id='r.2' + r['id'][3:])
        conf[r['id']] = r
    sib1 = json.load(open(os.path.join(ROOT, 'data', 'sibcls_f11c3r1.json'))) if a.branch == 'f11c3r2' else None
    done = set()
    if a.skip_done and os.path.exists(a.out):
        done = {json.loads(l)['sib'] for l in open(a.out)}
    os.makedirs(a.certdir, exist_ok=True)
    fo = open(a.out, 'a'); n = 0
    for nid in lp_ids:
        if nid in done:
            continue
        cl = sib[nid]; r = dict(sib=nid, branch=a.branch, nclasses=len(cl))
        nn = narrow_count(cl); r['D'] = dict(narrow=nn)
        if nn < 8:
            r['D'].update(ok=False, reason='structural')
        else:
            ok, rr, txt = tsb.produce(nid, cl, max_surv=500, time_limit=20)
            r['D'].update(ok=ok, reason=rr.get('reason'), nsurv=rr.get('nsurv'))
        if nid in conf:
            cf = subnode.load_conf(conf[nid]); r['L_minus_T'] = float(F(conf[nid]['L']) - SB.T)
            if a.branch == 'f11c3r2':
                # r.2 = the r.1 case with the corner-zone (hug) square's canonical tilt sign flipped: the r.1 member
                # GUIDES the windows with its hug square set axis-parallel (FLOAT guide only; tsb decides exactly)
                m1 = subnode.match(cf, sib1['r.1' + nid[3:]])
                if m1:
                    hk = [k for k, c in enumerate(sib1['r.1' + nid[3:]]) if c['name'].startswith('hug')]
                    for k, i, ims in m1:
                        if k in hk:
                            x, y, c_, s_ = cf[i]; cf[i] = (x, y, F(1), F(0)); r['hug_square'] = i
            w = SB.search(subnode.point_node(cf), max_split=0)
            r['M'] = dict(in_chart=w is not None)
            pocket = set(int(v) for v in w['pieces'][0]['pi'].values()) if w else set()
            if w:
                r['M'].update(layer=w['pieces'][0]['layer'], g=w['pieces'][0]['g'])
            # PS: position splits only (all squares separated, +-0.02, t untouched)
            wn, keep, cuts, core = subnode.window_sep(cl, cf, pocket, F(1, 50), 0, which='all', angles=False)
            if wn is None:
                r['PS'] = dict(ok=False, reason='nomatch')
            else:
                nps = narrow_count(wn); r['PS'] = dict(cuts=cuts, narrow=nps)
                if nps < 8:
                    r['PS'].update(ok=False, reason='structural')
                else:
                    ok, rr, txt = tsb.produce(nid, wn, max_surv=500, time_limit=20, keep=keep)
                    r['PS'].update(ok=ok, reason=rr.get('reason'), nsurv=rr.get('nsurv'))
            # XS ladder (tied, position + angle splits)
            r['XS'] = []; best = None
            for dp, dk in LAD_T:
                wn, keep, cuts, core = subnode.window_sep(cl, cf, pocket, dp, dk, which='all', angles=True)
                if wn is None:
                    break
                ok, rr, txt = tsb.produce(nid, wn, max_surv=500, time_limit=20, keep=keep)
                r['XS'].append([float(dp), dk, cuts, ok, rr.get('nsurv'), rr.get('reason'), rr.get('cpu')])
                if not ok:
                    break
                best = (dp, dk, wn, txt)
            if best:
                h = hashlib.sha1(nid.encode()).hexdigest()[:16]
                cfn = os.path.join(a.certdir, 'tsb_%s_%s.json' % (a.branch, h))
                open(cfn, 'w').write(best[3]); json.dump(dict(classes=best[2]), open(cfn[:-5] + '.node.json', 'w'))
                r['XS_cert'] = os.path.relpath(cfn, ROOT); r['XS_best'] = [float(best[0]), best[1]]
            # UN ladder (untied, two paths)
            r['UN'] = []
            for dp, dk in LAD_U:
                un = untied_member(cf, dp, dk)
                wu = SB.search(un, max_split=2)
                vb = None
                if wu:
                    wu['binding_sha256'] = SB.binding_sha256(un)
                    try:
                        SBC.check(json.loads(json.dumps(wu)), un); vb = True
                    except SBC.Bad:
                        vb = False
                r['UN'].append([float(dp), dk, wu is not None, vb])
                if not wu:
                    break
        fo.write(json.dumps(r) + '\n'); fo.flush()
        n += 1
        if n % 10 == 0:
            print(n, nid[-20:], flush=True)
        if a.limit and n >= a.limit:
            break


if __name__ == '__main__':
    main()
