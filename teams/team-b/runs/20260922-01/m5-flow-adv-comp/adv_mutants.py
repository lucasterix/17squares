"""Task 5: negative controls for the producer's soundness tests.  Each mutant changes ONE bound of
the producer's code in the UNSAFE direction (a copy in a temporary directory; the producer's
directory is never touched), then runs
   T1 = producer test_lb_soundness.py,  T2 = producer test_dense_soundness.py,
   T3 = adversary harness adv_probe_producer.py (F1),  T4 = the same harness on row F13
and records which of them catch the mutant (exit code != 0 with an AssertionError).
Usage: python adv_mutants.py SRC_DIR WORK_DIR NPROC
"""
import sys, json, shutil, subprocess, time
from pathlib import Path
from multiprocessing import Pool

HERE = Path(__file__).resolve().parent
PRODFILES = ['certify_m5.py', 'certify_m6.py', 'certify_refined.py', 'certify_shave.py', 'certify_dense.py',
             'certify_dense2.py', 'test_lb_soundness.py', 'test_dense_soundness.py']

MUTANTS = [
    ('U0_none', None, None, None, 'control: unmodified copy'),
    ('U1_g_plus1pct', 'certify_m6.py', "    v = (W - 2 * u) / (W * W - 1)\n",
     "    v = (W - 2 * u) / (W * W - 1) * F(101, 100)\n", 'chord bound g 1% too large'),
    ('U2_mid_piece_min_corner', 'certify_m6.py',
     "    if kind == 'mid':\n        return g(wb, max(abs(e - llo), abs(a - lhi), abs(a - llo), abs(e - lhi)))",
     "    if kind == 'mid':\n        return g(wb, min(abs(e - llo), abs(a - lhi), abs(a - llo), abs(e - lhi)))",
     'middle piece uses the smallest corner offset'),
    ('U3_left_piece_left_end', 'certify_m6.py',
     "        if e <= llo and lhi < 1:\n            return min(g(2 * a, lhi - a), g(2 * e, lhi - e))",
     "        if e <= llo and lhi < 1:\n            return g(2 * a, lhi - a)",
     'monotone wall piece evaluated at the wrong endpoint'),
    ('U4_lRout_large', 'certify_m6.py', "    k['lRout'] = C.ell(R, wb_hi) / 2",
     "    k['lRout'] = C.ell(R, wd_lo) / 2", 'J-out radius from the wrong width (too large)'),
    ('U5_lRin_small', 'certify_m6.py', "    k['lRin'] = C.ell(R, wd_lo) / 2",
     "    k['lRin'] = C.ell(R, wb_hi) / 2", 'J-in radius from the wrong width (too small)'),
    ('U6_chain_b_plus_0.01', 'certify_shave.py',
     "    if bx[1][1] - bx[0][0] < K['b'] or bx[2][1] - bx[1][0] < K['b']:",
     "    if bx[1][1] - bx[0][0] < K['b'] + F(1, 100) or bx[2][1] - bx[1][0] < K['b'] + F(1, 100):",
     'chain gap b too large by 0.01 (shave/dense/dense2 tests)'),
    ('U7_dense_raise_either', 'certify_dense2.py', "        both = [(k in J and k + 1 in J) for J in Js]",
     "        both = [(k in J or k + 1 in J) for J in Js]", 'dense2: chord > R if ONE gap line in J'),
    ('U8_dense_gap_offbyone', 'certify_dense2.py', "            tot = K['H'] * a[k]\n            for i in range(len(Js)):\n                v = probe_lb",
     "            tot = K['H'] * a[min(k + 1, 6)]\n            for i in range(len(Js)):\n                v = probe_lb",
     'dense2: A count of the wrong gap'),
    ('U9_point_lb_min_offset', 'certify_refined.py',
     "    umax = max(abs(xhi - slo), abs(xlo - shi), abs(xhi - shi), abs(xlo - slo))",
     "    umax = min(abs(xhi - slo), abs(xlo - shi), abs(xhi - shi), abs(xlo - slo))",
     'probe bound with the smallest corner offset'),
    ('U10_midprobe_half_min', 'certify_shave.py', "        half = (bx[i2][1] - bx[i1][0]) / 2",
     "        half = max(F(0), (bx[i2][0] - bx[i1][1]) / 2)", 'midpoint probe: smallest pinned half-distance'),
    ('U11_line_A_plus1', 'certify_shave.py', "        tot = K['H'] * nA[L]\n",
     "        tot = K['H'] * (nA[L] + 1)\n", 'line budget counts one A square too many'),
    ('U12_probe_outside_gap', 'certify_dense.py',
     "        pts = [SH.cut(lo, hi, f.numerator, f.denominator) for f in FRACS]\n        assert all(lo < s < hi for s in pts)",
     "        pts = [SH.cut(lo - (hi - lo) / 4, hi, f.numerator, f.denominator) for f in FRACS]",
     'dense probes partly OUTSIDE the gap (A squares need not reach them)'),
    ('U13_point_lb_W_small', 'certify_refined.py', "    W = min(K['wb_hi'], 2 * xhi, 2 * (V - xlo))",
     "    W = min(K['wd_lo'], 2 * xhi, 2 * (V - xlo))", 'probe bound with the smallest width'),
    ('U14_H_as_1', 'certify_shave.py', "        tot = K['H'] * nA[L]\n", "        tot = nA[L]\n",
     'line budget uses H = 1 (only wrong for rows with H < 1, i.e. F6-F13)'),
    ('U15_midprobe_gap_loose', 'certify_refined.py',
     "        if K['LINT'][k][1] < lo and hi < K['LINT'][k + 1][0]:",
     "        if K['LINT'][k][0] - F(1, 5) < lo and hi < K['LINT'][k + 1][1] + F(1, 5):",
     'midpoint probe accepted although mu may lie outside the gap'),
]


def make(src, work, mut):
    name, fname, old, new, _ = mut
    d = Path(work) / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for f in PRODFILES:
        shutil.copy(Path(src) / f, d / f)
    if fname:
        t = (d / fname).read_text(encoding='utf-8')
        assert t.count(old) == 1, (name, t.count(old))
        (d / fname).write_text(t.replace(old, new), encoding='utf-8', newline='\n')
    return d


def runtest(args):
    name, d, label, cmd = args
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=3600)
        code, err, out = p.returncode, p.stderr, p.stdout
    except subprocess.TimeoutExpired:
        code, err, out = 'timeout', '', ''
    caught = code != 0 and 'AssertionError' in err
    return {'mutant': name, 'test': label, 'exit': code, 'caught': caught,
            'secs': round(time.time() - t0),
            'msg': (err.strip().splitlines()[-1][:300] if err.strip() else (out.strip().splitlines()[-1][:200] if out.strip() else ''))}


if __name__ == '__main__':
    src, work, nproc = sys.argv[1], sys.argv[2], int(sys.argv[3])
    only = sys.argv[4].split(',') if len(sys.argv) > 4 else None
    jobs = []
    for mut in MUTANTS:
        if only and mut[0] not in only:
            continue
        d = str(make(src, work, mut))
        jobs.append((mut[0], d, 'T1_test_lb_soundness', ['python', '-B', 'test_lb_soundness.py']))
        jobs.append((mut[0], d, 'T2_test_dense_soundness', ['python', '-B', 'test_dense_soundness.py']))
        jobs.append((mut[0], d, 'T3_adv_harness_F1', ['python', '-B', str(HERE / 'adv_probe_producer.py'), d, 'F1', '1500', '150']))
        jobs.append((mut[0], d, 'T4_adv_harness_F13', ['python', '-B', str(HERE / 'adv_probe_producer.py'), d, 'F13', '1500', '150']))
    res = []
    with Pool(nproc) as pool:
        for r in pool.imap_unordered(runtest, jobs):
            res.append(r)
            print(json.dumps(r), flush=True)
            (HERE / 'mutants.json').write_text(json.dumps(sorted(res, key=lambda x: (x['mutant'], x['test'])), indent=1) + '\n',
                                               encoding='utf-8', newline='\n')
    desc = {m[0]: m[4] for m in MUTANTS}
    tab = {}
    for r in res:
        tab.setdefault(r['mutant'], {})[r['test']] = r['caught']
    for mname in sorted(tab):
        print('%-26s %s   %s' % (mname, ' '.join('%s=%s' % (t[:2], 'CAUGHT' if v else 'missed') for t, v in sorted(tab[mname].items())), desc[mname]))
