"""Frontkarte der superharten Bäume (F/schranke, 05.10.2026, 13:15; Analyse auf Nutzerauftrag).  Nur lesend gegenüber den Bäumen.

Je offenem Knoten (pending/running) von f9_c4 r.0, f10_c3 r.1, f10_c3 r.2 (Mac-Spiegel der s17-Bäume): letzte Lücke, entartet?,
Tiefe, Klassenbreiten, dazu e3-Zensus (tools/census_node.py, FLOAT-Suche nach dem kleinsten L einer Konfiguration im Knoten,
beste Konfiguration exakt nachgeprüft) -> L - T.  Ausgabe: frontier_census.jsonl (eine Zeile je Knoten).  NUMERISCH.
usage: source env.sh; python3 analysis/superhart2/frontier_census.py [--par 2] [--budget 30]
"""
import os, sys, json, math, subprocess, argparse, time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
M = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke'
OUT = os.path.join(M, 'analysis', 'superhart2')
TREES = [('ft_f10_c3r2', 'f10_c3', 'r.2'), ('ft_f10_c3r1', 'f10_c3', 'r.1'), ('ft_f9_c4', 'f9_c4', 'r.0')]   # f10_c3 zuerst


def kd(k):
    return math.degrees(2 * math.atan(k / 6000.0))


def one(job, budget):
    ft, fam, nid, nd = job
    cf = os.path.join(OUT, 'cls', '%s_%s.json' % (fam, nid)); os.makedirs(os.path.dirname(cf), exist_ok=True)
    json.dump(nd['classes'], open(cf, 'w'))
    t0 = time.time()
    p = subprocess.run([os.environ['PY'], 'tools/census_node.py', '--fam', fam, '--id', nid, '--classes', cf, '--budget', str(budget)],
                       capture_output=True, text=True, cwd=M)
    rec = {}
    for l in p.stdout.splitlines():
        if l.startswith('RESULT '):
            rec = json.loads(l[7:])
    gaps = [s.get('gap') for s in nd.get('steps', []) if s.get('gap') is not None]
    widths = [dict(name=c['name'], n=c['n'], dx=float(F(c['box'][1]) - F(c['box'][0])), dy=float(F(c['box'][3]) - F(c['box'][2])),
                   dt=round(kd(c['k1']) - kd(c['k0']), 2)) for c in nd['classes']]
    out = dict(tree=ft, fam=fam, id=nid, depth=nd['depth'], status=nd['status'], gap=gaps[-1] if gaps else None, steps=len(gaps),
               degenerate=bool(gaps) and abs(gaps[-1]) < 1e-6, L_minus_T=rec.get('L_minus_T'), exact_ok=rec.get('exact_ok'),
               census_err=rec.get('error'), wall=round(time.time() - t0, 1), classes=widths)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--par', type=int, default=2); ap.add_argument('--budget', type=float, default=30)
    a = ap.parse_args()
    done = set()
    of = os.path.join(OUT, 'frontier_census.jsonl')
    if os.path.exists(of):
        for l in open(of):
            r = json.loads(l); done.add((r['fam'], r['id']))
    jobs = []
    for ft, fam, rid in TREES:
        t = json.load(open(os.path.join(M, ft, 'state', 'tree_%s_%s.json' % (fam, rid))))
        for nid, nd in t['nodes'].items():
            if nd['status'] in ('pending', 'running') and (fam, nid) not in done:
                jobs.append((ft, fam, nid, nd))
    print('Knoten:', len(jobs), flush=True)
    with ThreadPoolExecutor(a.par) as ex, open(of, 'a') as fo:
        for r in ex.map(lambda j: one(j, a.budget), jobs):
            fo.write(json.dumps(r) + '\n'); fo.flush()
            print(r['fam'], r['id'], r['gap'], r['L_minus_T'], flush=True)


if __name__ == '__main__':
    main()
