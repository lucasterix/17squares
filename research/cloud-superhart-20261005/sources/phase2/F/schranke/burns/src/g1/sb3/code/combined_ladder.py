"""Combined tied leaf (SEMI first, g10 fallback via e3sb piece trees) on member window kids, ladder of windows
(dpos, dk): (1/50,25) (3/100,50) (1/20,50) (1/20,100); the largest closing window's certificate is kept.
usage: combined_ladder.py BRANCH N OUT.jsonl CERTDIR"""
import os, sys, json, hashlib, resource, shutil
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import subnode, tsb, e3sb
import sbh_core as SB
e3sb.install()
E3 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/runs'
LAD = [(F(1, 50), 25), (F(3, 100), 50), (F(1, 20), 50), (F(1, 20), 100)]
br, N, out, cd = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_%s.json' % br)))
confs = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(E3, 'conf_%s.jsonl' % br))}
tri = [json.loads(l) for l in open(os.path.join(ROOT, 'runs', 'triage2_%s.jsonl' % br))]
cand = [r for r in tri if r.get('M', {}).get('in_chart')][:N]
fo = open(out, 'a')
for r in cand:
    nid = r['sib']; cf = subnode.load_conf(confs[nid])
    w = SB.search(subnode.point_node(cf), max_split=0); pocket = set(int(v) for v in w['pieces'][0]['pi'].values())
    rec = dict(sib=nid, dL=r['L_minus_T'], lad=[]); best = None
    for dp, dk in LAD:
        wn, keep, cuts, core = subnode.window_sep(sib[nid], cf, pocket, dp, dk, which='all', angles=True)
        od = os.path.join(cd, hashlib.sha1((nid + str(dp) + str(dk)).encode()).hexdigest()[:12]); os.makedirs(od, exist_ok=True)
        c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
        ok, rr, txt = tsb.produce(nid + '#cl', wn, max_surv=500, time_limit=60, g10=True, split_depth=4, outdir=od)
        rec['lad'].append([float(dp), dk, cuts, ok, rr.get('nsurv'), rr.get('nsemi'), rr.get('ng10'), rr.get('reason'),
                           round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 1)])
        if ok:
            open(os.path.join(od, 'tsb_cert.json'), 'w').write(txt); json.dump(dict(classes=wn), open(os.path.join(od, 'node.json'), 'w'))
            if best:
                shutil.rmtree(best, ignore_errors=True)
            best = od
        else:
            shutil.rmtree(od, ignore_errors=True)
            break
    rec['best_dir'] = best
    fo.write(json.dumps(rec) + '\n'); fo.flush()
    print(json.dumps(dict(sib=nid[-20:], lad=[(l[0], l[1], l[3], l[4], l[5], l[6]) for l in rec['lad']])), flush=True)
