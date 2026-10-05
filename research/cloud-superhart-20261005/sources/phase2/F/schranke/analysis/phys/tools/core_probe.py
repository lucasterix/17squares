"""Kern-Probe an vielen harten Knoten (F/schranke, 02.10.2026).  NUMERISCH (Ausschlüsse danach exakt prüfbar).

usage: source env.sh; python3 tools/core_probe.py SPEC.json --variants VAR.json [--par 8] [--out tmp/core]
SPEC: Liste von [FAM, RID, NID].  Je Knoten einmal der e3-Zensus (tools/census_node.py, 60 s: nächste echte Konfiguration
P), dann je Variante {"name", "cuts", "only"} (only: Klassennamen oder Präfixe 'mid*') das Profilkind um P
(tools/profile_child.py: nur diese Klassen auf die Bänder von P verengt) und node_init I0 (--warm support) vom letzten
LP-Zustand des Knotens; bei entartetem Start tools/renorm.py.  Frage: welche Klassengruppe muss zusammenhängend verengt
werden, damit das Kind um P schließt?  Zeilen 'CORE {...}' je (Knoten, Variante).
"""
import os, sys, json, subprocess, argparse, hashlib
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']


def result(log, key='RESULT '):
    r = None
    if os.path.exists(log):
        for line in open(log):
            if line.startswith(key):
                r = json.loads(line[len(key):])
    return r


def prep(spec, out):
    fam, rid, nid = spec
    tag = '%s_%s' % (fam, hashlib.sha256(nid.encode()).hexdigest()[:10])
    od = os.path.join(out, tag); os.makedirs(od, exist_ok=True)
    n = json.load(open(os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))))['nodes'][nid]
    cf = os.path.join(od, 'node.json'); json.dump(n['classes'], open(cf, 'w'))
    src = None
    for s in reversed(n.get('steps') or []):
        p = os.path.join(SDIR, 'state', '%s_%s_%s.pkl' % (fam, nid, s['tag']))
        if os.path.exists(p):
            src = p; break
    cen = result(os.path.join(od, 'census.log'))
    if cen is None:
        q = subprocess.run([PY, 'tools/census_node.py', '--fam', fam, '--id', nid, '--classes', cf, '--budget', '60'],
                           capture_output=True, text=True, cwd=SDIR)
        open(os.path.join(od, 'census.log'), 'w').write(q.stdout)
        cen = result(os.path.join(od, 'census.log'))
    return dict(fam=fam, rid=rid, nid=nid, tag=tag, od=od, cf=cf, src=src, gap=n.get('gap'), cen=cen)


def variant(nd, v):
    rec = dict(fam=nd['fam'], root=nd['rid'], id=nd['nid'], gap=nd['gap'], var=v['name'])
    cen = nd['cen'] or {}
    if nd['src'] is None or not cen.get('exact_ok'):
        rec.update(err='kein Zustand oder Zensus ohne exakte Konfiguration', census=cen); return rec
    rec['L_minus_T'] = round(cen['L_minus_T'], 4)
    pf = os.path.join(nd['od'], '%s.cls.json' % v['name'])
    q = subprocess.run([PY, 'tools/profile_child.py', '--classes', nd['cf'], '--census', cen['census'], '--shadow', cen['shadow'], '--out', pf,
                        '--cuts', v.get('cuts') or '11.8,20,28,36,41', '--only', v.get('only') or ''], capture_output=True, text=True, cwd=SDIR)
    prof = None
    for line in q.stdout.splitlines():
        if line.startswith('PROFILE '):
            prof = json.loads(line[8:])
    if not prof or prof.get('status') != 'ok':
        rec.update(err='Profil: %s' % (prof or q.stderr[-200:])); return rec
    rec['profile'] = prof['classes']
    env = dict(os.environ, NODE_INIT_OUTDIR=nd['od'])
    vid = 'CP_%s_%s' % (nd['tag'], v['name'])
    log = os.path.join(nd['od'], 'child_%s_I0.log' % v['name'])
    if not result(log):
        with open(log, 'w') as lf:
            subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/node_init.py', '--fam', nd['fam'], '--id', vid, '--classes', pf,
                            '--from', nd['src'], '--warm', 'support', '--rss_gb', '10'], stdout=lf, stderr=subprocess.STDOUT, cwd=SDIR, env=env)
    r = result(log) or {}
    rec.update(status=r.get('status'), I0=r.get('gap'), cpu=r.get('cpu'), state=r.get('state_out'))
    if r and r.get('status') != 'excluded' and r.get('gap') is not None and abs(r['gap']) < 1e-6:
        rl = os.path.join(nd['od'], 'renorm_%s.log' % v['name'])
        if not result(rl):
            with open(rl, 'w') as lf:
                subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/renorm.py', r['state_out'], '--rss_gb', '10'], stdout=lf,
                               stderr=subprocess.STDOUT, cwd=SDIR, env=env)
        info = ((result(rl) or {}).get('renorm') or {})
        rec.update(N0=info.get('gap'), N0_status=info.get('lp_status'), N0_cls=info.get('cls'))
    return rec


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('--variants', required=True)
    ap.add_argument('--par', type=int, default=8); ap.add_argument('--out', default=os.path.join(SDIR, 'tmp', 'core'))
    a = ap.parse_args()
    specs = json.load(open(a.spec)); vars_ = json.load(open(a.variants))
    with ThreadPoolExecutor(a.par) as ex:
        nodes = list(ex.map(lambda s: prep(s, a.out), specs))
        for nd in nodes:
            c = nd['cen'] or {}
            print('CENSUS ' + json.dumps(dict(fam=nd['fam'], id=nd['nid'], gap=nd['gap'], L_minus_T=c.get('L_minus_T'), exact_ok=c.get('exact_ok'))), flush=True)
        jobs = [(nd, v) for v in vars_ for nd in nodes]
        for rec in ex.map(lambda t: variant(*t), jobs):
            print('CORE ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
