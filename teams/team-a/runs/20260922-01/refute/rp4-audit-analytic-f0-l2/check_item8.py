#!/opt/homebrew/bin/python3
"""Exact-rational refuter check of audit item 8 for thm:four (CHORD_CORE_THEOREM.tex).

Item 8: is e_R(w) <= E for every type T width w in (w(delta), w(beta)], and is
e_R(w(delta)) <= e_H(w(delta))?  The proof text says only "by convexity of e_H
and e_R and (eq:fourwalls)".

This script, with fractions.Fraction only (no floats in any decision):
  * builds its own enclosures of pi, sin, cos (Machin + alternating Taylor
    partial sums, outward rounding to denominator 10^40);
  * parses the 25 parameter rows (C1-C12, F1-F13) from the TeX tables and
    cross-checks the transcription against the producer JSON *as data*;
  * for each row certifies
      K1  sup_{[1, w(beta)]} e_R = max(0, e_R(w(beta))) <= E   (the text's own
          argument: convexity on [1, w(beta)] plus (eq:fourwalls)),
      K2  e_R(w(delta)) <= E                                  (auditor's item 8),
      K3  e_R(w) - e_H(w) = (R-H)(w^2-1)/2 <= 0 on enclosure endpoints and on
          a rational grid of [1, sqrt2] (auditor's comparison),
      K4  row fact: R * w(beta)^+ <= 1, so e_R is nonincreasing on
          [1, w(beta)^+] and e_R <= 0 there (stronger than needed),
      K5  1/2 < R < H <= 1 from the hypotheses, and E >= 0,
      K6  the A-side twin: max(0, e_H(w(delta))) <= E (as in thm:main).
Enclosure direction: every w upper bound is used where a larger w makes e_X
larger, and both enclosure endpoints are evaluated (convexity puts the sup of
e_X over an enclosure interval at one of its endpoints).

Replay:  /opt/homebrew/bin/python3 check_item8.py
Expected: last line "ITEM8 EXACT CHECK: <n> checks, 0 failures".
Writes check_item8_results.json next to this file.
"""
from fractions import Fraction as Fr
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
TEX = os.path.join(ROOT, 'research', 'master', 'reflected-probes-20260922', 'CHORD_CORE_THEOREM.tex')
JSON_C = os.path.join(ROOT, 'research', 'master', 'reflected-probes-20260922', 'chord_core_certificate.json')
JSON_F = os.path.join(ROOT, 'research', 'master', 'reflected-probes-20260922', 'four_tilted_certificate.json')

V = Fr(11689, 2500)
DEN = 10 ** 40

def floor_to(x, den=DEN):
    return Fr((x * den).numerator // (x * den).denominator, den)

def ceil_to(x, den=DEN):
    n = (x * den).numerator; d = (x * den).denominator
    return Fr(-((-n) // d), den)

# ---------- enclosures ----------
def arctan_bounds(x, terms=40):
    """x in (0,1]: alternating series x - x^3/3 + ...; partial sums bracket."""
    assert 0 < x <= 1
    lo = hi = None
    s = Fr(0); p = x; k = 0
    for n in range(terms):
        term = p / (2 * n + 1)
        s += term if n % 2 == 0 else -term
        if n % 2 == 0:
            hi = s   # ended with a positive term: upper bound
        else:
            lo = s   # ended with a negative term: lower bound
        p *= x * x
    return lo, hi

def pi_bounds():
    a5lo, a5hi = arctan_bounds(Fr(1, 5))
    a239lo, a239hi = arctan_bounds(Fr(1, 239))
    lo = 16 * a5lo - 4 * a239hi
    hi = 16 * a5hi - 4 * a239lo
    return floor_to(lo), ceil_to(hi)

PI_LO, PI_HI = pi_bounds()

def sin_bounds(x, terms=24):
    """0 <= x <= 1: alternating Taylor partial sums bracket sin x."""
    assert 0 <= x <= 1
    s = Fr(0); p = x; lo = hi = None
    fact = Fr(1)
    for n in range(terms):
        # term index n: x^(2n+1)/(2n+1)!
        if n > 0:
            fact *= (2 * n) * (2 * n + 1)
        term = p / fact
        s += term if n % 2 == 0 else -term
        if n % 2 == 0: hi = s
        else: lo = s
        p *= x * x
    if x == 0:
        return Fr(0), Fr(0)
    return floor_to(lo), ceil_to(hi)

def cos_bounds(x, terms=24):
    assert 0 <= x <= 1
    s = Fr(0); p = Fr(1); lo = hi = None
    fact = Fr(1)
    for n in range(terms):
        if n > 0:
            fact *= (2 * n - 1) * (2 * n)
        term = p / fact
        s += term if n % 2 == 0 else -term
        if n % 2 == 0: hi = s
        else: lo = s
        p *= x * x
    if x == 0:
        return Fr(1), Fr(1)
    return floor_to(lo), ceil_to(hi)

def w_bounds_rad(t_lo, t_hi):
    """w = cos+sin is increasing on [0,pi/4]; enclosure of w(t) for t in [t_lo,t_hi]."""
    assert 0 <= t_lo <= t_hi <= 1
    wlo = cos_bounds(t_lo)[0] + sin_bounds(t_lo)[0]
    whi = cos_bounds(t_hi)[1] + sin_bounds(t_hi)[1]
    return floor_to(wlo), ceil_to(whi)

def angle_bounds(value, unit):
    """value: Fraction; unit 'rad' or 'deg' -> radian enclosure."""
    if unit == 'rad':
        return value, value
    return value * PI_LO / 180, value * PI_HI / 180

# ---------- functions of the theorem ----------
def e_X(X, w):
    return 1 - w + X * (w * w - 1) / 2

def ell_X(X, w):
    return w - X * (w * w - 1)

# ---------- parse the TeX tables ----------
def parse_num(tok):
    tok = tok.strip()
    m = re.match(r'^(\d+)/(\d+)\\text\{\s*rad\}$', tok)
    if m:
        return Fr(int(m.group(1)), int(m.group(2))), 'rad'
    return Fr(tok), 'deg'

def parse_rows(tex):
    rows = {}
    for line in tex.splitlines():
        m = re.match(r'^\s*([CF]\d+)\s*&(.*)\\\\\s*$', line) or re.match(r'^\s*([CF]\d+)\s*&(.*)$', line)
        if not m:
            continue
        name = m.group(1)
        cells = [c.strip() for c in m.group(2).split('&')]
        rows.setdefault(name, []).append(cells)
    return rows

def build_params(rows):
    params = {}
    for name, tables in rows.items():
        p = {}
        if name.startswith('C'):
            # first table: delta, beta, H, width ; second: a,b,S,E,Z
            t1, t2 = tables[0], tables[1]
            d, du = parse_num(t1[0]); b, bu = parse_num(t1[1])
            p.update(delta=d, delta_unit=du, beta=b, beta_unit=bu, H=Fr(t1[2]), width=Fr(t1[3]))
            p.update(a=Fr(t2[0]), b=Fr(t2[1]), S=Fr(t2[2]), E=Fr(t2[3]), Z=Fr(t2[4]))
        else:
            # first table: delta, beta, H, S, |W| ; second: a,b,S_A^-,E,Z_H,Z_R
            t1, t2 = tables[0], tables[1]
            d, du = parse_num(t1[0]); b, bu = parse_num(t1[1])
            p.update(delta=d, delta_unit=du, beta=b, beta_unit=bu, H=Fr(t1[2]), S=Fr(t1[3]), width=Fr(t1[4]))
            p.update(a=Fr(t2[0]), b=Fr(t2[1]), SA=Fr(t2[2]), E=Fr(t2[3]), ZH=Fr(t2[4]), ZR=Fr(t2[5]))
        p['R'] = V - 4 * p['H']
        params[name] = p
    return params

def cross_check_json(params, results):
    """Producer JSON read as DATA only, to catch transcription slips in my TeX parse."""
    for path, prefix in ((JSON_C, 'C'), (JSON_F, 'F')):
        d = json.load(open(path))
        for cert in d['certificates']:
            name = cert['name']
            p = params[name]
            checks = [('delta', Fr(cert['delta']) == p['delta'] and cert['delta_unit'] == p['delta_unit']),
                      ('beta', Fr(cert['beta_degrees']) == p['beta'] and p['beta_unit'] == 'deg'),
                      ('H', Fr(cert['H']) == p['H']),
                      ('E', Fr(cert['E']) == p['E']),
                      ('R', Fr(cert['R']) == p['R'])]
            if prefix == 'C':
                checks += [('S', Fr(cert['S']) == p['S']), ('Z', Fr(cert['Z']) == p['Z']),
                           ('a', Fr(cert['A']) == p['a']), ('b', Fr(cert['B']) == p['b'])]
            else:
                checks += [('S', Fr(cert['S']) == p['S']), ('ZH', Fr(cert['ZH']) == p['ZH']),
                           ('ZR', Fr(cert['ZR']) == p['ZR']), ('a', Fr(cert['a']) == p['a']),
                           ('b', Fr(cert['b']) == p['b']), ('SA', Fr(cert['A_core_lower']) == p['SA'])]
            for field, ok in checks:
                results.append((f'{name} TeX-vs-JSON transcription {field}', bool(ok), ''))

# ---------- main ----------
def main():
    tex = open(TEX).read()
    rows = parse_rows(tex)
    params = build_params(rows)
    assert len(params) == 25, len(params)
    results = []
    results.append(('pi enclosure contains 3.14159265358979 < pi < 3.1415926535898',
                    Fr('3.14159265358979') < PI_LO and PI_HI < Fr('3.1415926535898') and PI_LO < PI_HI, f'{float(PI_LO)}..{float(PI_HI)}'))
    cross_check_json(params, results)

    # sanity of the sin/cos enclosures at a rational-angle point: none needed;
    # instead check monotone bracketing at pi/4: w(pi/4) enclosure contains sqrt2 (via squares)
    wlo, whi = w_bounds_rad(PI_LO / 4, PI_HI / 4)
    results.append(('w(pi/4) enclosure brackets sqrt2', wlo * wlo < 2 < whi * whi, f'{float(wlo)}..{float(whi)}'))

    grid = [1 + Fr(k, 64) * (Fr(1414214, 1000000) - 1) for k in range(65)]  # rational grid of [1, ~sqrt2]
    per_row = {}
    for name in sorted(params, key=lambda s: (s[0], int(s[1:]))):
        p = params[name]
        H, R, E = p['H'], p['R'], p['E']
        dlo, dhi = angle_bounds(p['delta'], p['delta_unit'])
        blo, bhi = angle_bounds(p['beta'], p['beta_unit'])
        wd_lo, wd_hi = w_bounds_rad(dlo, dhi)
        wb_lo, wb_hi = w_bounds_rad(blo, bhi)
        # K5 hypotheses on H, R, E
        results.append((f'{name} K5 hypotheses H<=1, 5H>V, 1/2<R<H<1, E>=0',
                        H <= 1 and 5 * H > V and Fr(1, 2) < R < H <= 1 and E >= 0, f'H={H} R={R}'))
        # K1: text's argument: sup over [1, w(beta)] of convex e_R = max(0, e_R(w(beta))); use upper enclosure
        sup_eR_text = max(Fr(0), e_X(R, wb_lo), e_X(R, wb_hi))
        results.append((f'{name} K1 text-as-written: max(0, e_R(w(beta))) <= E over enclosure', sup_eR_text <= E,
                        f'sup={float(sup_eR_text):.4e} E={float(E):.4e}'))
        # K2: e_R(w(delta)) <= E (auditor's item 8), both enclosure endpoints
        eR_wd = max(e_X(R, wd_lo), e_X(R, wd_hi))
        results.append((f'{name} K2 auditor item 8: e_R(w(delta)) <= E', eR_wd <= E, f'e_R(wd)_hi={float(eR_wd):.4e}'))
        # K3: comparison identity and sign
        ok3 = True
        for w in [wd_lo, wd_hi, wb_lo, wb_hi] + grid:
            diff = e_X(R, w) - e_X(H, w)
            if diff != (R - H) * (w * w - 1) / 2 or diff > 0:
                ok3 = False
        results.append((f'{name} K3 e_R - e_H = (R-H)(w^2-1)/2 <= 0 on enclosure ends and grid', ok3, ''))
        # K4: stronger row fact: R*w(beta)^+ <= 1 -> e_R nonincreasing on [1, w(beta)^+] -> e_R <= 0 there
        ok4 = R * wb_hi <= 1
        results.append((f'{name} K4 row fact R*w(beta)^+ <= 1 (e_R <= 0 on whole T range)', ok4, f'R*wb_hi={float(R*wb_hi):.6f}'))
        # K6: A twin
        eH_wd = max(Fr(0), e_X(H, wd_lo), e_X(H, wd_hi))
        results.append((f'{name} K6 A-side: max(0, e_H(w(delta))) <= E', eH_wd <= E, f'e_H(wd)_hi={float(eH_wd):.4e}'))
        # Also: type-T range is a subset of [1, w(beta)]: w(delta) >= 1
        results.append((f'{name} F0 w(delta)^- >= 1 and w(delta)^+ < w(beta)^-', wd_lo >= 1 and wd_hi < wb_lo, ''))
        per_row[name] = dict(H=str(H), R=str(R), E=str(E), wd=[str(wd_lo), str(wd_hi)], wb=[str(wb_lo), str(wb_hi)],
                             sup_eR_on_1_wb=str(sup_eR_text), eR_wd_hi=str(eR_wd), eH_wd_hi=str(eH_wd),
                             R_times_wb_hi=str(R * wb_hi))

    fails = [r for r in results if not r[1]]
    out = dict(pi=[str(PI_LO), str(PI_HI)], n_checks=len(results), n_fail=len(fails),
               checks=[dict(name=n, ok=o, detail=d) for n, o, d in results], per_row=per_row)
    with open(os.path.join(HERE, 'check_item8_results.json'), 'w') as f:
        json.dump(out, f, indent=1)
    for n, o, d in results:
        if not o:
            print('FAIL', n, d)
    # compact per-row summary (floats for display only)
    for name, r in per_row.items():
        print(f"{name:4s} R={float(Fr(r['R'])):.6f} E={float(Fr(r['E'])):.3e} sup_eR[1,wb]={float(Fr(r['sup_eR_on_1_wb'])):.3e} "
              f"eR(wd)hi={float(Fr(r['eR_wd_hi'])):.3e} eH(wd)hi={float(Fr(r['eH_wd_hi'])):.3e} R*wb_hi={float(Fr(r['R_times_wb_hi'])):.4f}")
    print(f'ITEM8 EXACT CHECK: {len(results)} checks, {len(fails)} failures')
    return 0 if not fails else 1

if __name__ == '__main__':
    sys.exit(main())
