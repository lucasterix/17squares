"""Runden-Probe: Regel-CG-Runden auf den Kindern einer Teilungsprobe (F/schranke, 02.10.2026).
usage: source env.sh; python3 tools/probe_rounds.py OUTDIR PREFIX [PREFIX ...] [--rounds 2] [--par 4]
Für jedes Kind in OUTDIR, dessen Name mit einem PREFIX beginnt (z. B. r.0.5.3.1.p0): Startzustand N0 (falls umnormiert),
sonst I0; dann bis zu --rounds Runden rulecg.py (wie im Baum: PR, 300 Punkte, 300 Regeln, Zeitbudget 7200 s), Ausgabe
nach OUTDIR (NODE_INIT_OUTDIR).  Ergebnis je Kind: Zeile 'ROUNDS {...}' mit der Lückenfolge.  NUMERISCH.
"""
import os, sys, json, glob, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']


def result(log):
    r = None
    if os.path.exists(log):
        for line in open(log):
            if line.startswith('RESULT '):
                r = json.loads(line[7:])
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('prefix', nargs='+')
    ap.add_argument('--rounds', type=int, default=2); ap.add_argument('--par', type=int, default=4)
    a = ap.parse_args()
    kids = []
    for lg in sorted(glob.glob(os.path.join(a.out, 'child_*_I0.log'))):
        r = result(lg)
        if not r or r.get('status') == 'excluded':
            continue
        if any(r['id'].startswith(p) for p in a.prefix):
            kids.append(r)

    def run(r):
        fam, nid = r['fam'], r['id']
        n0 = os.path.join(a.out, '%s_%s_N0.pkl' % (fam, nid))
        prev = n0 if os.path.exists(n0) else r['state_out']
        seq = [('N0' if prev == n0 else 'I0', None)]
        rr = result(os.path.join(a.out, 'renorm_%s_%s.log' % (fam, nid)))
        g0 = ((rr or {}).get('renorm') or {}).get('gap') if prev == n0 else r['gap']
        seq = [(seq[0][0], g0)]
        env = dict(os.environ, NODE_INIT_OUTDIR=a.out)
        for k in range(1, a.rounds + 1):
            tag = 'PR%d' % k; out = os.path.join(a.out, '%s_%s_%s.pkl' % (fam, nid, tag))
            log = os.path.join(a.out, 'round_%s_%s_%s.log' % (fam, nid, tag))
            if not os.path.exists(out):
                with open(log, 'w') as lf:
                    subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/rulecg.py', prev, tag, '--variant', 'PR', '--npts', '300',
                                    '--nrules', '300', '--tbudget', '7200', '--rss_gb', '8'], stdout=lf, stderr=subprocess.STDOUT, cwd=SDIR, env=env)
            q = result(log)
            if not q or not os.path.exists(out):
                seq.append((tag, None)); break
            seq.append((tag, q.get('gap')))
            prev = out
            if q.get('status') == 'excluded':
                break
        return dict(id=nid, seq=[(t, round(g, 4) if g is not None else None) for t, g in seq])

    with ThreadPoolExecutor(a.par) as ex:
        for res in ex.map(run, kids):
            print('ROUNDS ' + json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
