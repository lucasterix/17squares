"""Negative controls for the adversary's OWN self-test (adv_selftest.py).
Each ADV_MUTANT patches adv_box in an unsafe direction (see adv_selftest.py); the self-test must
fail with an AssertionError.  Also runs the unmutated control, which must pass.
Usage: python adv_selftest_mutants.py ROW NA NB SEED NPROC
Writes selftest_mutants.json (LF line endings)."""
import sys, os, json, time, subprocess
from pathlib import Path
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
MUTS = ['', 'G_plus1pct', 'wall_left_end', 'mid_min_corner', 'lRout_large', 'chain_b_plus',
        'dense_raise_either']


def run(args):
    mut, row, na, nb, seed = args
    env = dict(os.environ)
    env['ADV_MUTANT'] = mut
    t0 = time.time()
    p = subprocess.run([sys.executable, str(HERE / 'adv_selftest.py'), row, na, nb, seed],
                       cwd=str(HERE), env=env, capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().splitlines()
    last = out[-1] if out else ''
    caught = p.returncode != 0 and 'AssertionError' in (p.stdout + p.stderr)
    return {'mutant': mut or 'NONE', 'row': row, 'exit': p.returncode, 'caught': caught,
            'secs': round(time.time() - t0), 'msg': last[:300]}


if __name__ == '__main__':
    row, na, nb, seed, nproc = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
    with Pool(nproc) as pool:
        res = pool.map(run, [(m, row, na, nb, seed) for m in MUTS])
    for r in res:
        print(json.dumps(r), flush=True)
    ok = res[0]['exit'] == 0 and all(r['caught'] for r in res[1:])
    print('SELFTEST CONTROLS', 'OK' if ok else 'FAILED', '(control passes, every mutant caught)' if ok else '')
    with open(HERE / ('selftest_mutants_%s.json' % row), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
