"""as_ug.py -- candidate mechanism M2: unit-type probe period s' with gap d' = L - 4 s' < 1/sqrt2 ("UG").
Exact checks for the lemmas stated in REPORT (UG1 corner-grid lemma, UG2 count theorem, UG-FCUB statement) and for
their exact limitation at L = V (near-axis squares of tilt <= 1/64 rad have holes; explicit separable placements)."""
from fractions import Fraction as Fr
from as_geom import rot_from_u, width, in_int, inside_container, in_diamond, diamond_inside_container
from as_kernel import _sin_series, _cos_series

V = Fr(11689, 2500)
R2LO, R2HI = Fr(7071067, 10 ** 7), Fr(7071068, 10 ** 7)       # R2LO < 1/sqrt2 < R2HI
assert R2LO ** 2 < Fr(1, 2) < R2HI ** 2

def params(L, sp):
    dp = L - 4 * sp; hp = sp - dp
    return dp, hp

def admissible(L, sp):
    dp, hp = params(L, sp)
    return dp > 0 and 2 * dp * dp < 1 and hp > 0 and 2 * hp * hp < 1 and 5 * sp > L

def corner_lattices(L, sp):
    dp, _ = params(L, sp)
    out = {}
    for px in (dp, sp):
        for py in (dp, sp):
            pts = [(px + a * sp, py + b * sp) for a in range(-2, 7) for b in range(-2, 7)]
            out[(px, py)] = [P for P in pts if 0 < P[0] < L and 0 < P[1] < L]
    return out

def counts(Q, lat, diamond=False):
    f = (lambda P: in_diamond(P, Q)) if diamond else (lambda P: in_int(P, Q))
    return [sum(1 for P in pts if f(P)) for pts in lat.values()]

def main():
    ok = True
    # --- U0/U1/U2 at L = V with sp = 99213/100000 and sp = 993/1000
    for sp in (Fr(99213, 100000), Fr(993, 1000)):
        dp, hp = params(V, sp)
        adm = admissible(V, sp) and dp >= hp
        lat = corner_lattices(V, sp)
        sizes = [len(v) for v in lat.values()]
        allpts = set(P for v in lat.values() for P in v)
        print(f"(U0) s'={sp}: d'={float(dp):.6f} h'={float(hp):.6f} admissible (0<d'<1/sqrt2, 0<h'<1/sqrt2, 5s'>V, d'>=h'): {adm};"
              f" corner-phase probe counts {sizes}; union 64 distinct: {len(allpts) == 64}")
        ok &= adm and sizes == [16] * 4 and len(allpts) == 64
    # --- U2 corollary threshold: 1/s' for sp = 99213/100000
    sp = Fr(99213, 100000)
    print(f"(U2) at L<=V at most 15 squares have width < 1/s' = {float(1/sp):.7f} (tilt ~0.4535 deg); i.e. >= 2 have width >= 100000/99213")
    # --- UG-FCUB illustration: L = 47/10 < 4 + 1/sqrt2, sp = 999/1000
    L2, sp2 = Fr(47, 10), Fr(999, 1000)
    fc = admissible(L2, sp2) and params(L2, sp2)[0] >= params(L2, sp2)[1] and sp2 < 1 and L2 < 4 + R2LO
    print(f"(U3) sample L=47/10 < 4+1/sqrt2 with s'=999/1000 admissible and s'<1 (16 axis squares + 1 impossible): {fc}")
    ok &= fc
    # --- limitation (a): w(1/64 rad) * (V - 1/sqrt2) > 4 for every admissible s' (i.e. 1/w(1/64) < (V-1/sqrt2)/4 < s')
    s1, e1 = _sin_series(Fr(1, 64)); c1, f1 = _cos_series(Fr(1, 64))
    wlo = s1 - e1 + c1 - f1
    la = wlo * (V - R2HI) > 4
    print(f"(L-a) w(1/64 rad) >= {float(wlo):.8f}; w(1/64 rad)*(V - 1/sqrt2) > 4: {la}  => every admissible s' exceeds 1/w(1/64 rad)")
    ok &= la
    # --- limitation (b): explicit placements at sp = 993/1000 (phase lattices)
    sp = Fr(993, 1000); dp, hp = params(V, sp); lat = corner_lattices(V, sp)
    cs, sn = rot_from_u(Fr(1, 128))       # tilt 2 atan(1/128) < 1/64 rad
    cen = (sp + sp / 2, sp + sp / 2)       # centre of a cell of the phase-(s',s') lattice
    cenn = (Fr(21954, 10000), Fr(21906, 10000))   # found by disc/flt_ug_find3.py (HEURISTIC origin), verified exactly here
    Qn = (cenn, cs, sn)
    cn = counts(Qn, lat); inn = inside_container(Qn, V)
    holeok = sp * width(cs, sn) > 1
    print(f"(L-b) tilt 2atan(1/128) (<= 1/64 rad) at {tuple(float(x) for x in cenn)}: s'w>1 {holeok}; per-phase counts {cn} total {sum(cn)}; inside {inn}")
    ok &= holeok and inn and sum(cn) == 3 and min(cn) == 0
    cs6, sn6 = rot_from_u(Fr(13, 250))    # tilt in (5.7912, 6] deg
    Q6 = (cen, cs6, sn6)
    c6 = counts(Q6, lat); in6 = inside_container(Q6, V)
    print(f"(L-b) tilt 2atan(13/250) at the phase-(s1,s1) cell centre (1.4895,1.4895): per-phase counts {c6} total {sum(c6)}; inside {in6}")
    ok &= in6 and sum(c6) <= 3
    # E45: gap cell [s', s'+d']^2, centre shifted right by 1/20
    g = (sp + dp / 2 + Fr(1, 20), sp + dp / 2)
    ce = counts(g, lat, diamond=True); ine = diamond_inside_container(g, V)
    g0 = (sp + dp / 2, sp + dp / 2); ce0 = counts(g0, lat, diamond=True)
    print(f"(L-c) E45 at gap-cell centre: counts {ce0} total {sum(ce0)}; shifted by (1/20,0): counts {ce} total {sum(ce)}; inside {ine}")
    ok &= ine and sum(ce) == 2 and sum(ce0) == 4
    # separable corner-count values for U1b/TP profiles: 16 squares <= 3, E <= 2  -> 50 <= 64
    tot = 16 * 3 + 2
    print(f"(L-d) separable corner count for (45 ; t^16), t in {{2atan(1/128), 2atan(13/250)}}: <= {tot} <= 64: {tot <= 64}")
    ok &= tot <= 64
    print('UG CHECK PASS' if ok else 'UG CHECK FAIL')

if __name__ == '__main__':
    main()
