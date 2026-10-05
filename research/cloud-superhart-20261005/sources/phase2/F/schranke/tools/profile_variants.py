"""Profil-Varianten: welche Klassen und welche Bandgrenzen müssen gleichzeitig verengt werden? (F/schranke, 02.10.2026)

usage: source env.sh; python3 tools/profile_variants.py --dir DIR --fam FAM --from STATE.pkl --variants JSON --out OUT [--par 6]
DIR enthält node.json (Klassen des Knotens) und census.jsonl (e3-Zensus, nächste echte Konfiguration).  Je Variante
{"name": .., "cuts": "20", "only": "corner,mid"} baut tools/profile_child.py das Profilkind (nur die Klassen aus 'only'
verengt, Bandgrenzen 'cuts'), node_init (--warm support, --from STATE) wertet es aus; bei entartetem Start (Lücke 0)
zusätzlich tools/renorm.py.  Zeile 'PV {...}' je Variante.  NUMERISCH (Ausschlüsse danach exakt prüfbar).
"""
import os, sys, json, subprocess, argparse
from concurrent.futures import ThreadPoolExecutor
SDIR = os.environ['S']; PY = os.environ['PY']
SHADOW = {'f10_c4': 'burns_f10c4_exact.json'}


def result(log):
    r = None
    if os.path.exists(log):
        for line in open(log):
            if line.startswith('RESULT '):
                r = json.loads(line[7:])
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True); ap.add_argument('--fam', required=True); ap.add_argument('--from', dest='src', required=True)
    ap.add_argument('--variants', required=True); ap.add_argument('--out', required=True); ap.add_argument('--par', type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sh = os.path.join(SDIR, 'burns', 'src', 'e3', 'data', SHADOW.get(a.fam, 'burns_f11c3_exact.json'))
    env = dict(os.environ, NODE_INIT_OUTDIR=a.out)

    def run(v):
        name = v['name']; cf = os.path.join(a.out, '%s.cls.json' % name)
        q = subprocess.run([PY, 'tools/profile_child.py', '--classes', os.path.join(a.dir, 'node.json'), '--census', os.path.join(a.dir, 'census.jsonl'),
                            '--shadow', sh, '--out', cf, '--cuts', v.get('cuts', '11.8,20,28,36,41'), '--only', v.get('only', '')],
                           capture_output=True, text=True, cwd=SDIR)
        prof = None
        for line in q.stdout.splitlines():
            if line.startswith('PROFILE '):
                prof = json.loads(line[8:])
        if not prof or prof.get('status') != 'ok':
            return dict(name=name, err=(prof or q.stderr[-300:]))
        log = os.path.join(a.out, 'child_%s_%s_I0.log' % (a.fam, name))
        with open(log, 'w') as lf:
            subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/node_init.py', '--fam', a.fam, '--id', name, '--classes', cf,
                            '--from', a.src, '--warm', 'support', '--rss_gb', '10'], stdout=lf, stderr=subprocess.STDOUT, cwd=SDIR, env=env)
        r = result(log) or {}
        rec = dict(name=name, cuts=v.get('cuts'), only=v.get('only'), profile=prof['classes'], status=r.get('status'), I0=r.get('gap'),
                   M_first=r.get('M_first'), cpu=r.get('cpu'))
        if r and r.get('status') != 'excluded' and r.get('gap') is not None and abs(r['gap']) < 1e-6:
            rl = os.path.join(a.out, 'renorm_%s_%s.log' % (a.fam, name))
            with open(rl, 'w') as lf:
                subprocess.run(['nice', '-n', '5', '/usr/bin/time', '-v', PY, 'tools/renorm.py', r['state_out'], '--rss_gb', '10'], stdout=lf,
                               stderr=subprocess.STDOUT, cwd=SDIR, env=env)
            info = ((result(rl) or {}).get('renorm') or {})
            rec.update(N0=info.get('gap'), N0_status=info.get('lp_status'), N0_cls=info.get('cls'))
        return rec

    with ThreadPoolExecutor(a.par) as ex:
        for rec in ex.map(run, json.loads(open(a.variants).read())):
            print('PV ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
