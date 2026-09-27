"""SHA-256 of every file of the strand (except MANIFEST.json itself) -> MANIFEST.json, with provenance of copied inputs."""
import hashlib, json, os, time
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
PROV = {
    'data/atlas_configs.jsonl': 'copy of phase2/G/g4a-atlas-m2/data/atlas_configs.jsonl (235 variants, 68 levels)',
    'data/atlas_table.json': 'copy of phase2/G/g4a-atlas-m2/data/atlas_table.json (claimed statuses)',
    'data/atlas_reps.json': 'copy of phase2/G/g4a-atlas-m2/data/atlas_reps.json',
    'data/e1_exact.json': 'copy of phase2/G/g4a-atlas-m2/data/e1_exact.json (exact E1 in K = Q[t]/(P_t))',
    'data/hword_ident.json': 'copy of phase2/G/g4a-atlas-m2/runs/hword_ident.json (FLOAT h-word roles, reference only)',
    'data/local_radii_w3_20_ra7_100.json': 'copy of phase2/G/g4a-atlas-m2/runs/local_radii_w3_20_ra7_100.json (reference only)',
    'data/arch_scan.json': 'copy of phase2/G/g4a-atlas-m2/runs/arch_scan.json (reference only)',
    'data/burns_F2_exact.json': 'copy of phase2/S4/s42-burns/ref/burns_F2_exact.json (S4.2 Burns frame, positive control)',
    'data/g4b_basins_all_copy.json': 'copy of phase2/G/g4b-l3-cantrell/data/basins_all_copy.json (B004/B006 frames, positive controls)',
    'data/polished_0_235.jsonl': 'OUTPUT polish.py: exact rational polished data (60-digit simplified Newton)',
    'runs/polish_0_235.json': 'OUTPUT polish.py: residuals, ranks, exact feasibility (arb) of scaled polished / float data',
    'runs/scan_float.json': 'OUTPUT scan_float.py: FLOAT embeddings (type, D4, roles) and float slacks',
    'runs/member_arb.json': 'OUTPUT member_arb.py: PRIMARY exact membership (arb), r_cert, chart distance bounds',
    'runs/member_iv.json': 'OUTPUT member_iv.py: INDEPENDENT CHECKER (mpmath.iv) verdicts',
    'runs/nc.json': 'OUTPUT nc.py: negative controls',
    'runs/level_table.json': 'OUTPUT make_table.py: level -> theorem -> status, slacks, radii',
    'runs/level_table.md': 'OUTPUT make_table.py (markdown)',
    'runs/near_miss.json': 'OUTPUT near_miss.py: FLOAT near misses of uncovered variants',
    'tex/le4_atlas_exact.tex': 'OUTPUT make_tex.py: English note (lemmas + table)',
    'tex/le4_atlas_exact.pdf': 'tectonic build of the note',
}
files = {}
for root, dirs, fs in os.walk(ME):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for f in sorted(fs):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, ME)
        if rel == 'MANIFEST.json':
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        files[rel] = dict(sha256=h, bytes=os.path.getsize(p), note=PROV.get(rel, ''))
json.dump(dict(strand='le4-atlas-exact', created=time.strftime('%Y-%m-%d %H:%M:%S'), n_files=len(files), files=files),
          open(ME + '/MANIFEST.json', 'w'), indent=1)
print('manifest', len(files), 'files')
