"""run_sbleaf.py -- tied leaf with SEMI-first piece trees (e3sb) on given rim siblings; certificates for check_tsb.py.
usage: run_sbleaf.py BRANCH OUTBASE ID [ID ...]   (env SB_MAXPIECES, SB_GW_POS, SB_GW_DEG, E3_AUTO_SECS)"""
import os, sys, json, hashlib, time, resource
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import tsb, e3sb
e3sb.install()
br, base = sys.argv[1], sys.argv[2]
sib = json.load(open(os.path.join(ROOT, 'data', 'sibcls_%s.json' % br)))
for nid in sys.argv[3:]:
    od = os.path.join(base, hashlib.sha1(nid.encode()).hexdigest()[:12]); os.makedirs(od, exist_ok=True)
    cls = sib[nid]
    json.dump(dict(classes=cls), open(os.path.join(od, 'node.json'), 'w'))
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime; t0 = time.time()
    for k in e3sb.STATS:
        e3sb.STATS[k] = 0
    ok, rec, txt = tsb.produce(nid, cls, max_surv=3000, time_limit=300, g10=True, split_depth=int(os.environ.get('SB_DEPTH', '16')), outdir=od)
    if ok:
        open(os.path.join(od, 'tsb_cert.json'), 'w').write(txt)
    out = dict(id=nid, dir=od, ok=ok, nsurv=rec.get('nsurv'), nsemi=rec.get('nsemi'), ng10=rec.get('ng10'), reason=rec.get('reason'),
               first_fail=rec.get('first_fail', {}).get('survivor'), stats=dict(e3sb.STATS),
               cpu=round(resource.getrusage(resource.RUSAGE_SELF).ru_utime - c0, 1), wall=round(time.time() - t0, 1))
    print(json.dumps(out), flush=True)
