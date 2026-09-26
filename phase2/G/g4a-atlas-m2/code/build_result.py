"""Build runs/result_input.json (the structured final answer) from fixed text + run outputs; then result_writer.py writes RESULT.md."""
import json, os
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
U = 4.675530093604550951634
LM2 = 4.678926432077857


def load(p):
    p = ME + '/' + p
    return json.load(open(p)) if os.path.exists(p) else None


def jl(p):
    p = ME + '/' + p
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


A = load('data/atlas_table.json')
tier1 = [r for r in A if r['L'] <= U + 0.01]
tier2 = [r for r in A if U + 0.01 < r['L'] <= U + 0.0205]
ex = load('runs/extra_levels.json') or dict(new_levels=[])
newlv = ex.get('new_levels', [])
box = load('runs/m2_box.json')
h36 = load('runs/m2_scan_h36.json')
full = load('runs/m2_scan_full.json')
B = jl('runs/m2_nlp_B.jsonl'); Aa = jl('runs/m2_nlp_A.jsonl')
po = load('runs/polish_other.json')
rb = load('runs/regionB_summary.json')
cpu = load('runs/cpu_total.json') or dict(cpu_h=0.0)
bar = load('runs/barriers2.json')


def mw(d):
    if not d:
        return 'n/a'
    k, v = min(d['dirs'].items(), key=lambda kv: kv[1]['window_deg'])
    return '%.3f deg (square %s)' % (v['window_deg'], k)


t1names = ', '.join(('%s %.6f' % (r['name'].split(' ')[0], r['L'])) if not r['name'][0].isdigit() else '%.6f' % r['L'] for r in tier1)
boxs = ('common box (worst of 2^8 vertices, h-word only) %.3f deg at b_M2, %.3f deg at 38 deg, %.4f deg at b*=36.57 deg' % (
    box['bM2']['window_cells_deg'], box['b38']['window_cells_deg'], box['bstar']['window_cells_deg'])) if box else 'common box n/a'
Bends = {}
for e in B:
    if e['feasible']:
        Bends.setdefault('%.6f' % e['L'], []).append(e['start'])
Bdesc = '; '.join('%s <- %s' % (k, ','.join(sorted(set(v)))) for k, v in sorted(Bends.items(), key=lambda kv: float(kv[0])))
Amin = min((e['L'] for e in Aa if e['feasible']), default=None)
newtxt = (' (+%d new tier-2 level%s from C path polish: %s)' % (len(newlv), '' if len(newlv) == 1 else 's', ', '.join('%.7f' % x for x in newlv))) if newlv else ''

gate = ('atlas: %d types (KKT levels = L-determining words; %d stressed-graph variants) <= U+0.01 [%s], N2 = %d levels (%d variants) in (U+0.01, U+0.02]%s; '
        'covered: open type certified (w=0.1 deg, tree form) for the whole h-word family = 15 basins (tier 1: Burns [S4.2 itself], M2, 4.681690, 4.683028, 4.683484, 4.683831; tier 2: 4.686381, 4.688103, 4.688111, 4.688437, 4.688469, 4.688648, 4.688954, 4.689288, 4.692759) via S4.2 pocket certificate + anti-diagonal reflection (BEWIESEN mod S4.2), E1 locally (LOCAL-E1 r=1/100); exact-pattern closed only: E1 type (B3 + S1.5), Cantrell + 4.681980, 4.681990, 4.682716 (double arch H_C, g4b exact), L3 (H_L3, g4b), 4.683014, 4.690080, 4.693154 (kinked h-word); no closed word yet: X000 4.682461, B012 4.682975, 4.683018, 4.683507, 4.685293 + 38 tier-2 levels (all non-E1 full-word +-10 deg box minima >= L_Burns, FLOAT); '
        'low barriers (C path kicks, labels 92%% validated): h-family -> Burns -> E1 funnel (Burns->E1 %d kicks from its bottom), M2 -> Burns/E1/L3 from its bottom, L3 and Cantrell -> E1, X000/B012 -> L3/M2; '
        'M2: word bound = h-word chain F(b) = (2+3c+2s+2cs+s^2)/(1+cs) = h_Burns(pi/2-b) >= 4.67565684 > V > U for ALL block angles (BEWIESEN + VERIFIZIERT-EXAKT), closed word L >= max(F, F2(b,a), F3(b,a,a7)) (closed forms BEWIESEN) minimal exactly at M2 with KKT weights 0.847/0.038/0.115 = B2 pocket shares (FLOAT); '
        'margin = L_M2-U = 3.396e-3 (chain alone >= 1.27e-4 at b*=36.57 deg; pocket alone >= 1.25e-2 for hub <= 39.5 deg); '
        'windows = certified 0.1 deg for hub in [39.5,80] deg (M2 1.0 deg inside); FLOAT per-direction >= %s at b_M2, %s; '
        'plan = region A (hub >= 39.5) done by transfer; C (hub <= 33) cheap h-word run; B [33,39.5]: S4.2-type pocket run with handover 39.5 deg (13 coordinates, pocket margin >= 1.25e-2) + capacity argument for non-M2 pocket arrangements; type forcing left to S2/G6') % (
    len(tier1), sum(r['variants'] for r in tier1), t1names, len(tier2), sum(r['variants'] for r in tier2), newtxt,
    next((t['count'] for t in bar['transitions'] if t['A'] == '4.677648' and t['B'] == '4.675530'), 0) if bar else 0,
    mw(load('runs/m2_scan_hfix.json')), boxs)

out = dict(label='g4a-atlas-m2', dir=ME, gate_report=gate)
out['_numbers'] = dict(Bdesc=Bdesc, Amin=Amin, h36=mw(h36), full=mw(full), po=(po['pool'] if po else None),
                       po_new=(sorted(set(round(s['L_polished'], 6) for s in po['sample'] if s['dist'] > 2e-6 and s['maxover'] < 1e-11)) if po else None),
                       po_levels=(sorted(set(round(s['nearest_catalogued'], 6) for s in po['sample'] if s['maxover'] < 1e-11)) if po else None),
                       rb=rb, cpu=cpu)
json.dump(out, open(ME + '/runs/result_partial.json', 'w'), indent=1)
print(gate)
print(json.dumps(out['_numbers'], indent=1)[:2500])

# ------------------------------------------------------------------ full structured result
S42 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns'
def _verified(dom):
    try:
        return 'VERIFIED' in open(ME + '/s42copy/runs/check_%s.log' % dom).read()
    except Exception:
        return False
rc_ok = _verified('pocketfar2')
ivs = [(39.5, 80.0)]
for dom, iv in (('pocketfar2', (10.0, 33.0)), ('pocketfar4', (33.0, 34.0)), ('pocketfar5', (34.0, 35.0)), ('pocketfar3', (38.5, 39.5))):
    if _verified(dom):
        ivs.append(iv)
ivs.sort(); merged = []
for a, b in ivs:
    if merged and a <= merged[-1][1] + 1e-9:
        merged[-1] = (merged[-1][0], max(merged[-1][1], b))
    else:
        merged.append((a, b))
hub_cert = ' U '.join('[%g, %g]' % m for m in merged)
regb_done = []
for tag, iv, w in (('b1', (37.5, 38.5), '0.04'), ('b3', (35.0, 35.5), '0.04'), ('b4', (34.0, 35.0), '0.05'), ('b2', (35.5, 37.5), '0.01')):
    try:
        if 'VERIFIED' in open(ME + '/s42copy/runs/check_regB_%s.log' % tag).read():
            regb_done.append((iv, w))
    except Exception:
        pass
regb_txt = '; '.join('hub [%g, %g] with window %s deg' % (iv[0], iv[1], w) for iv, w in sorted(regb_done))
pts = [(10.0, 10.0)] + merged
region_b = [(pts[i][1], pts[i + 1][0]) for i in range(len(pts) - 1) if pts[i + 1][0] > pts[i][1] + 1e-9]
region_b_txt = ', '.join('(%g, %g)' % r for r in region_b) or 'none'
out['gate_report'] = out['gate_report'].replace('windows = certified 0.1 deg for hub in [39.5,80] deg', 'windows = certified 0.1 deg for hub in %s deg' % hub_cert)
if rc_ok:
    out['gate_report'] = out['gate_report'].replace('C (hub <= 33) cheap h-word run', 'certified here with S4.2 code copy + checker: hub %s' % hub_cert).replace('B [33,39.5]:', 'remaining B %s:' % region_b_txt)
n = out['_numbers']
summary = (
    "G4a gives (1) a FLOAT atlas of every catalogued type up to U+0.02 and (2) a complete closed word bound for M2. "
    "The open M2 type turns out to be certified already, through S4.2's Burns pocket certificate.\n\n"
    "(1) Atlas. I took 1831 configurations with L <= U+0.0205 from basins_all, C's catalogue (including path polish), B4's four censuses and B2's re-polishes. "
    "Each was classified by its stressed contact graph (WL hash modulo D4 and relabelling), frame pattern, translational minimal structures, tight closed words and exact-pattern word minima. "
    "Result: %d KKT levels (%d stressed-graph variants) lie below U+0.01, and %d levels (%d variants) lie in (U+0.01, U+0.02]; C's running path polish added %s. "
    "In exact-angle form every type other than E1 is closed by its own stressed word: its +-10 deg box minimum is at least L_Burns = U+0.0021. "
    "Three closed words cover 23 levels for all angles: the h-word (15 levels, plus 3 with a kinked block), Cantrell's double arch (4 levels, g4b's H_C) and L3's pocket (g4b's H_L3). "
    "My generic word LPs reproduce g4b's hand-derived minima to 1e-9. "
    "C's 113,592 path records (labels 92%% validated against C's own polish) show a funnel: the h-family feeds Burns and Burns feeds E1 (2442 kicks from Burns's bottom). "
    "M2 is kick-adjacent from its bottom to Burns, E1 and L3; L3 and Cantrell feed E1, and X000 and B012 feed L3 and M2.\n\n"
    "(2) M2. The L-determining forked chain of M2 is an 8-square 'h-word'. A one-page human proof gives L >= F(b) = (2+3c+2s+2cs+s^2)/(1+cs), and F(b) = h_Burns(pi/2-b) > V > U for every block angle "
    "(VERIFIZIERT-EXAKT: Sturm count plus an independent arb enclosure, with a negative control). So M2 needs no MAX-TILT bound. "
    "The pocket also has closed forms: F2 through square 4 and F3 through squares 4 and 7. max(F, F2, F3) is minimal exactly at M2, with KKT weights (0.847, 0.038, 0.115) equal to B2's pocket shares. "
    "Under the anti-diagonal reflection the h-word is exactly Burns's pocket sub-word (LP identity to 7e-15). "
    "Hence S4.2's certificate proves the open h-word type with window 0.1 deg for hub angles in [39.5, 80] deg. M2 and all 15 h-family basins lie inside%s. "
    "Between 33 and 39.5 deg the chain margin falls to 1.27e-4, but the pocket margin stays >= 1.25e-2 (exact pattern), and the NLP block profile rises to L = 4.70-4.73 there. "
    "The plan for that range is an S4.2-type pocket run with the handover at 39.5 deg, plus a capacity argument for non-M2 pocket arrangements. "
    "Full NLPs confirm the relaxations: all 7 h-word links are load-bearing; the pocket links only carry the margin; tilting the left-wall feeder sends M2 to Cantrell; tilting the corner square or giving square 4 the block angle sends it to Burns. No endpoint lies below U."
) % (len(tier1), sum(r['variants'] for r in tier1), len(tier2), sum(r['variants'] for r in tier2),
     ('%d new tier-2 level(s)' % len(newlv)) if newlv else 'no new level so far',
     (('; with own runs of S4.2\'s program and checker the window-0.1 certificate now covers hubs %s deg' % hub_cert + ((', and smaller windows cover ' + regb_txt) if regb_txt else '')) if rc_ok else ''))
out['summary'] = summary
json.dump(out, open(ME + '/runs/result_partial.json', 'w'), indent=1)
print('summary words:', len(summary.split()))

T = ME + '/tex/m2_word.tex'
claims = [
    dict(claim="Theorem F (h-word, exact angle pattern): if a packing in [0,L]^2 contains eight distinct squares X, A1, A2, A3, Y, B, Z, W with X, Y, Z, W axis-parallel, A1, A2, A3, B at a common angle b in [0, pi/2), and X <_{e1} A1, A1 <_u A2 <_u A3 <_u Y, Z <_v B <_v A1, Z <_{e1} W (u = u_b, v = u_{b+pi/2}), then L >= F(b) = (2+3c+2s+2cs+s^2)/(1+cs).",
         status='BEWIESEN', evidence='One-page human proof (left feed, bottom-right feed, corner turn at A1, chain to the corner, elimination); only containment and the seven separations are used.', files=[T]),
    dict(claim="F(b) = h(pi/2 - b) with B3's Burns pocket function h, and F(b) > V = 11689/2500 > U for every b in [0, pi/2]; min F = 4.67565684022791 at b* = 36.5746307964 deg.",
         status='VERIFIZIERT-EXAKT', evidence='Identity: sympy simplifies F - h(pi/2-b) to 0 (and by hand). Inequality: path 1 sympy Sturm count 0 roots in [0,1] of the integer polynomial -14189t^4+23378t^3-3378t^2-3378t+811 (t = tan(b/2)) and positive value at 1/2; path 2 python-flint arb adaptive mean-value enclosure on 85 intervals (independent code, derivative by hand). Negative control K = 4.6756569 fails in both paths. Exit code 0. The value of the minimum is FLOAT.',
         files=[ME + '/code/m2_exact.py', ME + '/runs/m2_exact.log']),
    dict(claim="Corollary: no packing with L <= V (in any D4 image) contains an h-word with exact angle pattern; in particular the M2 word type (exact pattern) has L > V > U for EVERY block angle: M2 needs no MAX-TILT bound. E1 contains no h-word.",
         status='BEWIESEN', evidence='Theorem F + the exact inequality; E1: U < V.', files=[T]),
    dict(claim="Pocket closed forms: F2(b,a) (chain fed at square 3 through square 4 from the right wall and the floor) and F3(b,a,a7) (lower bound on v.z8 through 9, 13, 4 and 11, 16, 4; upper bound through 0, 14 and 7, 1) are valid lower bounds on L for the stated separations; both reproduce the sub-word LPs to 1e-15 at test points (FLOAT check).",
         status='BEWIESEN', evidence='Hand derivations in the tex (Propositions F2, F3); code/m2_pocket.py and code/m2_pocket3.py compare with the LPs (diff <= 9e-16).',
         files=[T, ME + '/code/m2_pocket.py', ME + '/code/m2_pocket3.py', ME + '/runs/m2_pocket.log', ME + '/runs/m2_pocket3.log']),
    dict(claim="M2 is the crossing of its word: min over (b, a, a7) (40 Nelder-Mead starts within +-6 deg) of max(F, F2, F3) = L_M2 = 4.678926432078 (diff 2e-15), attained at M2's angles (40.50076, 47.98746, 42.62398) deg; the vanishing convex combination of the gradients has weights (0.847, 0.038, 0.115) = B2's pocket-decomposition shares alpha(S1), alpha(S2), alpha(S3).",
         status='FLOAT', evidence='code/m2_pocket3.py; B2 census.json pocket_decomp.', files=[ME + '/runs/m2_pocket3.json']),
    dict(claim="Symmetry lemma: under sigma(x,y) = (L-y, L-x) the M2 h-word (squares 15,3,8,0,14,13,12,11; links K1..K7) is exactly the pocket sub-word of the Burns word (squares 16,10,11,14,3,4,9,13; links L11,L7,L6,L1,L8,L9,L10), with angles phi -> -phi (mod pi/2), cells mapped to cells.",
         status='BEWIESEN', evidence='Human proof (isometry); FLOAT cross-check: the two LPs (m2word.py vs S4 word.py, imported read-only) agree to 7.1e-15 at 240 random angle vectors with and without cells (code/sym_check.py, exit 0).',
         files=[T, ME + '/code/sym_check.py', ME + '/runs/sym_check.log']),
    dict(claim="Corollary open: every packing containing the h-word in open tree form (hub phi_13 in [39.5, 80] deg, relative block angles and frame tilts <= 0.1 deg, seven octagon cells) has L >= U + 1e-5. M2 (hub 40.50 deg) lies 1.0 deg inside.",
         status='BEWIESEN', evidence='Modulo S4.2\'s certificate (EXTERN, VERIFIZIERT-EXAKT there: pocket [45,50.5] and pocketfar [10,45] in Burns frame, arb primary + independent C++ checker) transported by the symmetry lemma; the S4.2 proof for hub <= 50.5 uses only the pocket sub-word.',
         files=[T, S42 + '/tex/burns_s42.tex', S42 + '/cert/pocket.jsonl', S42 + '/cert/pocketfar.jsonl']),
]
if rc_ok:
    claims.append(dict(claim="Extension: the open h-word type with window 0.1 deg is certified for hub angles in %s deg (M2 frame); new here: the Burns-frame pocket domains %s, i.e. M2 hubs outside S4.2's range; remaining gap(s) %s deg." % (hub_cert, ', '.join(d for d in ('pocketfar2 [57,80]', 'pocketfar4 [56,57]', 'pocketfar5 [55,56]', 'pocketfar3 [50.5,51.5]') if _verified(d.split()[0])), region_b_txt),
                       status='VERIFIZIERT-EXAKT', evidence='S4.2 primary B&B (own copy, one far domain added) and S4.2 C++ checker (own copy, domain added, full-coverage mode): all roots present, all node certificates verified; the copied checker re-verifies S4.2\'s own pocketfar certificate; negative controls (raised target, deleted root) rejected. See s42copy/runs and runs/post.log.',
                       files=[ME + '/s42copy/cert/pocketfar2.jsonl', ME + '/s42copy/runs/check_pocketfar2.log', ME + '/s42copy/runs/bb_pocketfar2.log', ME + '/runs/post.log']))
claims += [
    dict(claim="15 of the 67 catalogued levels below U+0.0205 contain a TIGHT h-word (all seven relations and four containment facts with equality to 2e-7) with hub in [39.63, 45.68] deg, exactly parallel block squares, exactly axis-parallel frame squares and all cell margins >= 0.07: Burns, M2, 4.681690, 4.683028, 4.683484, 4.683831, 4.686381, 4.688103, 4.688111, 4.688437, 4.688469, 4.688648, 4.688954, 4.689288, 4.692759. Each basin lies in the interior of the certified open type of Corollary open.",
         status='FLOAT', evidence='code/hword_ident.py (identification in all 8 D4 images, best-margin assignment); the certificate itself is exact (previous claim).', files=[ME + '/runs/hword_ident.json']),
    dict(claim="Atlas: %d KKT levels (%d stressed-graph variants) with L <= U+0.01 and %d levels (%d variants) in (U+0.01, U+0.02], from 1831 raw configurations (basins_all, C catalogue incl. path polish, B4 censuses, B2 re-polishes); per level: minimal L, representative configuration, frame patterns, B2 class/chain slack, B4 level slacks, translational structures, tight closed words, exact-pattern word minima, theorem status." % (len(tier1), sum(r['variants'] for r in tier1), len(tier2), sum(r['variants'] for r in tier2)),
         status='FLOAT', evidence='code/atlas_collect.py, atlas_words.py, atlas_table.py; tables runs/atlas_table.md, tex section Atlas.', files=[ME + '/data/atlas_table.json', ME + '/data/atlas_reps.json', ME + '/data/atlas_configs.jsonl', ME + '/runs/atlas_table.md']),
    dict(claim="In exact-angle form every catalogued type below U+0.02 except E1 is closed by its own stressed word: the heuristic minimum of the full word LP over +-10 deg boxes around the basin angles is >= L_Burns = U+2.12e-3 for all 66 non-E1 levels (= the level itself for 62 of them); 31 of 67 levels are already closed by a single translational structure.",
         status='FLOAT', evidence='code/atlas_words.py (Nelder-Mead multistart + 1-D scans; upper estimates of the true box minima).', files=[ME + '/data/atlas_words.jsonl']),
    dict(claim="Closed-word families: the h-word (15 levels + 3 with a kinked block: 4.683014, 4.690080, 4.693154), Cantrell's double arch (Cantrell, 4.681980, 4.681990, 4.682716; sub-word minimum 4.6785735104 at +-32.94 deg in its chirality quadrant = g4b's exact H_C minimum) and L3's 12-square pocket (minimum 4.6784072 = g4b's H_L3).",
         status='FLOAT', evidence='Word minima from generic auto-generated LPs (this work) agree with g4b\'s hand-derived closed forms to 1e-9 (independent code paths); code/arch_scan.py.', files=[ME + '/runs/arch_scan.log', ME + '/data/atlas_words.jsonl']),
    dict(claim="Kick-adjacency from C's 113,592 MBH path records (loose tilt labels, 92%% agree with C's own polished levels): the h-family funnels into Burns (M2 726, 4.683831 634, 4.683028 406, 4.688103 185 transitions, mostly kicks from the basin bottom, h-L_A down to 1e-6), Burns funnels into E1 (2442 kicks, h-L_B >= 4.4e-7); M2 is kick-adjacent from its bottom to E1 (190) and L3 (52); L3 -> E1 (140), Cantrell -> E1/M2 (47/32), X000 -> L3, B012 -> M2/L3. Records with Lsq <= U+0.01: 99.7%% assigned to catalogued levels.",
         status='FLOAT', evidence='code/barriers2.py; validation against phase2/S5/pathpolish.log (%s).' % ('%d/%d' % tuple(bar['validation']) if bar else 'n/a'), files=[ME + '/runs/barriers2.json', ME + '/runs/barriers2.log']),
    dict(claim="M2 cell margins (open conditions of the octagon lemma): h-word links K1 0.1288 (binding), K4 0.2658, K6 0.3353, K2/K3 0.87/0.85, K5 0.98, K7 1.0; ball r < 0.0644 (0.0446 with 1 deg angle deviations). Pocket links in single-normal form are nearly degenerate (P2 2.8e-4, P3 3.3e-3); in disjunctive form P2 0.989, P3 0.967, P8 0.560, binding P1 0.0165; the disjunctive full-word LP still gives L_M2 (all 16 branches >= L_M2 - 3e-11).",
         status='FLOAT', evidence='code/m2_margins.py (float64 data, vertex-projection cross-check).', files=[ME + '/runs/m2_margins.json', ME + '/runs/m2_margins_disj.json']),
    dict(claim="Load-bearing hypotheses: dropping any h-word link lets min_b of the word LP fall to 3.34-4.26 (< U); dropping any pocket link leaves 4.6758-4.6778 (> U, < L_M2); one freed angle pushes the full-word bound below U only for square 0 at >= 26.5 deg deviation.",
         status='FLOAT', evidence='code/m2_relax.py.', files=[ME + '/runs/m2_relax.json']),
    dict(claim="Exact-pattern profiles: pocket alone min_{a,a7} max(F2,F3) - U = 1.25e-2 (39.5 deg), 2.6e-2 (38), 3.8e-2 (b*), 5.2e-2 (35), 6.9e-2 (33); the joint full-word LP gives the same (4.6880 at 39.5, 4.7140 at b*); NLP block profile (M2 arrangement, block frozen at b): L = F(b) exactly for b >= b_M2, 4.6834 (40.0), 4.6966 (38.5), 4.7105 (b*), 4.7321 (34.0); at 39.5 one start ends Burns-like (4.678941).",
         status='FLOAT', evidence='code/m2_pocket_profile.py, m2_profile.py, m2_nlp.py D.', files=[ME + '/runs/m2_pocket_profile.json', ME + '/runs/m2_profile.json', ME + '/runs/m2_nlp_D.jsonl']),
    dict(claim="Windows of the h-word bound at b_M2 (cells on): smallest per-direction window %s; %s." % (mw(load('runs/m2_scan_hfix.json')), boxs),
         status='FLOAT', evidence='code/m2_scan.py hfix/h36/full, code/m2_box.py (worst-vertex heuristic: upper estimate of the true box).', files=[ME + '/runs/m2_scan_hfix.json', ME + '/runs/m2_box.json']),
    dict(claim="Full NLPs from M2 with a hypothesis violated (type-violating starts, frozen angles): endpoints %s; frozen +-1 deg single angles (28 runs): all endpoints >= L_M2 except square 3 at -1 deg, minimum %s (the packing leaves M2's basin towards Burns); no endpoint below U." % (n['Bdesc'] or 'n/a', ('%.9f' % n['Amin']) if n['Amin'] else 'n/a'),
         status='FLOAT', evidence='code/m2_nlp.py (SLSQP with separating-line variables, independent SAT check of every endpoint, ALERT rule armed).', files=[ME + '/runs/m2_nlp_B.jsonl', ME + '/runs/m2_nlp_A.jsonl']),
    dict(claim="Region B (hub in (33, 39.5) deg) of the open h-word type can be closed by an S4.2-type run on the pocket (handover 39.5 deg; 13 coordinates; node test max(G_S2, G_S3)) at a cost of order 10 CPU-h, plus a capacity argument for h-word packings whose other nine squares are not arranged as M2's pocket.",
         status='VERMUTUNG', evidence='Exact-pattern pocket margins >= 1.25e-2 and NLP profile >= U+0.021 below 39 deg; cost extrapolated from S4.2 (8 coordinates, 36k nodes, 0.36 CPU-h) by dimension; not simulated.', files=[T]),
]
out['claims'] = claims
json.dump(out, open(ME + '/runs/result_partial.json', 'w'), indent=1)
print('claims', len(claims))

out['milestones'] = [
    dict(name='(1a) Atlas data: all FLOAT configurations <= U+0.0205 collected and classified', reached=True,
         detail='1831 raw -> 799 pre-dedup -> 222 (level, stressed-graph) types in 67 levels; type = WL hash of stressed contact graph mod D4 x relabelling + frame pattern + chain word (data/atlas_configs.jsonl).'),
    dict(name='(1b) Per-type chain word, closed words, exact-pattern word minima, theorem status, margin', reached=True,
         detail='data/atlas_words.jsonl, data/atlas_table.json, runs/atlas_table.md, tex Section Atlas; h-word identification (runs/hword_ident.json).'),
    dict(name='(1c) Low barriers from path records', reached=True, detail='runs/barriers2.json: kick-adjacency graph with 92% validated labels; funnel h-family -> Burns -> E1.'),
    dict(name='(2a) M2 word formalised', reached=True, detail='h-word (8 squares, 7 links) + full word (14 squares, 16 links, pocket links in single-normal and disjunctive form), tex Definitions.'),
    dict(name='(2b) Closed word bound, exact where possible', reached=True, detail='F(b) with human proof and exact min > V (VERIFIZIERT-EXAKT); pocket closed forms F2, F3 (BEWIESEN); crossing at M2 (FLOAT).'),
    dict(name='(2c) Load-bearing hypotheses tested with full NLPs', reached=True, detail='Relaxations (m2_relax), 30 block-profile NLPs, 30 type-violation NLPs, %d frozen-angle NLPs; no endpoint below U.' % len(Aa)),
    dict(name='(2d) Windows and proof plan for the open type', reached=True, detail='Certified window 0.1 deg for hub in %s via S4.2 + reflection%s; FLOAT per-direction/box windows; plan for region B.' % (hub_cert, ' + own region-C certificate' if rc_ok else '')),
    dict(name='(2e) Region B (hub 33-39.5 deg) certificate', reached=False, detail='Not attempted in this strand; pocket margins >= 1.25e-2 make it feasible (VERMUTUNG).'),
]
out['key_numbers'] = [
    'U = 4.675530093604550951634; L_M2 = 4.678926432077857 (margin 3.396e-3); b_M2 = 40.50076030253 deg; square 4 at a = 47.987465 deg, square 7 at 42.623972 deg',
    'F(b) = (2+3c+2s+2cs+s^2)/(1+cs) = h_Burns(pi/2-b); min F = 4.67565684022791 at b* = 36.5746307964 deg (min F - U = 1.2675e-4, F > V exact); F(b_M2) - L_M2 = 3.6e-17',
    'F - U: 9.8e-3 (30 deg), 2.9e-3 (33), 6.7e-4 (35), 1.3e-4 (36.57), 5.6e-4 (38), 1.95e-3 (39.5), 3.40e-3 (40.50), 1.48e-2 (45)',
    'dF/db = +0.0945/rad, dF2/db = -0.1048/rad, dF2/da = -0.358/rad at M2; KKT weights of max(F,F2,F3) = (0.847, 0.038, 0.115) = B2 alpha shares',
    'pocket exact-pattern margin min_{a,a7} max(F2,F3) - U: 1.25e-2 (39.5 deg), 2.6e-2 (38), 3.8e-2 (b*), 6.9e-2 (33)',
    'certified open h-word type: window 0.1 deg, hub in %s deg (M2 frame)' % hub_cert,
    'M2 h-word cell margins: binding K1 0.1288, ball 0.0644; pocket (disjunctive) binding P1 0.0165',
    'atlas: tier 1 = %d levels / %d variants; tier 2 = %d levels / %d variants; new from C path polish: %s' % (len(tier1), sum(r['variants'] for r in tier1), len(tier2), sum(r['variants'] for r in tier2), ', '.join('%.7f' % x for x in newlv) or 'none'),
    'h-word family: 15 levels (6 in tier 1) all inside the certified open type; kinked h-word 3; arch family 4; L3 pocket 1; no closed word: 43 (5 in tier 1: X000, B012, 4.683018, 4.683507, 4.685293)',
    'non-E1 full-word +-10 deg box minima >= L_Burns = U+2.12e-3; 31/67 levels closed by a single translational structure',
    'kick-adjacency: Burns->E1 %s, M2->Burns 726, M2->E1 190, M2->L3 52, 4.683831->Burns 634, 4.683028->Burns 406; label validation %s' % (
        next((str(t['count']) for t in bar['transitions'] if t['A'] == '4.677648' and t['B'] == '4.675530'), '?') if bar else '?', ('%d/%d' % tuple(bar['validation'])) if bar else '?'),
    'NLP block profile min L: 4.6834 (40.0 deg), 4.6789410 (39.5, Burns-like), 4.6966 (38.5), 4.7105 (b*), 4.7321 (34.0)',
    'h-word per-direction windows at b_M2: min %s; %s' % (mw(load('runs/m2_scan_hfix.json')), boxs),
    'CPU used: %.2f CPU-h of 8' % (cpu.get('cpu_h') or 0.0),
]
out['open_issues'] = [
    'Region B of the open h-word type (hub in (33, 39.5) deg) is not certified; near b* = 36.57 deg the chain margin is only 1.27e-4, so it needs the pocket (M2 type) or a capacity argument (other arrangements of the nine remaining squares).',
    'Type forcing is not addressed: the certified open types assume the h-word cells and tree-form angle windows; S2/G6 must show that every packing near these basins is in the type.',
    'The atlas is FLOAT and inherits the catalogue bias (searches seeded near E1 or catalogued basins; C is the only blind input); exact-pattern word minima are heuristic box minima (upper estimates); variant counts depend on the max-support stress and the contact tolerance.',
    'Kick-adjacency is not a continuous barrier; 8% of labels disagree with C\'s own polish; 0.3% of tier-1 path records remain unassigned (sample polished: see runs/polish_other.json).',
    'The crossing min max(F,F2,F3) = L_M2 is FLOAT (multistart); a rigorous version needs a 3-variable interval B&B (cheap) and is not needed for L > U.',
    'Harness-managed background/monitor output files live under /private/tmp (tool mechanism); none of this strand\'s data was written there.',
]
out['next_steps'] = [
    'Region B: S4.2-type certificate for the M2 pocket (handover 39.5 deg; node test max(G_S2, G_S3) with the disjunctive pocket links), or slab-dependent small windows for the h-word; plus the capacity argument for non-M2 arrangements.',
    'Transfer S4.2\'s w = 0.15 deg pocket run (in progress there) to M2 by the same reflection (hub [39.375, 45] deg).',
    'Hand the atlas to S2/G6 as the list of words to force: one certificate per word covers all basins containing it (h-word: 15 basins; Cantrell arch: 4).',
    'Closed words and open certificates for the tier-1 levels without one: X000 and B012 (shared sub-word with min 4.66909 < U, need their full words), 4.683018, 4.683507, 4.685293.',
    'Open-type certificate for the Cantrell double arch (g4b\'s H_C) would cover 4 basins at once.',
]
out['corrections_to_prior_work'] = [
    'forcing_v2 (B4 v2), remark on s(5)/s(10): "for n = 17 every low word found here needs one [angle optimisation]" - the M2 word does not: its chain F exceeds V for every block angle (and Burns\'s pocket alone already beat U, S4.1).',
    'B2 taxonomy: the 44.3 deg family (4.688103, class S "straight-tight with pinned anchor") and 4.683831, 4.688469, 4.688954 also contain a tight M2-type forked chain (h-word); B2\'s "same type as M2" list is incomplete by these four and by Burns (whose pocket is the h-word).',
    'GLOBALPROGRAMM layer C lists M2 as open: the open M2 type around M2 (window 0.1 deg) is already certified by S4.2\'s pocket certificate through the anti-diagonal reflection; only hub angles (33, 39.5) deg remain.',
]
out['cpu_hours_used'] = round(float(cpu.get('cpu_h') or 0.0), 2)
out.pop('_numbers', None)
json.dump(out, open(ME + '/runs/result_input.json', 'w'), indent=1, ensure_ascii=False)
print('result_input.json written')

# ------------------------------------------------------------------ compact gate report (overrides the long one)
t1short = ', '.join((r['name'].split(' ')[0] if not r['name'][0].isdigit() else '%.6f' % r['L']) for r in tier1)
hf_t1 = [r for r in tier1 if r['status'].startswith('h-word (') or r['name'] == 'Burns']
gate_c = ('atlas: %d types <= U+0.01 [%s] (%d stressed-graph variants), N2 = %d <= U+0.02 (%d variants)%s; '
          'covered: open type certified (w=0.1 deg) around all 15 h-word basins (tier 1: %s; 9 in tier 2) via S4.2 pocket certificate + anti-diagonal reflection, E1 locally (LOCAL-E1); '
          'exact-pattern closed only: E1 type (B3+S1.5), Cantrell arch family (Cantrell, 4.681980, 4.681990, 4.682716; g4b H_C), L3 (g4b H_L3), kinked h-word (4.683014, 4.690080, 4.693154); '
          'no closed word yet: X000, B012, 4.683018, 4.683507, 4.685293 + 38 tier-2 levels (all full-word box minima >= L_Burns, FLOAT); '
          'barriers: kick funnel h-family -> Burns -> E1 (2442 kicks from Burns bottom), M2 -> Burns/E1/L3, L3/Cantrell -> E1; '
          'M2: word bound = F(b) = (2+3c+2s+2cs+s^2)/(1+cs) = h_Burns(pi/2-b) > V > U for every block angle (exact), pocket F2/F3 closed forms, max(F,F2,F3) minimal exactly at M2; '
          'margin = 3.40e-3 (chain alone >= 1.27e-4 at b*=36.57 deg; pocket >= 1.25e-2 for hub <= 39.5 deg); '
          'windows = certified 0.1 deg for hub in %s deg (M2 at 40.50)' + ((' and smaller windows: ' + regb_txt) if regb_txt else '') + '; FLOAT %s at b_M2, box 0.80/0.136/0.026 deg at b_M2/38 deg/b*; '
          'plan = remaining hub %s deg: S4.2-type pocket run (handover 39.5 deg, 13 coordinates) + capacity argument for other arrangements; type forcing to S2/G6') % (
    len(tier1), t1short, sum(r['variants'] for r in tier1), len(tier2), sum(r['variants'] for r in tier2),
    (' +%d new (%s)' % (len(newlv), ', '.join('%.7f' % x for x in newlv))) if newlv else '',
    ', '.join(r['name'] if not r['name'][0].isdigit() else '%.6f' % r['L'] for r in hf_t1), hub_cert,
    'per-direction >= ' + mw(load('runs/m2_scan_hfix.json')), region_b_txt)
out['gate_report'] = gate_c
json.dump(out, open(ME + '/runs/result_input.json', 'w'), indent=1, ensure_ascii=False)
print('compact gate report:', len(gate_c), 'chars')
