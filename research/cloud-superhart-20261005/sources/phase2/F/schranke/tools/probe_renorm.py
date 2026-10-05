"""Umnormierung (SAT_FIX, tools/renorm.py) für entartete Kinder einer Teilungsprobe (F/schranke, 02.10.2026).
usage: source env.sh; python3 tools/probe_renorm.py OUTDIR [--par 3]
Für jedes Kind in OUTDIR (child_*_I0.log mit RESULT) mit |Lücke| < 1e-6: renorm.py auf seinen I0-Zustand, Ausgabe nach
OUTDIR (NODE_INIT_OUTDIR).  Ergebnis je Kind: Zeile 'RENORM {...}' mit Klasse/need/Lücke nach der Umnormierung.  NUMERISCH.
"""
import os, sys, json, glob, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--par', type=int, default=3)
    a = ap.parse_args()
    todo = []
    for lg in sorted(glob.glob(os.path.join(a.out, 'child_*_I0.log'))):
        rec = None
        for line in open(lg):
            if line.startswith('RESULT '):
                rec = json.loads(line[7:])
        if rec and abs(rec['gap']) < 1e-6 and rec.get('status') != 'excluded':
            todo.append(rec)

    def run(rec):
        st = rec['state_out']; nid = rec['id']
        log = os.path.join(a.out, 'renorm_%s_%s.log' % (rec['fam'], nid))
        if not os.path.exists(log) or 'RESULT' not in open(log).read():
            env = dict(os.environ, NODE_INIT_OUTDIR=a.out)
            with open(log, 'w') as lf:
                subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/renorm.py', st, '--rss_gb', '8'], stdout=lf,
                               stderr=subprocess.STDOUT, cwd=SDIR, env=env)
        r = None
        for line in open(log):
            if line.startswith('RESULT '):
                r = json.loads(line[7:])
        info = (r or {}).get('renorm') or {}
        return dict(id=nid, used=info.get('used'), cls=info.get('cls'), need=info.get('need'), gap=info.get('gap'),
                    cpu=(r or {}).get('cpu'))

    with ThreadPoolExecutor(a.par) as ex:
        for res in ex.map(run, todo):
            print('RENORM ' + json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
