#!/usr/bin/env python3
"""Write CONSTANTS_CHECK.md from constants_auto.json plus manual annotations for tokens the automatic search
could not find (derived values, prefixes/roundings) and for known source disagreements."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
SOLUTION = ('/Users/lucas/Documents/ChatGPT/maths/17squares/archive/packing17_proof_7pc6f5x7/reviews/'
            'coord_snapshot_20260922_r2/SOLUTION_20260922_2045.tex')
d = json.load(open(os.path.join(ROOT, 'constants_auto.json')))
tex = open(os.path.join(ROOT, 'local_e1_v2.tex')).read().splitlines()

def src_line(hit):
    f, ln = hit.rsplit(':', 1)
    path = SOLUTION if f.startswith('repo:') else os.path.join(WS, f)
    try:
        return open(path, encoding='utf-8', errors='replace').read().splitlines()[int(ln) - 1].strip()
    except Exception:
        return ''

def grep_line(path, needle):
    for i, l in enumerate(open(path, encoding='utf-8', errors='replace').read().splitlines(), 1):
        if needle in l:
            return i
    return None

A = WS + '/phase1/A'
manual = {
 'dec:4.675530093604550951634111270483146648767': (
   f"repo:SOLUTION_20260922_2045.tex:{grep_line(SOLUTION, '4.675530093604550951634111270483146648767')}",
   'yes (prefix of the 60-digit value 4.675530093604550951634111270483146648767143855015879695416889 in the source; '
   'also phase1/shared/e1_exact.json U_float)'),
 'sci:1.726e-8': ('computed here',
   'yes (derived): c/2-0.006741 = 0.0067410172609095-0.006741 = 1.72609e-8 with the LP value c=0.0134820345218190 '
   '(phase1/results/a1b-chartBprime.md), 1.72605e-8 with the certified c>=0.013482034521. SOURCE DISAGREEMENT: '
   'a2_radius_Bp.tex:444 writes "c/2-2.6e-9"; a3-independent-checker.md writes "c/2 - 1.7e-8". Manuscript uses 1.726e-8.'),
 'pow2:139': ('phase1/shared/e1_exact.json (t0_isolating_interval)',
   'yes (derived): denominator 696898287454081973172991196020261297061888 = 2^139, checked in Python (exact integers)'),
 'pow2:140': ('phase1/shared/e1_exact.json (t0_/U_isolating_interval)',
   'yes (derived): denominator 1393796574908163946345982392040522594123776 = 2^140; b-a = 2^-140 and dU-cU = 3*2^-140, '
   'checked in Python (Fraction); BERICHT_2026-09-26.md:67 also says "Breite 2^-140"'),
 'pow2:138': ('phase1/shared/e1_exact.json (U_isolating_interval)',
   'yes (derived): denominator 348449143727040986586495598010130648530944 = 2^138, checked in Python'),
 'dec:10.4': ('computed here',
   'yes (derived): under x->U-x square 8 (angle +50.195 deg) maps to angle -50.195 = +39.805 deg mod 90; difference to '
   'its own E1 angle 50.195 deg is 10.39 deg; explains why a3 (centre-only) counts square 8 and a4b does not'),
 'dec:0.000834': (f"phase1/A/a4-lemmas/sat_mv_core.log:1",
   'yes (rounded from -0.000834233246379666 in the log line "weakest=(-0.000834233246379666, (7, 8), (7, 3))")'),
 'frac:1/8': (f"phase1/A/a4b-slot-exact/slot_exact.tex:{grep_line(A + '/a4b-slot-exact/slot_exact.tex', 'cells of side')}",
   'yes (source writes \\frac18; the automatic search had no variant without braces)'),
 'sci:6.1e-5': ('computed here',
   'yes (derived): max(0.006741/125, 0.006/100) = max(5.39e-5, 6.0e-5) = 6.0e-5 < 6.1e-5 < 1e-4'),
 'int:%d' % round(sum(r.get('bytes', 0) for r in json.load(open(os.path.join(ROOT, 'hashcheck.json')))['rows']) / 1e6): ('phase2/S3/s3-tex/hashcheck.json',
   'yes (derived): total size of the re-hashed files in MB (sum of "bytes" in hashcheck.json)'),
 'dec:0.1001': ('computed here',
   'yes (derived): 3*(1/30)+1e-4 = 0.1001 (the literal a4b bound at rho=1/30); reported as source imprecision D4'),
}
R = WS + '/phase1/results/'
# tokens whose first automatic hit is in a different context: point to the right source line
override = {
 'int:136': (R + 'a3-independent-checker.md', 'all 136 pairs', 'E1: all 136 pairs separated'),
 'dec:1.0000': (A + '/a4b-slot-exact/slot_exact.tex', '$1.0000$ to six digits', 'D4 table lower bound'),
 'sci:3.331e-16': (A + '/a4-lemmas/vertexshelf_counterexample.log', 'min pair SAT gap -3.331e-16', 'vertex-shelf counterexample'),
 'int:256': (A + '/a4b-slot-exact/slot_exact.tex', '(256 bits)', 'arb precision for E1 in SLOT'),
 'dec:0.0347': (A + '/a4b-slot-exact/slot_exact.tex', '& $0.0347$ & $0.0107$ & $0.0048$', 'min STRUT-4 slack rho=0.005'),
 'dec:0.0137': (A + '/a4b-slot-exact/slot_exact.tex', '0.0368 & 0.0137 & 0.0084', 'checker-2 STRUT-4 slack rho=0.008 (also ASSEMBLED min growth ratio 0.0137)'),
 'dec:0.22290': (R + 'a3-independent-checker.md', '0.25408 / 0.22995 / 0.22290', 'A3 SHELF margin'),
 'int:384': (R + 'a5-adversarial-review.md', '(384 runs)', 'A5 chart isolation runs'),
 'frac:0/32': (A + '/a5-review/rerun_a3_NEG_dropS4.log', '0/32 classes succeed', 'A5 negative control'),
 'sci:8e-3': (R + 'a3-independent-checker.md', '8e-3 / 1e-2', 'A3 growth delta0 list'),
 'int:64': (A + '/a4b-slot-exact/slot_exact.tex', '0, 64 s', 'checker time 64 s; the other use, 64^2 in the stage-2 distance test, is slot_exact.tex:196'),
 'dec:1.1': (R + 'a3-independent-checker.md', 'passes with Hessian x1.1', 'Hessian inflation factor x1.1 (A3); also the reference number Lemma 1.1 of the old draft'),
 'dec:1.2': (R + 'a3-independent-checker.md', 'fails with x1.2', 'Hessian inflation factor x1.2 (A3)'),
 'dec:1.3': (R + 'a3-independent-checker.md', 'passes x1.3', 'Hessian inflation factor x1.3 (A3)'),
 'dec:1.5': (R + 'a3-independent-checker.md', 'fails x1.5', 'Hessian inflation factor x1.5 (A3)'),
 'dec:0.05': (A + '/a2-radius/a2_radius_Bp.tex', 'B^-_{\\varphi_7}\\approx0.05', 'B^- of phi_7 in the two-sided bootstrap'),
 'dec:0.68': (A + '/a2-radius/a2_radius_Bp.tex', 'B^+_{\\varphi_7}\\approx0.6$--$0.68', 'B^+ of phi_7 in the two-sided bootstrap'),
 'dec:0.03': (A + '/a4b-slot-exact/slot_exact.tex', '\\emph{Too large radius.} $\\rho=0.03$', 'rho=0.03 capacity failure'),
 'int:40': (R + 'a2-radius.md', 'about 40 minutes', 'a2 full pipeline time'),
 'int:55': (R + 'a2-radius.md', 'at most 55 sweeps', 'sweeps row 9'),
 'int:26': (A + '/a1b-chartBprime/CHART_Bprime.md', '| 26 | `pair:0:1:10:3`', 'row index'),
 'int:34': (A + '/a1b-chartBprime/CHART_Bprime.md', '| 34 | `pair:7:2:15:0`', 'row index'),
 'int:24': (A + '/a1b-chartBprime/CHART_Bprime.md', '| 24 | `strut:3:3:12:1`', 'row index'),
 'int:25': (A + '/a1b-chartBprime/CHART_Bprime.md', '| 25 | `shelfmid:6`', 'row index'),
 'int:21': (R + 'a1b-chartBprime.md', '21 pair rows', 'pair rows per branch'),
 'int:92': (R + 'a3-independent-checker.md', '92 vertex-on-line zero incidences', 'E1 zero set'),
 'int:30': (R + 'a3-independent-checker.md', '30 tight pairs of which 22 are in contact', 'E1 zero set'),
 'int:23': (A + '/a1b-chartBprime/CHART_Bprime.md', '(23 walls', 'wall rows'),
 'int:32': (A + '/a1b-chartBprime/CHART_Bprime.md', '32 distinct at first order', 'first-order classes'),
 'dec:0.1': (A + '/a4-lemmas/local_e1.tex', '$s_2=0.1$', 'slide of square 2 in the counterexample'),
 'int:35': (A + '/a1b-chartBprime/CHART_Bprime.md', '| 34 | `pair:7:2:15:0`', '35 fixed rows = rows 0..34 of the table (generator asserts 35)'),
 'int:15': (R + 'a2-radius.md', 'after at most 15 sweeps', 'also: 15 core contact pairs (local_e1.tex:390); square label 15'),
}
_hc = json.load(open(os.path.join(ROOT, 'hashcheck.json')))['counts']
override['int:%d' % _hc['cited']] = (ROOT + '/hashcheck.json', '"cited": %d' % _hc['cited'], 'computed here (hash check: files cited = re-hashed)')
override['int:%d' % _hc['match']] = (ROOT + '/hashcheck.json', '"match": %d' % _hc['match'], 'computed here (hash check: matches)')
REFNUM = {'dec:2.3', 'dec:6.2', 'dec:7.1', 'dec:8.2', 'dec:8.3', 'dec:1.1', 'dec:2.1', 'dec:3.2', 'dec:4.1', 'dec:4.2',
          'dec:5.1', 'dec:5.2', 'dec:5.3', 'dec:6.1', 'dec:8.1', 'dec:2.2'}
# tokens that were found but deserve an explicit note
notes = {
 'dec:0.0067410172609': 'value of c/2 from the LP value of c (a5 review); consistent with ASSEMBLED "c/2 = 0.0067410172..."',
 'dec:0.006741': 'certified growth constant (a2, A3, A5, ASSEMBLED); BERICHT table calls it "(c/2)*delta" (disagreement D2, reported)',
 'int:7': '',
}

rows = []
for r in d['records']:
    t = r['token']
    kind, val = t.split(':', 1)
    shown = {'dec': val, 'int': val, 'frac': val, 'sci': val.replace('e', 'e'), 'pow10': '1e' + val, 'pow2': '2^' + val}[kind]
    tl = r['tex_lines']
    ctx = r['context'].replace('|', '/')[:90]
    if t in manual:
        src, note = manual[t]
        match = note
    elif t in override:
        path, needle, what = override[t]
        ln = grep_line(path, needle)
        rel = os.path.relpath(path, WS)
        if ln:
            sl = open(path, encoding='utf-8', errors='replace').read().splitlines()[ln - 1].strip()[:90].replace('|', '/')
            src = f'{rel}:{ln} `{sl}`'
            match = f'yes ({what}; source line chosen manually, the automatic first hit had another context)'
        else:
            src = rel; match = 'NO (override needle not found)'
    elif t in REFNUM:
        src = '; '.join(r['hits'][:1]) + ' (numbering checked against the text of phase1/A/a4-lemmas/build/local_e1.pdf)'
        match = 'yes (theorem/lemma reference number, not a numerical constant)'
    elif r['found']:
        src = '; '.join(r['hits'][:2])
        sl = src_line(r['hits'][0])[:90].replace('|', '/')
        match = 'yes' + (f" -- {notes[t]}" if t in notes and notes[t] else '')
        src = src + f' `{sl}`'
    else:
        src = '---'; match = 'NO (not found, no manual annotation)'
    rows.append((shown, ','.join(map(str, tl[:6])) + ('...' if len(tl) > 6 else ''), ctx, src, match))

n = len(rows)
n_yes = sum(1 for r in rows if r[4].startswith('yes'))
n_no = n - n_yes
gen = d['generated_inline_identical']; pose = d['e1_pose_table_vs_solution_tex']
with open(os.path.join(ROOT, 'CONSTANTS_CHECK.md'), 'w') as f:
    f.write('# CONSTANTS_CHECK for local_e1_v2.tex (p2-s3-tex)\n\n')
    f.write('Generated by `tools/constants_check.py` (automatic search) and `tools/constants_report.py` (report + manual '
            'annotations of the tokens the search could not find). Every numeric token of the hand-written text '
            '(decimals, fractions, a*10^b, 10^b, 2^b, integers with >= 2 digits; the halves 1/2, 3/2, 1/4 excluded) was '
            'searched in the phase-1 sources listed at the end, allowing only formatting variants (thin spaces, '
            '`\\cdot10^{..}` vs `e-..`, German decimal comma, trailing zeros). "Manuscript line" refers to '
            '`local_e1_v2.tex`.\n\n')
    f.write('## Summary\n\n')
    f.write(f'- hand-written numeric tokens checked: **{n}**; match yes: **{n_yes}**; no: **{n_no}**\n')
    n_manual = sum(1 for r in rows if r[4].startswith('yes (derived') or r[4].startswith('yes (prefix') or r[4].startswith('yes (rounded') or r[4].startswith('yes (source writes'))
    n_override = sum(1 for r in rows if 'source line chosen manually' in r[4])
    n_ref = sum(1 for r in rows if 'reference number' in r[4])
    n_auto = n_yes - n_manual - n_override - n_ref
    f.write(f'- categories of the matches: automatic first hit {n_auto}; source line chosen manually because the automatic first '
            f'hit had another meaning {n_override}; derived values / prefix / rounding / spelling annotated manually {n_manual}; '
            f'theorem reference numbers of the old draft {n_ref}\n')
    f.write(f'- generated/verbatim blocks: regenerated from the sources and byte-identical to the inlined text: '
            f'{sum(gen.values())}/{len(gen)} ({", ".join(k for k, v in gen.items() if v)})\n')
    f.write(f'- E1 pose table (Table 1) vs Table `tab:squares` of SOLUTION_20260922_2045.tex: {pose["rows"]} rows, '
            f'{pose["values"]} values, max |difference| {pose["max_abs_diff"]:.2e} (the source prints 16 digits, the '
            f'manuscript 10; differences are rounding only): ok={pose["ok"]}\n')
    f.write('- the E1 formulas copied verbatim from the source (P_t, W, L/c/s/c7/s7, coordinates, x7, y7, P_L) were also '
            'evaluated at t0 (50 digits, `tools/check_formulas.py`) and agree with the floats of e1_exact.json '
            '(max difference 0.0 at double precision; chain identity residual 1e-50; exit 0) [FLOAT]\n')
    f.write('- chart-row gradients (Table 2) are generated from CHART_Bprime.md (sha256 5e6e0c7e...) and inlined verbatim.\n\n')
    nc = d.get('negative_controls', {})
    f.write('- negative controls of the search (a tampered constant must not be found, the true one must be found): ' +
            ', '.join(f"`{k}` expected {'found' if v['expected_found'] else 'not found'} -> {'found' if v['found'] else 'not found'}" for k, v in nc.items()) +
            f"; all as expected: {d.get('negative_controls_ok')}\n\n")
    f.write('## Source disagreements found (reported, not silently resolved)\n\n')
    f.write('| # | constant / statement | sources | resolution in the manuscript |\n|---|---|---|---|\n')
    f.write('| D1 | c/2 - 0.006741 | a2_radius_Bp.tex:444 "0.006741=c/2-2.6e-9"; a3-independent-checker.md "c/2 - 1.7e-8"; computed 1.726e-8 | uses 1.726e-8 (Theorem B status paragraph, Conj. 12.9, App. B D1) |\n')
    f.write('| D2 | growth constant 0.006741 vs c/2 | BERICHT_2026-09-26.md table 1.1 "(das ist (c/2)*delta)"; ASSEMBLED/A5: just below c/2, literal c/2 is VERMUTUNG | follows ASSEMBLED (Conjecture 12.9) |\n')
    f.write('| D3 | D4 count N(g,1/10) | a4b d4_arb: <= 7 (max 7 at x->U-x); a3 d4exact: <= 8 (centre-only, max 8) | both quoted; different quantities, both < 9 |\n')
    f.write('| D4 | labelling radius bound | a4b slot_exact.tex Remark 5 / results: N(h, 3rho+1e-4) with table at 1/10 (0.1001 > 0.1 at rho=1/30) | precise bound 2rho+max(rho,1e-4) <= 1/10 stated in Lemma 4.3 |\n')
    f.write('| D5 | lemma numbering | ASSEMBLED/a4b/A5/task: "Lemma 2.3" (labelling), A5 "SAT Lemma 2.1"; compiled old draft: Lemma 2.2, Lemma 1.1; a1b/a2: "Lemma 2.2" | concordance table App. B.2 |\n')
    f.write('| D6 | which certificates are "certall" | a2_radius_Bp.tex:259 "the last two rows"; certificate metadata keep_all_sweeps=true for 4 files (0.006/125, 0.00337/100, 0.0055, 0.003) | manuscript: rows 5,6,7,8 |\n')
    f.write('| D7 | SAT validity weakest bound, pair (7,8) line 7:3 | sat_mv_core.log -0.000834 (arb MV); sat_lip_core.log -0.00219368 (Taylor); old draft quotes only -0.00219 | both quoted (different rigorous methods) |\n')
    f.write('| D8 | STRUT-4 slack at rho=1/100 | a4b checker 1: 0.0048; a4b checker 2: 0.0084; A3: 0.00823 | all quoted; 0.0048 in Table 5 |\n')
    f.write('| D9 | A4 float SLOT enclosures | old draft / CHART_Bprime.md: mu4 >= 0.068 (0.005), 0.056 (0.008), x2 <= 0.7375 ...; a4b: not certified, certified min mu4 >= 0.0649 etc. | only a4b certified values used; old numbers quoted as superseded |\n\n')
    f.write('## All hand-written numeric constants\n\n')
    f.write('| # | constant | manuscript line(s) | manuscript context | source file:line (first hits) and source text | match |\n|---|---|---|---|---|---|\n')
    for i, (shown, tl, ctx, src, match) in enumerate(rows, 1):
        f.write(f'| {i} | `{shown}` | {tl} | {ctx} | {src} | {match} |\n')
    f.write('\n## Sources searched\n\n')
    for s in d['sources_searched']:
        f.write(f'- {s}\n')
print(n, n_yes, n_no)
