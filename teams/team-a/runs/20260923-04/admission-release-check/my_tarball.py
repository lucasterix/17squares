"""Non-author check of the compressed release asset dist/team-a-admission-v1.tar.gz.
(1) sha256 equals the .sha256 file; (2) safe member names (no absolute paths, no '..', only
regular files + the one top directory); (3) extracted (in memory) bytes equal the release copy
file by file and the set equals SHA256SUMS + SHA256SUMS; (4) my own independent rebuild from the
stated spec (ustar, sorted, mtime 0, uid/gid 0, empty names, 0644/0755, gzip -9 mtime 0) is
byte-identical; (5) extraction into tmp/extract for a standalone test run (run separately).
Usage: python3 -B my_tarball.py ; last line TARBALL OK / TARBALL PROBLEMS."""
import gzip, hashlib, io, tarfile, sys, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
REL = HERE.parent/'admission-release'
TGZ = REL/'dist'/'team-a-admission-v1.tar.gz'
V1 = HERE/'work'/'v1'
probs = []
data = TGZ.read_bytes()
dg = hashlib.sha256(data).hexdigest()
side = (REL/'dist'/'team-a-admission-v1.tar.gz.sha256').read_text().split()[0]
print('sha256', dg, 'matches .sha256 file:', dg == side, '| author-claimed prefix 9a0523a8/29c6:', dg.startswith('9a0523a8') and dg.endswith('29c6'))
if dg != side: probs.append('sha')
tf = tarfile.open(fileobj=io.BytesIO(data), mode='r:gz')
names = {}
for m in tf.getmembers():
    bad = m.name.startswith('/') or '..' in m.name.split('/') or not m.name.startswith('team-a-admission-v1')
    if bad or not (m.isfile() or (m.isdir() and m.name == 'team-a-admission-v1')):
        probs.append('member ' + m.name)
    if m.isfile():
        names[m.name.split('/', 1)[1]] = tf.extractfile(m).read()
listed = sorted(l.split('  ', 1)[1] for l in (V1/'SHA256SUMS').read_text().splitlines()) + ['SHA256SUMS']
print('members:', len(names), '| set equals SHA256SUMS+itself:', sorted(names) == sorted(listed))
if sorted(names) != sorted(listed): probs.append('set')
diff = [n for n in names if names[n] != (V1/n).read_bytes()]
print('files differing from the release copy:', diff); diff and probs.append('bytes')
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode='w', format=tarfile.USTAR_FORMAT) as t:
    d = tarfile.TarInfo('team-a-admission-v1'); d.type = tarfile.DIRTYPE; d.mode = 0o755; d.mtime = 0; d.uid = d.gid = 0; d.uname = d.gname = ''
    t.addfile(d)
    for n in sorted(listed):
        b = (V1/n).read_bytes(); i = tarfile.TarInfo('team-a-admission-v1/' + n)
        i.size = len(b); i.mode = 0o644; i.mtime = 0; i.uid = i.gid = 0; i.uname = i.gname = ''
        t.addfile(i, io.BytesIO(b))
mine = gzip.compress(buf.getvalue(), compresslevel=9, mtime=0)
print('independent rebuild byte-identical:', mine == data); mine == data or probs.append('rebuild')
out = HERE/'tmp'/'extract'
shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
for n, b in names.items():
    (out/n).write_bytes(b)
print('extracted to tmp/extract (flat, %d files)' % len(names))
print('TARBALL OK' if not probs else 'TARBALL PROBLEMS %s' % probs)
sys.exit(0 if not probs else 1)
