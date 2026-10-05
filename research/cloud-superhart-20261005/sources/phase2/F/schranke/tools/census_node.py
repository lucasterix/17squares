"""e3-Zensus für einen Knoten als Rechenschritt des Baumtreibers (F/schranke/burns, 02.10.2026).
usage: source env.sh; python3 tools/census_node.py --fam FAM --id NID --classes NODE.json [--budget 25]
Ruft burns/src/e3/code/e3_minL.py (Kopie, nur gelesen) auf: FLOAT-Suche nach der kleinsten Seite L einer Konfiguration im
Knoten (Saat = Burns-Schatten der Familie), beste Konfiguration exakt nachgeprüft (exact_ok -> EXAKTE obere Schranke).
Ausgabe: 'RESULT {...}' mit best_L, L_minus_T, exact_ok und dem Pfad der Zensuszeile (für carve_step --census)."""
import os, sys, json, time, argparse, hashlib, subprocess, resource
SDIR = os.environ['S']; PY = os.environ['PY']
E3 = os.path.join(SDIR, 'burns', 'src', 'e3')
SHADOW = {'f10_c4': 'burns_f10c4_exact.json'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fam', required=True); ap.add_argument('--id', required=True); ap.add_argument('--classes', required=True)
    ap.add_argument('--budget', type=float, default=25)
    a = ap.parse_args()
    t0 = time.time()
    wd = os.path.join(SDIR, 'burns', 'tmp', 'census'); os.makedirs(wd, exist_ok=True)
    key = '%s_%s' % (a.fam, hashlib.sha256(a.id.encode()).hexdigest()[:16])
    nf = os.path.join(wd, key + '.nodes.json'); of = os.path.join(wd, key + '.jsonl')
    json.dump({a.id: json.load(open(a.classes))}, open(nf, 'w'))
    if os.path.exists(of):
        os.remove(of)
    sh = os.path.join(E3, 'data', SHADOW.get(a.fam, 'burns_f11c3_exact.json'))
    p = subprocess.run([PY, os.path.join(E3, 'code', 'e3_minL.py'), nf, a.id, sh, str(a.budget), of], capture_output=True, text=True,
                       timeout=a.budget * 6 + 120, cwd=os.path.join(E3, 'code'))
    rec = {}
    try:
        rec = json.loads(open(of).read().strip().splitlines()[-1])
    except Exception as e:
        rec = dict(error=repr(e)[:200], stderr=p.stderr[-300:])
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    out = dict(fam=a.fam, id=a.id, census=of, shadow=sh, best_L=rec.get('best_L'), L_minus_T=rec.get('L_minus_T'), exact_ok=rec.get('exact_ok'),
               error=rec.get('error'), cpu=round(ru.ru_utime + ru.ru_stime, 1), wall=round(time.time() - t0, 1))
    print('RESULT ' + json.dumps(out), flush=True)


if __name__ == '__main__':
    main()
