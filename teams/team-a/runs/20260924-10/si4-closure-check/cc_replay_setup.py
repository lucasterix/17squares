#!/opt/homebrew/bin/python3
"""si4-closure-check: build a private replay view for ONE frozen job (byte COPIES, sha256-checked) plus byte copies of
the pinned kernels (sha256 = c14r2-merge/CODE_SHA256.txt at cff8876f), inside this directory under replay/.
Informational spot replay (the kernels are not my code). Usage (worktree root): cc_replay_setup.py <tag>"""
import hashlib, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FZ = 'teams/team-a/runs/20260924-06/c14r3-moving/work4/certs'
MG = 'teams/team-a/runs/20260923-03/c14r2-merge'
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
tag = sys.argv[1]; j = 'mtriples_04_' + tag
R = os.path.join(HERE, 'replay'); V = os.path.join(R, 'view_' + tag); K = os.path.join(R, 'kernels')
os.makedirs(V, exist_ok=True)
frozen = dict((os.path.basename(l.split()[1]), l.split()[0]) for l in open('teams/team-a/runs/20260924-06/c14r3-moving/work4/FROZEN_SHA256_SPAWNER.txt') if l.strip())
shutil.copyfile(os.path.join(FZ, j + '.jsonl.gz'), os.path.join(V, j + '.jsonl.gz'))
assert sha(os.path.join(V, j + '.jsonl.gz')) == frozen[j + '.jsonl.gz']
rec = [r for r in json.load(open(os.path.join(FZ, 'mtriples_summary.json'))) if r['job'] == j]
json.dump(rec, open(os.path.join(V, 'mtriples_summary.json'), 'w'))
mf = json.load(open(os.path.join(MG, 'MERGED_R2_CERT_MANIFEST.json')))['certs']['files']
ms = [r for r in json.load(open(os.path.join(FZ, 'msingles_summary.json'))) if int(r['si']) == 4]
json.dump(ms, open(os.path.join(V, 'msingles_summary.json'), 'w'))
for r in ms:
    f = r['job'] + '.jsonl.gz'
    shutil.copyfile(os.path.join(MG, 'certs', f), os.path.join(V, f)); assert sha(os.path.join(V, f)) == mf[f]['sha256']
code = dict((l.split()[1], l.split()[0]) for l in subprocess.run([GIT, 'show', 'cff8876f:' + MG + '/CODE_SHA256.txt'], capture_output=True, check=True).stdout.decode().splitlines() if l.strip())
for p, h in code.items():
    if p.startswith(('kc/', 'kernelB/')):
        os.makedirs(os.path.join(K, os.path.dirname(p)), exist_ok=True)
        shutil.copyfile(os.path.join(MG, p), os.path.join(K, p)); assert sha(os.path.join(K, p)) == h, p
print('REPLAY VIEW OK', V, len(ms), 'singles; kernels', sorted(p for p in code if p.startswith(('kc/', 'kernelB/'))))
