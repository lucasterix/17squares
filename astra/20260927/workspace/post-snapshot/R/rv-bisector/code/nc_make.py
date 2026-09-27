"""rv-bisector: build (a) checker SOURCE variants of g4b's check_l3_bf.cpp / check_arch_bf_far.cpp (each edit must match
exactly once), (b) tampered CERTIFICATE files from cert/l3bf_49_50_355_365.jsonl. Nothing in g4b's directory is touched."""
import json, os, hashlib
G = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
R = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector'
os.makedirs(R + '/code/nc', exist_ok=True); os.makedirs(R + '/runs/nc', exist_ok=True)


def variant(src, dst, edits):
    s = open(src).read()
    for old, new in edits:
        assert s.count(old) == 1, (dst, old[:60], s.count(old))
        s = s.replace(old, new)
    open(dst, 'w').write(s)
    print('wrote', os.path.basename(dst), hashlib.sha256(s.encode()).hexdigest()[:16])


L3 = G + '/checker/check_l3_bf.cpp'
AR = G + '/checker/check_arch_bf_far.cpp'
BIS_L3 = "            if (na.k == 0) { nx = cm; ny = sm; } else { nx = -sm; ny = cm; }"
FUDGE = "        rhoS[0] = dcos(scal(half, r)) - dconst(pt(1e-5));   // bisector row rhs (Lemma lem:bisector); 1e-5 >= 3.1e-6"
WDEF = "static const double W_DEG = 0.1;               // w_rel = w_fr (the double 0.1 is > 1/10: boxes cover the domain)"
KBB = "static const double KAPPA_BB = 0.0017455;      // >= sin(0.1 deg), checked at start"
KFF = "static const double KAPPA_FF = 0.0034908;      // >= sin(0.2 deg), checked at start"
variant(L3, R + '/code/nc/v0_orig.cpp', [])
variant(L3, R + '/code/nc/v1_w02.cpp', [(WDEF, "static const double W_DEG = 0.2;   // NC: WRONG WINDOW (boxes 2x wider than the certificates')"),
                                         (KBB, "static const double KAPPA_BB = 0.0034908;"), (KFF, "static const double KAPPA_FF = 0.0069813;")])
variant(L3, R + '/code/nc/v2_axisswap.cpp', [(BIS_L3, "            if (na.k != 0) { nx = cm; ny = sm; } else { nx = -sm; ny = cm; }   // NC: bisector axis swapped")])
variant(L3, R + '/code/nc/v3_negbar.cpp', [(BIS_L3, "            if (na.k == 0) { nx = -cm; ny = -sm; } else { nx = sm; ny = -cm; }   // NC: bisector negated")])
variant(L3, R + '/code/nc/v4_nofudge.cpp', [(FUDGE, "        rhoS[0] = dcos(scal(half, r));   // REVIEW: sharp bisector row, no fudge")])
variant(L3, R + '/code/nc/v6_bigfudge.cpp', [(FUDGE, "        rhoS[0] = dcos(scal(half, r)) - dconst(pt(1e-3));   // sensitivity: fudge 1e-3")])
variant(L3, R + '/code/nc/v5_crashfix.cpp', [
    ("        JP jp(line);\n        J d = jp.parse();\n        if (d.at(\"sub\").str != S.name) { fprintf(stderr, \"wrong sub in line %ld\\n\", nline); return 3; }",
     "        JP jp(line);\n        J d;\n        try {\n            d = jp.parse();\n            (void)d.at(\"sub\"); (void)d.at(\"w\"); (void)d.at(\"target\"); (void)d.at(\"variant\"); (void)d.at(\"slab\");\n            (void)d.at(\"t0\"); (void)d.at(\"g0\"); (void)d.at(\"status\"); (void)d.at(\"orth\"); (void)d.at(\"tree\");\n        } catch (std::exception& e) { fprintf(stderr, \"malformed certificate line %ld: %s\\n\", nline, e.what()); return 3; }\n        if (d.at(\"sub\").str != S.name) { fprintf(stderr, \"wrong sub in line %ld\\n\", nline); return 3; }")])
# arch far checker: original (compiled with the [10,80] flags) and WRONG WINDOW 1 deg (statement FALSE: FLOAT window of Q3/Q4 is 0.605 deg)
WDEF_A = "static const double W_DEG = 0.1;               // w_rel = w_fr (the double 0.1 is > 1/10: boxes cover the domain)"
variant(AR, R + '/code/nc/a0_orig.cpp', [])
variant(AR, R + '/code/nc/a1_w1.cpp', [(WDEF_A, "static const double W_DEG = 1.0;   // NC: window 1 deg (statement false)"),
                                        ("static const double KAPPA_BB = 0.0017455;      // >= sin(0.1 deg), checked at start", "static const double KAPPA_BB = 0.0174533;"),
                                        ("static const double KAPPA_FF = 0.0034908;      // >= sin(0.2 deg), checked at start", "static const double KAPPA_FF = 0.0348996;")])
BIS_A = "            if (na.k == 0) { nx = cm; ny = sm; } else { nx = -sm; ny = cm; }"
variant(AR, R + '/code/nc/a2_axisswap.cpp', [(BIS_A, "            if (na.k != 0) { nx = cm; ny = sm; } else { nx = -sm; ny = cm; }   // NC: bisector axis swapped")])

# ---- tampered certificate files (local L3 bisector file)
lines = [l for l in open(G + '/cert/l3bf_49_50_355_365.jsonl') if l.strip()]
recs = [json.loads(l) for l in lines]
k0 = next(k for k, d in enumerate(recs) if len(d['tree']) >= 3)
d = json.loads(lines[k0]); tc = next(t for t, e in enumerate(d['tree']) if e[1]); rows = d['tree'][tc][1][0][1]
print('k0', k0, 'key', d['t0'], d['g0'], d['orth'], 'first cert node', tc, 'basis has SL1:', 'SL1' in rows, 'NL1_00' in rows, 'TL1_01+' in rows)


def write(name, ls):
    fn = R + '/runs/nc/%s.jsonl' % name
    open(fn, 'w').write(''.join(ls)); return fn


# A1: separation row SL1 replaced by the (weak) cell row NL1_00 -> the basis LP has no separation for link L1
d = json.loads(lines[k0]); rows = d['tree'][tc][1][0][1]
rep = 'NL1_00' if 'NL1_00' not in rows else 'NL1_60'
rows[rows.index('SL1')] = rep; ls = list(lines); ls[k0] = json.dumps(d) + '\n'; write('A1_row_SL1_to_' + rep, ls)
# A2: SL1 replaced by a transverse cell row of the same link
d = json.loads(lines[k0]); rows = d['tree'][tc][1][0][1]
rep = 'TL1_01+' if 'TL1_01+' not in rows else 'TL1_01-'
rows[rows.index('SL1')] = rep; ls = list(lines); ls[k0] = json.dumps(d) + '\n'; write('A2_row_SL1_to_T', ls)
# A3: a containment row replaced by another valid containment row (W3yhi -> W3ylo)
d = json.loads(lines[k0]); rows = d['tree'][tc][1][0][1]
if 'W3yhi' in rows and 'W3ylo' not in rows:
    rows[rows.index('W3yhi')] = 'W3ylo'; ls = list(lines); ls[k0] = json.dumps(d) + '\n'; write('A3_row_W3yhi_to_W3ylo', ls)
# B: window field
d = json.loads(lines[k0]); d['w'] = '1/20'; ls = list(lines); ls[k0] = json.dumps(d) + '\n'; write('B_window_1_20', ls)
# C1: t0 <-> g0 swapped (option swap; 71/2 = 35.5 is outside [49,50])
d = json.loads(lines[k0]); d['t0'], d['g0'] = d['g0'], d['t0']; ls = list(lines); ls[k0] = json.dumps(d) + '\n'; write('C1_t0_g0_swapped', ls)
# C2: t0 of two roots with the same (g0, orth) swapped (49 <-> 197/4): certificates verified on each other's slab
d0 = recs[k0]
k1 = next(k for k, e in enumerate(recs) if e['g0'] == d0['g0'] and e['orth'] == d0['orth'] and e['t0'] != d0['t0'])
da, db = json.loads(lines[k0]), json.loads(lines[k1]); da['t0'], db['t0'] = db['t0'], da['t0']
ls = list(lines); ls[k0] = json.dumps(da) + '\n'; ls[k1] = json.dumps(db) + '\n'; write('C2_t0_swapped_between_roots', ls)
print('C2 roots', k0, (recs[k0]['t0'], recs[k0]['g0'], recs[k0]['orth']), k1, (recs[k1]['t0'], recs[k1]['g0'], recs[k1]['orth']))
# D: 'variant' key removed (the crash case)
d = json.loads(lines[1]); del d['variant']; ls = list(lines); ls[1] = json.dumps(d) + '\n'; write('D_no_variant_key', ls)
# E: variant field present but wrong value
d = json.loads(lines[1]); d['variant'] = 'original'; ls = list(lines); ls[1] = json.dumps(d) + '\n'; write('E_variant_original', ls)
# F: an ORIGINAL-engine certificate line (from cert/l3_t4950_g3600.jsonl) given a forged variant field and a domain slab inside [49,50]x[35.5,36.5]
orig = json.loads(open(G + '/cert/l3_t4950_g3600.jsonl').readline())
orig['variant'] = 'bisector'; orig['orth'] = 0
ls = list(lines); ls[0] = json.dumps(orig) + '\n'; write('F_forged_original_engine_line', ls)
print('F orig keys', orig['t0'], orig['g0'], 'tree nodes', len(orig['tree']), 'first basis rows', orig['tree'][next(t for t, e in enumerate(orig['tree']) if e[1])][1][0][1][:12])
print('done')
