"""snredock input pinning, version fetch_inputs_v1.

Copies every input that SN-REDOCK reads or executes from an IMMUTABLE git blob (full commit id + path, read-only
`git show <commit>:<path>`; no fetch, no network) into inputs/, checks the sha256 of the committed bytes against the
expected value, and writes inputs/INPUTS.json (commit, source path, copy path, sha256, role).
The directory layout of the retro admission tools is preserved (inputs/retro/ mirrors
teams/team-b/runs/20260924-06/retro/) because exact_admit_n_v2.py and verify_rational_packing_n_v2.py locate
their verifier and reference_U.json relative to their own directory; the master verifier likewise reads
reference_U.json from its own directory (inputs/master/).
usage (from the repository root or anywhere):  python fetch_inputs_v1.py [--check]
  --check: do not write; re-verify that every copy on disk has the pinned sha256 (exit 1 otherwise).
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))

# (role, full commit, source path, copy path relative to inputs/, expected sha256 of the committed bytes)
PINS = [
    ('kernel (energy, PRNG); called unchanged by sn_redock_v1.js', 'e51c611d6345a95a415ab5f856ece2b05156a0ea',
     'teams/team-b/runs/20260924-04/cons-obst/lib/core_v1.js', 'core_v1.js',
     'd517369f6d942c49c463112546a7c7ae279628c89e3a3fd84d8a8171eb4257ce'),
    ('E1V: exact rational admissible packing at L = V (seed pieces, positive control)', '532630f17e9535d243be44a00e4347a9252f4e56',
     'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json', 'e1_rational_at_V.json',
     '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'),
    ('W: exact joint-model witness at L = 2337/500 (NOT a packing; negative control and M4 control)', '1a66aa9b9c36af8a87fea6fc62318bf57ac7cf9c',
     'research/master/joint-model-20260924/WITNESS_SIMPLE.json', 'WITNESS_SIMPLE.json',
     '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628'),
    ('master M4 countercheck output (k 7 -> 11), compared exactly by the M4 control', '6943f6e7f78beb3605895f4732462cd02a3b83cb',
     'research/master/construction-gate-20260925/CLASS_INVARIANCE_CHECK.json', 'master/CLASS_INVARIANCE_CHECK.json',
     '8861bb7f31a1269ffae39cd2988ff15cb4f79effad4781d695c4ecd923247a82'),
    ('master M4 countercheck script (provenance only; not executed)', '6943f6e7f78beb3605895f4732462cd02a3b83cb',
     'research/master/construction-gate-20260925/check_class_invariance.py', 'master/check_class_invariance.py',
     'be1f705e0015615030e83ded8d2b0659c6a95b4b811c118de19dad697927471c'),
    ('SAC17 factorized-orientation relaxation (NOT a packing, never a seed; negative control)', '5b7ff7463ee15f4ea31e3e4199e2ab6e5ad8f812',
     'research/master/shared-angle-20260924/SAC17_POSES.json', 'SAC17_POSES.json',
     'd8223b645c64e4d0a77203fb4222e47485cdb0da20d73bf14286acf7e333834f'),
    ('SAC17 pose choice t = -1/50000 (exact; expected single conflict (7,15))', '2c9ec41a53775c8c9d822d9508ac9f92bd9af5e5',
     'teams/team-b/runs/20260924-06/retro/controls/control_d_sac17_choice_minus.json', 'sac17_choice_minus.json',
     'fd44a492783a7b32074b899b0e5d1e1ace74f402c13a783bf6760a5350bbf79b'),
    ('SAC17 pose choice t = +1/50000 (exact; expected single conflict (3,15))', '2c9ec41a53775c8c9d822d9508ac9f92bd9af5e5',
     'teams/team-b/runs/20260924-06/retro/controls/control_d_sac17_choice_plus.json', 'sac17_choice_plus.json',
     '30899520363c2a1499e4868b086f1a29286e996ba52141a749f9c398ff6d2326'),
    ('retro exact admission (reconstruction + dilation + own check + verifier), executed in-process', '2c9ec41a53775c8c9d822d9508ac9f92bd9af5e5',
     'teams/team-b/runs/20260924-06/retro/exact_admit_n_v2.py', 'retro/exact_admit_n_v2.py',
     '960eb2a2d8d6a9b40e79df42120cb9a3402d366ce6343aa29be713f63c8e1499'),
    ('retro versioned verifier v2 (rat:P/Q reference, --all-conflicts), subprocess of exact_admit_n_v2', '2c9ec41a53775c8c9d822d9508ac9f92bd9af5e5',
     'teams/team-b/runs/20260924-06/retro/verify_rational_packing_n_v2.py', 'retro/verify_rational_packing_n_v2.py',
     '4ff5818475863bd0e4215d1b139aa4a8f3a64f554bc45e035e29078d0fd3e5c4'),
    ('reference_U.json read by exact_admit_n_v2 and verifier v2 (same bytes as the master copy)', '2c9ec41a53775c8c9d822d9508ac9f92bd9af5e5',
     'teams/team-b/runs/20260924-06/retro/inputs/reference_U.json', 'retro/inputs/reference_U.json',
     '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'),
    ('master verifier (original), executed in-process by sn_admit_v1.py', '00050cfb2c501071290a4d37526d1005927efcbd',
     'research/master/open-search-20260923/verify_rational_packing.py', 'master/verify_rational_packing.py',
     'f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a'),
    ('master reference_U.json (algebraic U: degree-18 polynomial + isolating interval)', '00050cfb2c501071290a4d37526d1005927efcbd',
     'research/master/open-search-20260923/reference_U.json', 'master/reference_U.json',
     '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'),
    ("Team A independent admission checker (required for any L < U claim), subprocess", 'dad9678a400cfde72101cac04a35d95831da23f1',
     'teams/team-a/runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py', 'teamA/admit_indep_R2.py',
     '6549fc62fe51cdc2ac2f1db82a45b90248b61260867ac4032f398611796687ae'),
]

# Governing documents: pinned (commit, path, sha256) in prereg.json, not copied (never executed).
DOCS = [
    ('queue brief B28', '6943f6e7f78beb3605895f4732462cd02a3b83cb', 'research/master/construction-gate-20260925/TEAM_B_NEXT.md'),
    ('master gate report RR-075/076 (M4)', '6943f6e7f78beb3605895f4732462cd02a3b83cb', 'research/master/construction-gate-20260925/REPORT.md'),
    ('SN-REDOCK proposal v1', 'bdf5c334d7c54e5377f6f8f47a51cd979cf42d15', 'teams/team-b/runs/20260924-06/retro/PROPOSAL_NEXT_v1.md'),
    ('retro-check addendum v2 (P1-P3)', 'bdf5c334d7c54e5377f6f8f47a51cd979cf42d15', 'teams/team-b/runs/20260924-06/retro-check/CHECK_ADDENDUM_v2.md'),
    ('Team B construction rules v2', '1d02937eb48c4c6f0fea27f690aa6ce486d6ccf8', 'teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md'),
    ('Team B worker rules', '86ce301f061674dc2eb07291833b3f68cd6a020c', 'teams/team-b/runs/20260923-01/WORKER_RULES.md'),
    ('experiment gate template', '6943f6e7f78beb3605895f4732462cd02a3b83cb', 'templates/EXPERIMENT_GATE.md'),
    ('M1 SHORT-NEIGHBOUR admission (P3: absent at 1a66aa9b; present on origin/main)', '6943f6e7f78beb3605895f4732462cd02a3b83cb', 'research/master/short-neighbour-v2-20260924/ADMISSION.md'),
    ('result review template', '6943f6e7f78beb3605895f4732462cd02a3b83cb', 'control/RESULT_REVIEW.md'),
    ('worker prompt part 1', 'bffeecc93db148d74bb5e5e5e8903d12869c69af', 'teams/team-b/runs/20260925-01/prompts/snredock-impl.md'),
    ('worker prompt part 2', 'bffeecc93db148d74bb5e5e5e8903d12869c69af', 'teams/team-b/runs/20260925-01/prompts/snredock-pilot.md'),
]


def blob(commit, path):
    p = subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{path}'], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f'git show {commit}:{path} failed: {p.stderr.decode(errors="replace")}')
    return p.stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    check = '--check' in sys.argv[1:]
    rows, ok = [], True
    for role, commit, src, dst, expect in PINS:
        out = os.path.join(HERE, 'inputs', *dst.split('/'))
        if check:
            got = sha(open(out, 'rb').read())
            good = got == expect
            ok = ok and good
            print(('OK  ' if good else 'BAD ') + dst + ' ' + got)
            continue
        b = blob(commit, src)
        if sha(b) != expect:
            raise ValueError(f'pinned blob hash mismatch for {commit}:{src}: {sha(b)} != {expect}')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(b)
        if sha(open(out, 'rb').read()) != expect:
            raise ValueError('copy hash mismatch ' + out)
        rows.append({'role': role, 'commit': commit, 'source_path': src, 'copy': 'inputs/' + dst, 'sha256': expect, 'bytes': len(b)})
    if check:
        return 0 if ok else 1
    docs = []
    for role, commit, src in DOCS:
        b = blob(commit, src)
        docs.append({'role': role, 'commit': commit, 'path': src, 'sha256': sha(b), 'bytes': len(b)})
    with open(os.path.join(HERE, 'inputs', 'INPUTS.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'tool': 'fetch_inputs_v1.py', 'method': 'git show <full commit>:<path> (read-only; no fetch)',
                   'inputs': rows, 'documents_pinned_not_copied': docs}, f, indent=1)
        f.write('\n')
    print(json.dumps({'copied': len(rows), 'documents': len(docs)}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
