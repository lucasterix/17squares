"""Tied member window kids at (1/50, 25 t-cells) that FAILED the pure SEMI tied leaf: does the g10 fallback (e3sb
SEMI-first piece trees) close the extra image survivors?  usage: tied_g10_fallback.py N OUT.jsonl CERTDIR"""
import os, sys, json, hashlib, resource
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import subnode, tsb, e3sb
import sbh_core as SB
e3sb.install()
E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'
N, out, cd = int(sys.argv[1]), sys.argv[2], sys.argv[3]
sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_f10c4.json')))
confs = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(E3, 'conf_f10c4.jsonl'))}
tri = [json.loads(l) for l in open(os.path.join(ROOT, 'runs', 'triage2_f10c4.jsonl'))]
cand = [r for r in tri if r.get('XS') and len(r['XS']) >= 2 and r['XS'][0][3] and not r['XS'][1][3]][:N]
fo = open(out, 'w')
for r in cand:
    nid = r['sib']; cf = subnode.load_conf(confs[nid])
    w = SB.search(subnode.point_node(cf), max_split=0); pocket = set(int(v) for v in w['pieces'][0]['pi'].values())
    wn, keep, cuts, core = subnode.window_sep(sib[nid], cf, pocket, F(1, 50), 25, which='all', angles=True)
    od = os.path.join(cd, hashlib.sha1(nid.encode()).hexdigest()[:12]); os.makedirs(od, exist_ok=True)
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    ok, rr, txt = tsb.produce(nid + '#w2', wn, max_surv=500, time_limit=60, g10=True, split_depth=4, outdir=od)
    if ok:
        open(os.path.join(od, 'tsb_cert.json'), 'w').write(txt); json.dump(dict(classes=wn), open(os.path.join(od, 'node.json'), 'w'))
    rec = dict(sib=nid, ok=ok, nsurv=rr.get('nsurv'), nsemi=rr.get('nsemi'), ng10=rr.get('ng10'), reason=rr.get('reason'),
               cpu=round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 1), dir=od if ok else None)
    fo.write(json.dumps(rec) + '\n'); fo.flush(); print(json.dumps(rec)[:300], flush=True)
