"""cert_drive_rev.py -- BOOKKEEPING ONLY (not part of the certificate; the ledger checks the shard files).
Same shard protocol as cert/pf_run_ck.py (it calls the hash-pinned cert/p3fold_ck.py with identical
arguments and file names), but it walks the checkpoint children of a shard in REVERSE order, so that two
drivers (one pf_run_ck.py, one cert_drive_rev.py) can share one large root without running the same shard
at the same time.  Existing PASS / CHECKPOINT files are reused, exactly as in pf_run_ck.py.
usage: python3 cert_drive_rev.py MANIFEST.json [BUDGET]"""
import json, sys, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, 'cert')
sys.path.insert(0, CERT)
from pf_run_ck import nroots, shard_file, pstr, load      # noqa: E402  (hash-pinned copy; naming only)


def close(man, env, budget, box, r, p, log):
    f = shard_file(box, r, p)
    J = load(f)
    if J is None:
        cmd = ['perl', '-e', 'alarm shift; exec @ARGV', str(int(budget) + 200), '/opt/homebrew/bin/python3',
               'p3fold_ck.py', box, str(man['minexp']), f, str(man.get('maxnodes', 10 ** 9)), man['tmin'], 'v',
               str(r), pstr(p) if p else '-']
        e2 = dict(env); e2['PF_BUDGET'] = str(budget)
        pr = subprocess.run(cmd, cwd=CERT, env=e2, capture_output=True, text=True)
        line = [l for l in pr.stdout.splitlines() if l.startswith('P3FOLD')]
        log('%s r%d p%s %s' % (box, r, pstr(p), line[-1][:160] if line else 'NO RESULT rc=%d' % pr.returncode))
        J = load(f)
        if J is None:
            return False
    st = str(J.get('status', ''))
    if st.startswith('PASS') and J.get('n_leaves') == 0:
        return True
    if st.startswith('CHECKPOINT') and J.get('n_leaves') == 0:
        ok = True
        for q in reversed(J['checkpoint']):
            ok = close(man, env, budget, box, r, tuple(q), log) and ok
        return ok
    return False


if __name__ == '__main__':
    man = json.load(open(sys.argv[1]))
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 1100.0
    env = dict(os.environ); env['PF_ADAPTIVE'] = '1' if man.get('adaptive') else '0'
    log = lambda m: print(m, flush=True)
    allok = True
    for box in man['boxes']:
        for r in man.get('roots', {}).get(box, range(nroots(box))):
            ok = close(man, env, budget, box, r, (), log)
            log('CLOSED %s r%d %s' % (box, r, ok))
            allok = allok and ok
    print('DRIVE_REV', 'ALL CLOSED' if allok else 'NOT ALL CLOSED', flush=True)
