"""c1-blind-search worker (calibration and campaign).  Resumable, append-only, budget-capped.

usage: worker.py --tag T --n N --rec R --widx k --nw W [--maxchains M] [--maxhops H] [--maxfail F]
Seeds: seed(k) = seedbase + widx + k*nw  (k = 0,1,2,...); resumes after the last seed in its own JSONL.
Every chain: E1-blind start (mode = START_MODES[seed % 4]) -> MBH -> polish (+descent filter for new keys).
Writes: C/runs/<tag>_w<k>.jsonl (one line per chain), C/budget/<tag>_w<k>.json (cpu seconds, counters),
        C/catalogue.jsonl (n=17 only; distinct descent-stable minima L<4.75, locked append),
        C/STATUS.md (aggregate, atomic replace).  Stops when total CPU over C/budget/*.json >= BUDGET_H,
        when C/STOP exists, or on a float-feasible L < U - 1e-9 (then ALERT file + exact admission + STOP).
"""
import argparse
import fcntl
import glob
import json
import os
import sys
import time
import hashlib
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import mbh_chain, compress_chain, START_MODES  # noqa: E402
from polish import polish_robust, descent_filter, key, tilts, dilate  # noqa: E402
from core import sep_min, normalize  # noqa: E402
from admit import admit, compare_U, recheck_cert  # noqa: E402

CDIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C'
ALERT = os.environ.get('C1_ALERT_PATH', '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/ALERT_CANDIDATE_BELOW_U.md')
STOPF = os.environ.get('C1_STOP_PATH', '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/STOP')
U = float(os.environ.get('C1_U_OVERRIDE', '4.675530093604550951634'))  # override ONLY for alert-path unit tests
BUDGET_H = float(os.environ.get('C1_BUDGET_H', '50.0'))  # hard total CPU-h cap; 200 approved by the user on 26 Sep 2026 (phase c)
CAT_MAX_VARIANTS = 5      # per basin id (L 1e-7 + tilts>2deg at 1deg)
CAT_MAX_PER_L = 50        # per L value (1e-7): caps loose-square/rattler variant bloat (e.g. Burns)


def total_cpu_s():
    tot = 0.0
    for f in glob.glob(os.path.join(CDIR, 'budget', '*.json')):
        try:
            tot += json.load(open(f)).get('cpu_s', 0.0)
        except Exception:
            pass
    return tot


def atomic_write(path, text):
    tmp = path + '.tmp%d' % os.getpid()
    with open(tmp, 'w') as f:
        f.write(text)
    os.replace(tmp, path)


def write_status(ncat=None):
    rows = []
    for f in sorted(glob.glob(os.path.join(CDIR, 'budget', '*.json'))):
        try:
            rows.append((os.path.basename(f)[:-5], json.load(open(f))))
        except Exception:
            pass
    tot = sum(r.get('cpu_s', 0.0) for _, r in rows)
    if ncat is None:
        ncat = 0
        try:
            with open(os.path.join(CDIR, 'catalogue.jsonl')) as f:
                ncat = sum(1 for _ in f)
        except Exception:
            pass
    lines = ['# STATUS c1-blind-search (auto-refreshed by workers)', '',
             'updated: %s' % time.strftime('%Y-%m-%d %H:%M:%S'),
             'total CPU used: %.2f h of %.1f h hard budget (includes calibration)' % (tot / 3600, BUDGET_H),
             'catalogue.jsonl entries (n=17, distinct descent-stable minima L<4.75): %d' % ncat, '',
             '| worker | n | chains | hits (rec/E1) | best L (polished) | CPU h | state |', '|---|---|---|---|---|---|---|']
    for name, r in rows:
        lines.append('| %s | %s | %s | %s | %s | %.3f | %s |' % (name, r.get('n', '-'), r.get('chains', '-'), r.get('hits', '-'),
                                                             ('%.12f' % r['best']) if r.get('best') else '-', r.get('cpu_s', 0) / 3600, r.get('state', '-')))
    tot17 = sum(r.get('chains', 0) for _, r in rows if r.get('n') == 17)
    hit17 = sum(r.get('hits', 0) for _, r in rows if r.get('n') == 17)
    b17 = min([r['best'] for _, r in rows if r.get('n') == 17 and r.get('best')] or [float('nan')])
    lines += ['', 'n=17 totals: chains %d, E1 hits %d, best polished L %.15f (U = %.15f)' % (tot17, hit17, b17, U)]
    if os.path.exists(ALERT):
        lines += ['', '**ALERT FILE PRESENT: %s**' % ALERT]
    atomic_write(os.path.join(CDIR, 'STATUS.md'), '\n'.join(lines) + '\n')
    bl = ['# BUDGET c1-blind-search (auto-refreshed by workers)', '',
          'HARD TOTAL BUDGET: %.0f CPU-hours including calibration, tests and interactive work.' % BUDGET_H,
          'Mechanism: every worker adds its process CPU time (time.process_time) to C/budget/<worker>.json after every chain;',
          'before starting a chain each worker sums all C/budget/*.json and stops itself when the sum >= budget (also on C/STOP or ALERT).',
          'CPU of a chain interrupted by kill is not booked; budget/interactive_w0.json carries a generous allowance for that and for tests.',
          '', 'snapshot %s: total %.3f CPU-h used, %.3f CPU-h left' % (time.strftime('%Y-%m-%d %H:%M:%S'), tot / 3600, BUDGET_H - tot / 3600), '',
          '| account | CPU h | chains | state |', '|---|---|---|---|']
    for name, r in rows:
        bl.append('| %s | %.3f | %s | %s |' % (name, r.get('cpu_s', 0.0) / 3600, r.get('chains', 0), r.get('state', '')))
    atomic_write(os.path.join(CDIR, 'BUDGET.md'), '\n'.join(bl) + '\n')


class Catalogue:
    def __init__(self, path):
        self.path = path
        self.lock = path + '.lock'
        self.keys = set()
        self.basin_count = {}
        self.L_count = {}
        self.nlines = 0
        self.pos = 0
        self.refresh()

    def _ingest(self, line):
        try:
            d = json.loads(line)
        except Exception:
            return
        self.keys.add(d['dedup'])
        self.basin_count[d['basin']] = self.basin_count.get(d['basin'], 0) + 1
        lk = '%.7f' % d['L']
        self.L_count[lk] = self.L_count.get(lk, 0) + 1
        self.nlines += 1

    def refresh(self):
        if not os.path.exists(self.path):
            return
        with open(self.path) as f:
            f.seek(self.pos)
            for line in f:
                self._ingest(line)
            self.pos = f.tell()

    def add(self, entry):
        with open(self.lock, 'a') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            self.refresh()
            if (entry['dedup'] in self.keys or self.basin_count.get(entry['basin'], 0) >= CAT_MAX_VARIANTS
                    or self.L_count.get('%.7f' % entry['L'], 0) >= CAT_MAX_PER_L):
                fcntl.flock(lk, fcntl.LOCK_UN)
                return False
            with open(self.path, 'a') as f:
                f.write(json.dumps(entry) + '\n')
            self.refresh()
            fcntl.flock(lk, fcntl.LOCK_UN)
        return True


def basin_id(X, n, L):
    tau, _ = tilts(X, n)
    return '%.7f|' % L + ','.join('%d' % round(x) for x in sorted(tau) if x > 2.0)


def strict_float_feasible(X, n, fac):
    """dilate positions by (1+fac), then add an explicit 1e-12 margin on every wall (removes pure rounding
    at the walls); returns (ok, Z, side).  ok iff every pair gap >= 0 and every wall slack >= 0 in float."""
    Z, Lz = dilate(X, n, 1.0 + fac)
    Z = Z.copy()
    Z[:2 * n] += 1e-12
    Lz = Lz + 2e-12
    return bool(sep_min(Z, n, Lz) >= 0.0), Z, Lz


def alert(X, n, L, info):
    """float-feasible side < U - 1e-9: write ALERT, try exact admission, create STOP."""
    Lx, cert = admit(X, n)
    verdict = compare_U(Lx)
    rc = recheck_cert(cert, n)[0] if Lx is not None else None
    txt = ['# ALERT: candidate below U (c1-blind-search)', '', 'time: %s' % time.strftime('%Y-%m-%d %H:%M:%S'),
           'float side L = %.15f, U = %.15f, L - U = %.3e' % (L, U, L - U), 'info: %s' % json.dumps(info),
           'exact admission: verdict %s, L_exact float %.18f, octagon recheck %s' % (verdict, float(Lx) if Lx is not None else float('nan'), rc),
           '', '## coordinates (x, y, theta rad)', '```', json.dumps(np.asarray(X).tolist()), '```', '', '## admission certificate', '```', json.dumps(cert), '```']
    with open(ALERT, 'a') as f:
        f.write('\n'.join(txt) + '\n\n')
    open(STOPF, 'w').write('alert %s\n' % time.strftime('%Y-%m-%d %H:%M:%S'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', required=True)
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--rec', type=float, required=True)
    ap.add_argument('--hittol', type=float, default=1e-6)
    ap.add_argument('--widx', type=int, default=0)
    ap.add_argument('--nw', type=int, default=1)
    ap.add_argument('--seedbase', type=int, default=0)
    ap.add_argument('--maxchains', type=int, default=10 ** 9)
    ap.add_argument('--maxhops', type=int, default=40000)
    ap.add_argument('--maxfail', type=int, default=800)
    ap.add_argument('--dL', type=float, default=1e-5)
    ap.add_argument('--walltime', type=float, default=1e9)
    ap.add_argument('--polishbelow', type=float, default=None)
    ap.add_argument('--engine', default='v1', choices=['v1', 'v2', 'mix', 'mix3'])
    a = ap.parse_args()
    n = a.n
    name = '%s_w%d' % (a.tag, a.widx)
    runf = os.path.join(CDIR, 'runs', name + '.jsonl')
    budf = os.path.join(CDIR, 'budget', name + '.json')
    done_seeds = set()
    st = dict(n=n, chains=0, hits=0, best=None, cpu_s=0.0, state='running', tag=a.tag)
    if os.path.exists(budf):
        st.update(json.load(open(budf)))
        st['state'] = 'running'
    if os.path.exists(runf):
        with open(runf) as f:
            for line in f:
                try:
                    done_seeds.add(json.loads(line)['seed'])
                except Exception:
                    pass
    cpu0 = st['cpu_s']
    p0 = time.process_time()
    t0 = time.time()
    cat = Catalogue(os.path.join(CDIR, 'catalogue.jsonl')) if n == 17 else None
    polish_below = a.polishbelow if a.polishbelow is not None else (4.75 if n == 17 else a.rec + 1e-3)
    seen_coarse = {}
    k = 0
    reason = 'maxchains'
    while st['chains'] < a.maxchains:
        seed = a.seedbase + a.widx + k * a.nw
        k += 1
        if seed in done_seeds:
            continue
        if os.path.exists(STOPF):
            reason = 'STOP file'
            break
        if total_cpu_s() >= BUDGET_H * 3600:
            reason = 'budget exhausted'
            break
        if time.time() - t0 > a.walltime:
            reason = 'walltime'
            break
        rng = np.random.default_rng(seed)
        kidx = (seed - a.seedbase - a.widx) // a.nw
        mode = START_MODES[kidx % 4]
        c0 = time.process_time()
        rec = dict(seed=seed, n=n, mode=mode)
        try:
            if a.engine == 'mix':
                eng = 'v1' if (kidx // 4) % 2 == 0 else 'v2'
            elif a.engine == 'mix3':  # 25% v1, 75% v2; every block of 4 chains covers the 4 start modes
                eng = 'v1' if (kidx // 4) % 4 == 0 else 'v2'
            else:
                eng = a.engine
            rec['engine'] = eng
            pathrec = []
            recfun = (lambda X_, L_: pathrec.append((float(L_), np.asarray(X_).tolist()))) if n == 17 else None
            if eng == 'v1':
                r = mbh_chain(n, rng, mode, 1.3 * np.sqrt(n) + 0.5, a.maxhops, a.maxfail, dL=a.dL,
                              stop_below=(U - 1e-9) if n == 17 else None, record=recfun, Lrec=4.70)
            else:
                r = compress_chain(n, rng, mode, 1.3 * np.sqrt(n) + 0.5, a.maxhops, a.maxfail, dL=a.dL,
                                   stop_below=(U - 1e-9) if n == 17 else None, record=recfun, Lrec=4.70)
            if pathrec:
                with open(runf.replace('.jsonl', '_path.jsonl'), 'a') as fp:
                    for (Lq, Xq) in pathrec:
                        fp.write(json.dumps(dict(seed=seed, engine=eng, mode=mode, Lsq=Lq, X=Xq)) + '\n')
                rec['npath'] = len(pathrec)
            if eng == 'v2':
                rec.update(Lcomp=float(r['Lcomp']), stages=r['stages'])
            rec.update(Lsq=float(r['L']), Lstart=float(r['Lstart']), hops=r['hops'], acc=r['acc'])
            Lsq = r['L']
            if n == 17 and Lsq < U - 1e-9:
                # rule 8 on the raw squeezed configuration: strict float SAT after tiny dilation
                for fac in (1e-9, 1e-8):
                    okf, Z, Lz = strict_float_feasible(r['X'], n, fac)
                    if Lz < U - 1e-9 and okf:
                        alert(Z, n, Lz, dict(seed=seed, mode=mode, worker=name, stage='squeeze'))
                        rec['ALERT'] = True
                        break
            do_pol = Lsq < polish_below
            ck = None
            if do_pol and n == 17 and Lsq > U + 1e-4:
                tau, _ = tilts(r['X'], n)
                ck = '%.4f|' % Lsq + ','.join('%d' % round(x) for x in sorted(tau) if x > 2.0)
                if seen_coarse.get(ck, 0) >= 3:
                    do_pol = False
                    rec['skip'] = 'coarse-dup'
            if do_pol:
                out = polish_robust(r['X'], n)
                Lp = out['L']
                rec.update(Lpol=Lp, maxover=out['maxover'])
                if ck is not None:
                    seen_coarse[ck] = seen_coarse.get(ck, 0) + 1
                if out['maxover'] < 1e-11:
                    kk = key(out['X'], n, Lp)
                    dd = '%.7f|%s|%s' % (Lp, ','.join('%.1f' % x for x in kk['tilt_multiset']), kk['graph'])
                    new = (cat is not None and Lp < 4.75 and dd not in cat.keys)
                    if new or (n != 17 and abs(Lp - a.rec) < 1e-3) or (n == 17 and Lp < U + 1e-4):
                        out, nimp, stable = descent_filter(out['X'], n, np.random.default_rng(seed + 12345), K=(4 if Lp < 4.70 else 2))
                        Lp = out['L']
                        kk = key(out['X'], n, Lp)
                        dd = '%.7f|%s|%s' % (Lp, ','.join('%.1f' % x for x in kk['tilt_multiset']), kk['graph'])
                        rec.update(Lpol=Lp, maxover=out['maxover'], nimp=nimp, stable=stable)
                    rec.update(tilts=kk['tilt_multiset'], graph=kk['graph'])
                    hit = abs(Lp - a.rec) < a.hittol
                    rec['hit'] = bool(hit)
                    if hit:
                        st['hits'] += 1
                    if st['best'] is None or Lp < st['best']:
                        st['best'] = Lp
                    if n == 17:
                        # rule 8: strict float feasibility after (1+1e-9) dilation, side < U - 1e-9
                        okf, Z, Lz = strict_float_feasible(out['X'], n, 1e-9)
                        if Lz < U - 1e-9 and okf:
                            alert(Z, n, Lz, dict(seed=seed, mode=mode, worker=name))
                            rec['ALERT'] = True
                        if Lp < 4.75 and out['maxover'] < 1e-11 and rec.get('stable', True):
                            entry = dict(L=Lp, dedup=dd, basin=basin_id(out['X'], n, Lp), tilt_multiset=kk['tilt_multiset'],
                                         graph=kk['graph'], ncontact=kk['ncontact'], nwall=kk['nwall'], seed=seed, mode=mode,
                                         worker=name, stable=bool(rec.get('stable', False)), X=np.asarray(out['X']).tolist())
                            if cat.add(entry):
                                rec['cat_new'] = True
                if Lsq < U - 1e-9 and n == 17 and not rec.get('ALERT'):
                    rec['squeeze_below_U_false_alarm'] = True
            if a.n != 17 and rec.get('hit'):
                rec['X'] = np.asarray(out['X']).tolist()
        except Exception as e:
            rec['err'] = repr(e)[:300]
        rec['cpu'] = time.process_time() - c0
        with open(runf, 'a') as f:
            f.write(json.dumps(rec) + '\n')
        st['chains'] += 1
        st['cpu_s'] = cpu0 + (time.process_time() - p0)
        st['updated'] = time.time()
        atomic_write(budf, json.dumps(st))
        try:
            if cat is not None:
                cat.refresh()
            write_status(cat.nlines if cat is not None else None)
        except Exception:
            pass
        if rec.get('ALERT'):
            reason = 'ALERT'
            break
    st['state'] = 'stopped: ' + reason
    st['cpu_s'] = cpu0 + (time.process_time() - p0)
    atomic_write(budf, json.dumps(st))
    write_status()


if __name__ == '__main__':
    main()
