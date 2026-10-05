"""Profil-Probe für viele harte Knoten (F/schranke, 02.10.2026).  NUMERISCH (Ausschlüsse danach exakt prüfbar).

usage: source env.sh; python3 tools/profile_batch.py SPEC.json [--par 6] [--out tmp/pb]
SPEC: Liste von [FAM, RID, NID].  Je Knoten: e3-Zensus (tools/census_node.py, 60 s) -> nächste echte Konfiguration;
tools/profile_child.py -> Band-Profil um sie; node_init (--warm support, Ausgabe nach --out) vom letzten LP-Zustand des
Knotens; bei entartetem Start tools/renorm.py.  Ergebnis je Knoten: Zeile 'PB {...}' mit L - T, Profil, Startlücke.
"""
import os, sys, json, glob, subprocess, argparse, hashlib
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']


def result(log):
    r = None
    if os.path.exists(log):
        for line in open(log):
            if line.startswith('RESULT '):
                r = json.loads(line[7:])
    return r


def run(spec, out):
    fam, rid, nid = spec
    tag = '%s_%s' % (fam, hashlib.sha256(nid.encode()).hexdigest()[:10])
    od = os.path.join(out, tag); os.makedirs(od, exist_ok=True)
    t = json.load(open(os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))))
    n = t['nodes'][nid]
    cf = os.path.join(od, 'node.json'); json.dump(n['classes'], open(cf, 'w'))
    src = None
    for s in reversed(n.get('steps') or []):
        p = os.path.join(SDIR, 'state', '%s_%s_%s.pkl' % (fam, nid, s['tag']))
        if os.path.exists(p):
            src = p; break
    if src is None:
        return dict(fam=fam, id=nid, err='kein LP-Zustand')
    q = subprocess.run([PY, 'tools/census_node.py', '--fam', fam, '--id', nid, '--classes', cf, '--budget', '60'],
                       capture_output=True, text=True, cwd=SDIR)
    cen = None
    for line in q.stdout.splitlines():
        if line.startswith('RESULT '):
            cen = json.loads(line[7:])
    if not cen or not cen.get('exact_ok'):
        return dict(fam=fam, id=nid, err='Zensus ohne exakte Konfiguration')
    pf = os.path.join(od, 'profile.json')
    q = subprocess.run([PY, 'tools/profile_child.py', '--classes', cf, '--census', cen['census'], '--shadow', cen['shadow'], '--out', pf],
                       capture_output=True, text=True, cwd=SDIR)
    prof = None
    for line in q.stdout.splitlines():
        if line.startswith('PROFILE '):
            prof = json.loads(line[8:])
    if not prof or prof.get('status') != 'ok':
        return dict(fam=fam, id=nid, L_minus_T=cen.get('L_minus_T'), err='Profil: %s' % (prof or q.stderr[-200:]))
    env = dict(os.environ, NODE_INIT_OUTDIR=od)
    log = os.path.join(od, 'child_I0.log')
    with open(log, 'w') as lf:
        subprocess.run(['/usr/bin/time', '-v', PY, 'tools/node_init.py', '--fam', fam, '--id', 'PB_' + tag, '--classes', pf, '--from', src,
                        '--warm', 'support', '--rss_gb', '10'], stdout=lf, stderr=subprocess.STDOUT, cwd=SDIR, env=env)
    r = result(log) or {}
    rec = dict(fam=fam, root=rid, id=nid, L_minus_T=round(cen['L_minus_T'], 4), profile=prof['classes'], I0_gap=r.get('gap'),
               status=r.get('status'), cpu=r.get('cpu'), state=r.get('state_out'))
    if r and r.get('status') != 'excluded' and r.get('gap') is not None and abs(r['gap']) < 1e-6:
        rl = os.path.join(od, 'renorm.log')
        with open(rl, 'w') as lf:
            subprocess.run(['/usr/bin/time', '-v', PY, 'tools/renorm.py', r['state_out'], '--rss_gb', '10'], stdout=lf, stderr=subprocess.STDOUT,
                           cwd=SDIR, env=env)
        rr = result(rl) or {}
        info = rr.get('renorm') or {}
        rec.update(N0_gap=info.get('gap'), N0_status=info.get('lp_status'), N0_cls=info.get('cls'))
    return rec


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('--par', type=int, default=6)
    ap.add_argument('--out', default=os.path.join(SDIR, 'tmp', 'pb'))
    a = ap.parse_args()
    specs = json.load(open(a.spec))
    with ThreadPoolExecutor(a.par) as ex:
        for rec in ex.map(lambda s: run(s, a.out), specs):
            print('PB ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
