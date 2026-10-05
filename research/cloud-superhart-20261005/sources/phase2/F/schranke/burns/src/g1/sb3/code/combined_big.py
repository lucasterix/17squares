"""Combined tied leaf (SEMI first + g10 piece trees) at the LARGEST ladder window only, (1/20, 100 t-cells ~ +-2 deg),
on further members (f10c4 and r.2 guides).  usage: combined_big.py BRANCH START N OUT.jsonl CERTDIR"""
import os, sys, json, hashlib, resource, math
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import subnode, tsb, e3sb
import sbh_core as SB
e3sb.install()
E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'
br, start, N, out, cd = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_%s.json' % br)))
src = 'f11c3r1' if br == 'f11c3r2' else br
sib1 = json.load(open(os.path.join(ROOT, 'data', 'sibcls_f11c3r1.json'))) if br == 'f11c3r2' else None
confs = {}
for l in open(os.path.join(E3, 'conf_%s.jsonl' % src)):
    r = json.loads(l)
    if br == 'f11c3r2':
        r = dict(r, id='r.2' + r['id'][3:])
    confs[r['id']] = r
tri = [json.loads(l) for l in open(os.path.join(ROOT, 'runs', 'triage2_%s.jsonl' % br))]
cand = [r for r in tri if r.get('M', {}).get('in_chart')][start:start + N]
fo = open(out, 'a')
for r in cand:
    nid = r['sib']; cf = subnode.load_conf(confs[nid])
    if br == 'f11c3r2':
        m1 = subnode.match(cf, sib1['r.1' + nid[3:]])
        hk = [k for k, c in enumerate(sib1['r.1' + nid[3:]]) if c['name'].startswith('hug')]
        for k, i, ims in (m1 or []):
            if k in hk:
                x, y, c_, s_ = cf[i]; cf[i] = (x, y, F(1), F(0))
    w = SB.search(subnode.point_node(cf), max_split=0)
    if w is None:
        continue
    pocket = set(int(v) for v in w['pieces'][0]['pi'].values())
    wn, keep, cuts, core = subnode.window_sep(sib[nid], cf, pocket, F(1, 20), 100, which='all', angles=True)
    if wn is None:
        continue
    od = os.path.join(cd, hashlib.sha1((br + nid).encode()).hexdigest()[:12]); os.makedirs(od, exist_ok=True)
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    ok, rr, txt = tsb.produce(nid + '#big', wn, max_surv=500, time_limit=90, g10=True, split_depth=4, outdir=od)
    if ok:
        open(os.path.join(od, 'tsb_cert.json'), 'w').write(txt); json.dump(dict(classes=wn), open(os.path.join(od, 'node.json'), 'w'))
    rec = dict(branch=br, sib=nid, dL=r['L_minus_T'], cuts=cuts, ok=ok, nsurv=rr.get('nsurv'), nsemi=rr.get('nsemi'), ng10=rr.get('ng10'),
               reason=rr.get('reason'), cpu=round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 1), dir=od if ok else None)
    fo.write(json.dumps(rec) + '\n'); fo.flush(); print(json.dumps(rec)[:200], flush=True)
