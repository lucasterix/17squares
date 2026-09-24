"""bit-audit (Team B, B-20260924-010 rev 5): supplementary exact measurement of
coefficient and isolation sizes in the ADMITTED Q4 implementation.

Evidence level: exact arithmetic on random instances.  This is a consistency
check of the symbolic certificate (bitsize_symbolic.py), not a proof and not a
worst-case measurement.  No solver run is claimed; only its row construction,
the per-pair Cramer/gcd reduction and the per-pair root isolation, sorting and
sampling are exercised, exactly as in solver.solve.

Inputs: solver.py and rational_poly.py are read with the read-only command
  git show 7779d0f26cb2f0a8c578b6d823f6617a53743751:research/master/free-square-q4-v2-20260924/<file>
and their sha256 is verified before use (81d4ea3d..., 67f6bb1e...).  Nothing is
written outside this directory; no bytecode is written.

Checks (explicit raises):
  E1  every input numerator/denominator has bit length <= B;
  E2  num = t2*det - t0*nx - t1*ny is divisible by 1+q^2, P4 = num/(1+q^2)
      has degree <= 4 and primitive integer coefficients of bit length
      <= 16B+6 (bitsize_symbolic.py bound);
  E3  the implementation's reduced event polynomial num/gcd(num,det) divides P4
      (so its roots are roots of the paper's quartic);
  E4  det has bit length <= 4B+2, nx and ny <= 11B+5 (primitive, per polynomial).
Recorded (not asserted): maxima per (B, m), isolation depth and bit lengths of
isolating endpoints and open-cell samples.

Replay: python bitsize_empirical.py   (never with -O; about 1-4 min)
Writes bitsize_empirical_out.json; last stdout line BITSIZE_EMPIRICAL PASS.
"""
from fractions import Fraction as F
from functools import cmp_to_key
import hashlib, json, pathlib, random, subprocess, sys, time, types

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
PIN = '7779d0f26cb2f0a8c578b6d823f6617a53743751'
BASE = 'research/master/free-square-q4-v2-20260924/'
SHA = {'rational_poly.py': '67f6bb1ec3272a313e47a956fcab59b7ab73ba4a7c8a89e6b85299cec1f2c3c2',
       'solver.py': '81d4ea3dca14aa62e2f37e825b20674caf8014648b042bfc1bf1f0db52139590'}


class AuditError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise AuditError(msg)


def load(name):
    raw = subprocess.run(['git', 'show', PIN + ':' + BASE + name], cwd=HERE, capture_output=True, check=True).stdout
    need(hashlib.sha256(raw).hexdigest() == SHA[name], 'sha256 mismatch for ' + name)
    mod = types.ModuleType(name[:-3])
    mod.__file__ = '<git ' + PIN[:8] + ':' + BASE + name + '>'
    sys.modules[name[:-3]] = mod
    exec(compile(raw.decode('utf-8'), mod.__file__, 'exec'), mod.__dict__)
    return mod


RP = load('rational_poly.py')
SV = load('solver.py')
DQ = (F(1), F(0), F(1))


def bits_rat(x):
    x = F(x)
    return max(abs(x.numerator).bit_length(), x.denominator.bit_length())


def prim_bits(p):
    if p == (0,) or p == ():
        return 0
    return max(abs(c).bit_length() for c in RP.primitive(p))


def rand_rat(rng, B):
    return F(rng.randrange(1, 2 ** B), rng.randrange(1, 2 ** B))


def rand_frame(rng, B):
    b = (B - 1) // 2
    while True:
        p, q = rng.randrange(0, 2 ** b), rng.randrange(1, 2 ** b)
        if (p, q) != (0, 0):
            break
    n2 = p * p + q * q
    c, s = F(q * q - p * p, n2), F(2 * p * q, n2)
    k = rng.randrange(4)
    for _ in range(k):
        c, s = -s, c
    return c, s


def instance(rng, B, m):
    obs = []
    for _ in range(m):
        c, s = rand_frame(rng, B)
        obs.append({'x': str(rand_rat(rng, B)), 'y': str(rand_rat(rng, B)), 'cos': str(c), 'sin': str(s),
                    'side': str(rand_rat(rng, B))})
    data = {'L': str(rand_rat(rng, B)), 'moving_side': str(rand_rat(rng, B)), 'obstacles': obs}
    vals = [data['L'], data['moving_side']] + [o[k] for o in obs for k in ('x', 'y', 'cos', 'sin', 'side')]
    need(all(bits_rat(v) <= B for v in vals), 'E1 input exceeds B bits')
    return data


def sectors(obstacles):
    breaks = {F(0), F(1)}
    for _, u, _ in obstacles:
        c, s = u
        for _ in range(4):
            if c >= 0 and s >= 0:
                break
            c, s = -s, c
        breaks.add(s / (1 + c))
    breaks = sorted(breaks)
    return list(zip(breaks, breaks[1:]))


def root_bits(x):
    x = RP.value(x)
    if isinstance(x, F):
        return bits_rat(x), 0
    lo, hi = x.bounds()
    return max(bits_rat(lo), bits_rat(hi)), hi - lo


def run_case(rng, B, m, pairs_per_sector, iso_pairs_per_sector):
    data = instance(rng, B, m)
    obstacles = [SV.parse_square(o) for o in data['obstacles']]
    L, a = F(data['L']), F(data['moving_side'])
    rec = {'B': B, 'm': m, 'P4_bits': 0, 'reduced_bits': 0, 'det_bits': 0, 'nxny_bits': 0,
           'endpoint_bits': 0, 'polys': 0, 'iso_pairs': 0, 'iso_endpoint_bits': 0, 'sample_bits': 0,
           'max_depth': 0, 'roots': 0}
    for lo, hi in sectors(obstacles):
        rec['endpoint_bits'] = max(rec['endpoint_bits'], bits_rat(lo), bits_rat(hi))
        rows = SV.make_rows(obstacles, L, a, (lo + hi) / 2, None)
        n = len(rows)
        need(n == 8 * m + 4, 'row count')
        allpairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        chosen = rng.sample(allpairs, min(pairs_per_sector, len(allpairs)))
        for idx, (i, j) in enumerate(chosen):
            r, s = rows[i], rows[j]
            det = RP.sub(RP.mul(r[0], s[1]), RP.mul(r[1], s[0]))
            if det == (0,):
                continue
            nx = RP.sub(RP.mul(r[2], s[1]), RP.mul(r[1], s[2]))
            ny = RP.sub(RP.mul(r[0], s[2]), RP.mul(r[2], s[0]))
            db, nb = prim_bits(det), max(prim_bits(nx), prim_bits(ny))
            need(db <= 4 * B + 2 and nb <= 11 * B + 5, 'E4 centre formula bits exceed bound')
            rec['det_bits'] = max(rec['det_bits'], db)
            rec['nxny_bits'] = max(rec['nxny_bits'], nb)
            checks, events = [], []
            iso = idx < iso_pairs_per_sector and not RP.roots(det, lo, hi)
            for t in rows:
                num = RP.sub(RP.mul(t[2], det), RP.add(RP.mul(t[0], nx), RP.mul(t[1], ny)))
                if num == (0,):
                    continue
                P4, rem = RP.divrem(num, DQ)
                need(rem == (0,), 'E2 num not divisible by 1+q^2')
                need(len(P4) <= 5, 'E2 degree > 4')
                pb = prim_bits(P4)
                need(pb <= 16 * B + 6, 'E2 P4 bits exceed 16B+6')
                g = RP.gcdp(num, det)
                red, r0 = RP.divrem(num, g)
                need(r0 == (0,), 'gcd division')
                _, r1 = RP.divrem(P4, red)
                need(r1 == (0,), 'E3 reduced event polynomial does not divide P4')
                rec['P4_bits'] = max(rec['P4_bits'], pb)
                rec['reduced_bits'] = max(rec['reduced_bits'], prim_bits(red))
                rec['polys'] += 1
                if iso:
                    events.extend(RP.roots(red, lo, hi))
            if iso:
                rec['iso_pairs'] += 1
                events.sort(key=cmp_to_key(RP.cmp))
                unique = []
                for q in events:
                    if not unique or RP.cmp(q, unique[-1]) != 0:
                        unique.append(q)
                ends = [lo] + unique + [hi]
                samples = [RP.between(x, y) for x, y in zip(ends, ends[1:])]
                rec['roots'] += len(unique)
                for q in unique:
                    bq, w = root_bits(q)
                    rec['iso_endpoint_bits'] = max(rec['iso_endpoint_bits'], bq)
                    if w:
                        depth = ((hi - lo) / w).numerator.bit_length() - ((hi - lo) / w).denominator.bit_length()
                        rec['max_depth'] = max(rec['max_depth'], depth)
                for smp in samples:
                    rec['sample_bits'] = max(rec['sample_bits'], bits_rat(smp))
    return rec


def main():
    t0 = time.time()
    rng = random.Random(20260925)
    results = []
    for B in (8, 16, 32, 64):
        for m in (1, 2, 4, 8):
            rec = run_case(rng, B, m, pairs_per_sector=24, iso_pairs_per_sector=3)
            rec['bound_P4'] = 16 * B + 6
            results.append(rec)
            print(json.dumps(rec), flush=True)
    # m-independence summary: for each B, spread of the maxima over m
    summary = {}
    for B in (8, 16, 32, 64):
        rs = [r for r in results if r['B'] == B]
        summary[str(B)] = {k: [min(r[k] for r in rs), max(r[k] for r in rs)]
                           for k in ('P4_bits', 'reduced_bits', 'det_bits', 'nxny_bits', 'sample_bits', 'iso_endpoint_bits', 'max_depth')}
    out = {'pin': PIN, 'files_sha256': SHA, 'seed': 20260925, 'results': results, 'summary_min_max_over_m': summary,
           'evidence': 'exact measurement on random instances; supplementary to bitsize_symbolic.py; not worst case',
           'seconds': round(time.time() - t0, 1)}
    with open(HERE / 'bitsize_empirical_out.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps(summary))
    print('BITSIZE_EMPIRICAL PASS')


if __name__ == '__main__':
    main()
