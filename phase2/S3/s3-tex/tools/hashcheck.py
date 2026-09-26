#!/usr/bin/env python3
"""Data-availability appendix for local_e1_v2.tex.

For every file cited in the manuscript: look up the SHA-256 recorded in the phase-1 MANIFEST.json files
(own 'files' sections and 'external_inputs'/'external_reference_files' sections), re-hash the file on disk,
and compare. Writes ../gen/data_table.tex (LaTeX longtable), ../hashcheck.json and prints a summary.
Exit code 0 iff no cited file is missing and no MANIFEST hash disagrees with the file on disk.
Negative control: a tampered copy of one small file (in memory) must NOT match its MANIFEST hash.
"""
import hashlib, json, os, sys, time

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
A = WS + '/phase1/A'
REPO_SRC = ('/Users/lucas/Documents/ChatGPT/maths/17squares/archive/packing17_proof_7pc6f5x7/reviews/'
            'coord_snapshot_20260922_r2/SOLUTION_20260922_2045.tex')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..')

MANIFESTS = {d: A + '/' + d + '/MANIFEST.json' for d in
             ('a1b-chartBprime', 'a2-radius', 'a3-checker', 'a4-lemmas', 'a4b-slot-exact', 'a5-review')}
MANIFESTS['a1-exact-cones'] = A + '/a1-exact-cones/MANIFEST.json'

index = {}   # abs path -> list of (manifest label, sha)
def add(path, sha, label):
    index.setdefault(os.path.normpath(path), []).append((label, sha))

for label, mp in MANIFESTS.items():
    if not os.path.exists(mp):
        continue
    m = json.load(open(mp))
    base = os.path.dirname(mp)
    for rel, v in m.get('files', {}).items():
        sha = v['sha256'] if isinstance(v, dict) else v
        add(os.path.join(base, rel), sha, label)
    for key in ('external_inputs', 'external_reference_files', 'input'):
        ext = m.get(key)
        if isinstance(ext, dict):
            for p, v in ext.items():
                sha = v['sha256'] if isinstance(v, dict) else v
                if isinstance(sha, str) and len(sha) == 64 and os.path.isabs(p):
                    add(p, sha, label + ':' + key)
        elif isinstance(ext, list):
            for item in ext:
                if isinstance(item, dict) and 'path' in item and 'sha256' in item:
                    add(item['path'], item['sha256'], label + ':' + key)
# the repository source: its own .sha256 file
src_sha_file = os.path.join(os.path.dirname(REPO_SRC), 'SOLUTION_20260922_2045.sha256')
for ln in open(src_sha_file):
    parts = ln.split()
    if len(parts) == 2 and parts[1] in ('SOLUTION_20260922_2045.tex', 'SOLUTION.tex'):
        add(REPO_SRC, parts[0], 'repo:SOLUTION_20260922_2045.sha256')
# e1_exact.json.sha256
for ln in open(WS + '/phase1/shared/e1_exact.json.sha256'):
    parts = ln.split()
    if len(parts) == 2:
        add(WS + '/phase1/shared/e1_exact.json', parts[0], 'shared:e1_exact.json.sha256')

# MANIFEST hashes reported in the phase-1 result files (results/<label>.md, key_numbers / summary)
REPORTED = {A + '/a5-review/MANIFEST.json': '3bca444e7230fe3664bcabbd99f04b343549913776d46d27cdc5b7b07a7b29cc',
            A + '/a3-checker/MANIFEST.json': 'e05a35d7b8b27aa55d06659f84d4fda85e687b92d37890bdffda3fa6eedf65ca',
            A + '/a2-radius/MANIFEST.json': '9fd778a61db0f61bb9ccdd021f277a7e8128e3d7638f9b5271d76a0c5574fe3b',
            A + '/a1b-chartBprime/MANIFEST.json': '7a0cbfaea5257f757a5845e3dd5570142fd96eaa3606c92bcd6c947f251e9e56'}
for p_, s_ in REPORTED.items():
    add(p_, s_, 'results-md')

def P(*parts):
    return os.path.join(*parts)

groups = [
 ('E1 exact data (Prop.~\\ref{prop:e1})', [
   WS + '/phase1/shared/e1_exact.json', REPO_SRC,
   A + '/a1b-chartBprime/a1_orig/e1_exact.py',
   A + '/a3-checker/e1check.mjs', A + '/a3-checker/klib.mjs', A + '/a3-checker/geom.mjs',
   A + '/a3-checker/out/e1check.json', A + '/a3-checker/logs/final/e1check.log']),
 ('$D_4$ tables (Prop.~\\ref{prop:d4})', [
   A + '/a4b-slot-exact/d4_arb.py', A + '/a4b-slot-exact/d4_arb.json', A + '/a4b-slot-exact/runs/d4_arb.log',
   A + '/a4b-slot-exact/d4_float_crosscheck.py', A + '/a4b-slot-exact/runs/d4_float_crosscheck.log',
   A + '/a3-checker/d4exact.mjs', A + '/a3-checker/out/d4exact.json', A + '/a3-checker/logs/final/d4exact.log']),
 ('STRUT/SHELF float checks, vertex-shelf counterexample (Lemmas~\\ref{lem:strut}, \\ref{lem:shelf}, Remark~\\ref{rem:vertexshelf})', [
   A + '/a4-lemmas/strut_shelf_check.py', A + '/a4-lemmas/strut_shelf_check.log',
   A + '/a4-lemmas/vertexshelf_counterexample.py', A + '/a4-lemmas/vertexshelf_counterexample.log',
   A + '/a1b-chartBprime/relaxation_control.py', A + '/a1b-chartBprime/run_relaxation_control.log']),
 ('Family ranges (Prop.~\\ref{prop:family}(d), \\textsf{[FLOAT]}) and lemma sanity checks', [
   A + '/a4-lemmas/family_gaps.py', A + '/a4-lemmas/pocket9.py', A + '/a4-lemmas/pocket9.log',
   A + '/a4-lemmas/s2max_check.log', A + '/a3-checker/lemma_float.py', A + '/a3-checker/logs/final/FLOAT_lemma_shelf.log']),
 ('SAT-branch validity, $r=17/1000$ (Lemma~\\ref{lem:satvalid})', [
   A + '/a4-lemmas/sat_validity_mv.py', A + '/a4-lemmas/sat_validity_lip.py', A + '/a4-lemmas/e1_arb.py',
   A + '/a4-lemmas/sat_mv_core.log', A + '/a4-lemmas/sat_lip_core.log',
   A + '/a3-checker/coresat.mjs', A + '/a3-checker/out/coresat_r17_1000.json',
   A + '/a3-checker/logs/final/coresat_r17_1000.log', A + '/a5-review/a5_satvalid.py', A + '/a5-review/satvalid_r17.json']),
 ('SLOT-CONFINEMENT (Theorem~\\ref{thm:slot})', [
   A + '/a4b-slot-exact/e1arb.py', A + '/a4b-slot-exact/search_bb.py', A + '/a4b-slot-exact/search_slot.py',
   A + '/a4b-slot-exact/combin.py', A + '/a4b-slot-exact/check_exact.py', A + '/a4b-slot-exact/check2_vertex.py',
   A + '/a4b-slot-exact/cert_bb_rho0.005_L4.npz', A + '/a4b-slot-exact/cert_slot_rho0.005_L4.npz',
   A + '/a4b-slot-exact/cert_bb_rho0.008_L4.npz', A + '/a4b-slot-exact/cert_slot_rho0.008_L4.npz',
   A + '/a4b-slot-exact/cert_bb_rho0.01_L5.npz', A + '/a4b-slot-exact/cert_slot_rho0.01_L5.npz',
   A + '/a4b-slot-exact/final_bins_rho0.01_L5.npz',
   A + '/a4b-slot-exact/check_exact_rho0.005_L4.json', A + '/a4b-slot-exact/check_exact_rho0.008_L4.json',
   A + '/a4b-slot-exact/check_exact_rho0.01_L5.json',
   A + '/a4b-slot-exact/check2_rho0.01_L5_part0-2.json', A + '/a4b-slot-exact/check2_rho0.01_L5_part1-2.json',
   A + '/a4b-slot-exact/runs/CHECK_rho0.005.log', A + '/a4b-slot-exact/runs/CHECK_rho0.008.log',
   A + '/a4b-slot-exact/runs/CHECK_rho0.01.log',
   A + '/a4b-slot-exact/runs/CHECK2_rho0.01_L5_part0.log', A + '/a4b-slot-exact/runs/CHECK2_rho0.01_L5_part1.log',
   A + '/a4b-slot-exact/runs/exit_codes.txt', A + '/a4b-slot-exact/runs/exit_codes_check2.txt',
   A + '/a4b-slot-exact/negctl_family.py', A + '/a4b-slot-exact/negctl_joint.py',
   A + '/a4b-slot-exact/make_tampered_slot.py', A + '/a4b-slot-exact/run_all.sh', A + '/a4b-slot-exact/run_check2.sh',
   A + '/a4b-slot-exact/slot_exact.tex',
   A + '/a3-checker/slotcheck.mjs', A + '/a3-checker/slotcombi.mjs', A + '/a3-checker/slotsat.mjs',
   A + '/a3-checker/out/slotcheck_rho0.01_L5.json', A + '/a3-checker/logs/final/slot_rho0.01_L5.log',
   A + '/a3-checker/logs/final/slotcombi_rho0.01_L5.log', A + '/a3-checker/logs/final/slotsat_rho0.01_L5.log',
   A + '/a3-checker/logs/final/exit_codes_extra.txt']),
 ("Chart $B'$, zero cones, moduli, necessity (Section~\\ref{sec:chartB}, Theorem~\\ref{thm:cones}, Props.~\\ref{prop:moduli}, \\ref{prop:nec})", [
   A + '/a1b-chartBprime/CHART_Bprime.md', A + '/a1b-chartBprime/chart.py', A + '/a1b-chartBprime/kfield.py',
   A + '/a1b-chartBprime/cones.py', A + '/a1b-chartBprime/certs_Bprime.json',
   A + '/a1b-chartBprime/moduli_exact.py', A + '/a1b-chartBprime/moduli_Bprime.json',
   A + '/a1b-chartBprime/cones_extra.py', A + '/a1b-chartBprime/cones_extra_Bprime.json',
   A + '/a1b-chartBprime/rows_exact_Bprime.json', A + '/a1b-chartBprime/hessian_distinct.py',
   A + '/a1b-chartBprime/hessian_distinct_Bprime.json', A + '/a1b-chartBprime/make_checker.py',
   A + '/a1b-chartBprime/check_certs_Bprime.py', A + '/a1b-chartBprime/run_check_certs_Bprime.log',
   A + '/a1b-chartBprime/run_all.sh', A + '/a1b-chartBprime/run_all.log',
   A + '/a1b-chartBprime/a1b_zero_cones_Bprime.tex',
   A + '/a3-checker/certcheck.mjs', A + '/a3-checker/extracheck.mjs', A + '/a3-checker/secondorder.mjs',
   A + '/a3-checker/out/certcheck.json', A + '/a3-checker/logs/final/certcheck.log',
   A + '/a3-checker/logs/final/extracheck.log', A + '/a3-checker/logs/final/secondorder.log']),
 ('Hessian bounds (Prop.~\\ref{prop:hessbounds})', [
   A + '/a2-radius/hessbox.py', A + '/a2-radius/hess_bounds_1_200.json', A + '/a2-radius/hess_bounds_7_1000.json',
   A + '/a2-radius/hess_bounds_1_125.json', A + '/a2-radius/hess_bounds_1_100.json',
   A + '/a2-radius/hess_bounds_3_250.json', A + '/a2-radius/hess_bounds_17_1000.json',
   A + '/a2-radius/hess_signed_1_125.json', A + '/a2-radius/hess_signed_1_100.json', A + '/a2-radius/compare_hess.py',
   A + '/a3-checker/hessbound.mjs', A + '/a3-checker/out/hessbound.json', A + '/a3-checker/logs/final/hessbound.log',
   A + '/a3-checker/hess_fd_validate.py']),
 ('Face-LP radius (Cor.~\\ref{cor:face})', [
   A + '/a2-radius/radius_face.py', A + '/a2-radius/radius_face_1_125.json', A + '/a2-radius/radius_face_1_125.log',
   A + '/a3-checker/facecheck.mjs', A + '/a3-checker/out/facecheck.json', A + '/a3-checker/logs/final/facecheck.log']),
 ('Bootstrap certificates (Theorem~\\ref{thm:certs}) and rule-5 controls', [
   A + '/a2-radius/a2common.py', A + '/a2-radius/bootstrap.py', A + '/a2-radius/bootstrap2.py',
   A + '/a2-radius/bootstrap_eps0_1_d1_100.json', A + '/a2-radius/bootstrap_eps0_1_d1_125.json',
   A + '/a2-radius/bootstrap_eps6741_1000000_d1_200.json', A + '/a2-radius/bootstrap_eps6741_1000000_d7_1000.json',
   A + '/a2-radius/bootstrap_eps6_1000_d1_125.json', A + '/a2-radius/bootstrap_eps337_100000_d1_100.json',
   A + '/a2-radius/bootstrap_eps55_10000_d1_125_hinf101_100.json',
   A + '/a2-radius/bootstrap_eps3_1000_d1_100_hinf101_100.json',
   A + '/a2-radius/bootstrap_2s_eps6741_1000000_d1_125.json', A + '/a2-radius/bootstrap_2s_eps6_1000_d1_100.json',
   A + '/a2-radius/check_a2.py', A + '/a2-radius/check_a2_final.log', A + '/a2-radius/check_a2_result.json',
   A + '/a2-radius/check_a2_try5_oldpolybounds.log', A + '/a2-radius/robust2s_check.py',
   A + '/a2-radius/robust2s_check.log', A + '/a2-radius/genuine_configs.py', A + '/a2-radius/genuine_configs.json',
   A + '/a2-radius/run_all.sh', A + '/a2-radius/a2_results.json', A + '/a2-radius/a2_radius_Bp.tex',
   A + '/a3-checker/bootreplay.mjs', A + '/a3-checker/genuinecheck.mjs',
   A + '/a3-checker/logs/final/genuinecheck.log', A + '/a3-checker/logs/final/exit_codes.txt',
   A + '/a3-checker/logs/final/rp_eps0_d100.log', A + '/a3-checker/logs/final/rp_eps0_d125.log',
   A + '/a3-checker/logs/final/rp_c2_d200.log', A + '/a3-checker/logs/final/rp_c2_d7.log',
   A + '/a3-checker/logs/final/rp_006_d125.log', A + '/a3-checker/logs/final/rp_00337_d100.log',
   A + '/a3-checker/logs/final/rp_0055_d125_h101.log', A + '/a3-checker/logs/final/rp_003_d100_h101.log',
   A + '/a3-checker/logs/final/rp2s_c2_d125.log', A + '/a3-checker/logs/final/rp2s_006_d100.log',
   A + '/a3-checker/logs/final/rp2s_c2_d125_widen.log', A + '/a3-checker/logs/final/rp2s_006_d100_widen.log',
   A + '/a3-checker/logs/final/rp2s_c2_AT_d100.log', A + '/a3-checker/logs/final/rp2s_c2_AT_d100_widen.log',
   A + '/a3-checker/logs/final/NEG_rp_eps0_dropS4.log', A + '/a3-checker/logs/final/NEG_rp_eps0_dropS13.log',
   A + '/a3-checker/logs/final/NEG_rp_eps0_dropshelf.log', A + '/a3-checker/logs/final/NEG_rp_eps0_delta17.log',
   A + '/a3-checker/logs/final/NEG_rp_eps0_hess_x3.log', A + '/a3-checker/logs/final/NEG_rp2s_dropS4.log',
   A + '/a3-checker/logs/final/NEG_rp2s_false_eps0137.log',
   A + '/a5-review/a3copy/bootreplay.mjs', A + '/a5-review/rerun_a3_rp_eps0_d100.log',
   A + '/a5-review/rerun_a3_rp2s_c2_d125.log', A + '/a5-review/rerun_a3_NEG_dropS4.log']),
 ('MANIFEST files of the phase-1 directories', [
   A + '/a1b-chartBprime/MANIFEST.json', A + '/a2-radius/MANIFEST.json', A + '/a3-checker/MANIFEST.json',
   A + '/a4-lemmas/MANIFEST.json', A + '/a4b-slot-exact/MANIFEST.json', A + '/a5-review/MANIFEST.json']),
 ('Reviews, assembly and old drafts', [
   A + '/LOCAL_E1_ASSEMBLED.md', A + '/a4-lemmas/local_e1.tex', A + '/a3-checker/STATE.md',
   A + '/a5-review/STATE.md',
   A + '/a5-review/a5_break.py', A + '/a5-review/a5_power_chart.py']),
]

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

t0 = time.process_time()
rows = []
counts = {'cited': 0, 'rehashed': 0, 'match': 0, 'mismatch': 0, 'not_in_manifest': 0, 'missing': 0,
          'manifest_internal_disagreement': 0}
for gname, files in groups:
    for p in files:
        counts['cited'] += 1
        p = os.path.normpath(p)
        rec = {'group': gname, 'path': p, 'rel': os.path.relpath(p, WS) if p.startswith(WS) else p}
        ents = index.get(p, [])
        rec['manifest'] = ents
        shas = sorted(set(s for _, s in ents))
        if len(shas) > 1:
            counts['manifest_internal_disagreement'] += 1
        if not os.path.exists(p):
            rec['status'] = 'MISSING'
            counts['missing'] += 1
        else:
            rec['bytes'] = os.path.getsize(p)
            rec['sha256_now'] = sha(p)
            counts['rehashed'] += 1
            if not ents:
                rec['status'] = 'NOT-IN-MANIFEST'
                counts['not_in_manifest'] += 1
            elif all(s == rec['sha256_now'] for s in shas):
                rec['status'] = 'MATCH'
                counts['match'] += 1
            else:
                rec['status'] = 'MISMATCH'
                counts['mismatch'] += 1
        rows.append(rec)

# negative control: tamper one byte of a small file in memory
ctl_path = A + '/a3-checker/logs/final/exit_codes.txt'
data = bytearray(open(ctl_path, 'rb').read()); data[0] ^= 1
tampered = hashlib.sha256(bytes(data)).hexdigest()
ctl_expected = [s for _, s in index.get(os.path.normpath(ctl_path), [])]
negctl_ok = bool(ctl_expected) and all(tampered != s for s in ctl_expected)
counts['negative_control_tampered_copy_rejected'] = negctl_ok
cpu = time.process_time() - t0
counts['cpu_seconds'] = round(cpu, 2)

json.dump({'counts': counts, 'rows': rows}, open(os.path.join(OUT, 'hashcheck.json'), 'w'), indent=1)

def tt(s):
    return s.replace('\\', '/').replace('_', '\\_').replace('#', '\\#').replace('&', '\\&')

with open(os.path.join(OUT, 'gen', 'data_table.tex'), 'w') as f:
    f.write('% generated by tools/hashcheck.py\n')
    f.write('\\begin{longtable}{@{}>{\\raggedright\\arraybackslash}p{7.3cm}>{\\raggedright\\arraybackslash}p{8.4cm}@{}}\n\\toprule\nfile (relative to \\WS) & SHA-256 (MANIFEST) and re-hash status\\\\\n\\midrule\\endhead\n')
    for gname, files in groups:
        f.write('\\multicolumn{2}{@{}p{15.7cm}@{}}{\\textbf{' + gname + '}}\\\\\n')
        for rec in [r for r in rows if r['group'] == gname]:
            ents = rec['manifest']
            shas = sorted(set(s for _, s in ents))
            src = ', '.join(sorted(set(l.split(':')[0] for l, _ in ents))) if ents else '---'
            shown = shas[0] if shas else rec.get('sha256_now', '---')
            st = rec['status']
            f.write('\\scriptsize\\path{' + rec['rel'] + '} & \\scriptsize\\texttt{' + shown[:32] + '}\\newline\\texttt{'
                    + shown[32:] + '} [' + st + ('; ' + tt(src) if ents else '') + ']\\\\\n')
    f.write('\\bottomrule\n\\end{longtable}\n')

print(json.dumps(counts))
bad = counts['missing'] + counts['mismatch'] + counts['manifest_internal_disagreement']
sys.exit(0 if (bad == 0 and negctl_ok) else 1)
