"""Build the compressed release asset dist/team-a-admission-v1.1.tar.gz deterministically.

Release v1.1 (run 20260924-04): the same method as release v1's build_release.py; only the
source directory (v11/) and the release name (team-a-admission-v1.1) differ.

Usage: /opt/homebrew/bin/python3 -B build_release.py [--check]
The archive holds exactly the files listed in v11/SHA256SUMS plus SHA256SUMS itself, under the
directory team-a-admission-v1.1/, in sorted order, as ustar entries with mtime 0, uid/gid 0,
empty owner names and mode 0644 (directory 0755); gzip level 9 with header mtime 0 and no file
name. Before writing, every file is checked against SHA256SUMS; the archive is built twice in
memory and must be byte-identical. With --check the existing archive must equal a fresh build.
Writes dist/team-a-admission-v1.1.tar.gz and dist/team-a-admission-v1.1.tar.gz.sha256.
Standard library only.
"""
import gzip
import hashlib
import io
from pathlib import Path
import sys
import tarfile

HERE = Path(__file__).resolve().parent
V1 = HERE/'v11'
DIST = HERE/'dist'
NAME = 'team-a-admission-v1.1'


def listed():
    rows = []
    for line in (V1/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        if hashlib.sha256((V1/name).read_bytes()).hexdigest() != digest:
            raise SystemExit('sha256 mismatch for %s; run make_sums.py first' % name)
        rows.append(name)
    return sorted(rows + ['SHA256SUMS'])


def build(names):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w', format=tarfile.USTAR_FORMAT) as tar:
        d = tarfile.TarInfo(NAME)
        d.type, d.mode, d.mtime, d.uid, d.gid, d.uname, d.gname = tarfile.DIRTYPE, 0o755, 0, 0, 0, '', ''
        tar.addfile(d)
        for n in names:
            data = (V1/n).read_bytes()
            info = tarfile.TarInfo('%s/%s' % (NAME, n))
            info.size, info.mode, info.mtime, info.uid, info.gid, info.uname, info.gname = len(data), 0o644, 0, 0, 0, '', ''
            tar.addfile(info, io.BytesIO(data))
    return gzip.compress(buf.getvalue(), compresslevel=9, mtime=0)


def main(argv):
    names = listed()
    a, b = build(names), build(names)
    if a != b:
        print('NOT DETERMINISTIC')
        return 1
    digest = hashlib.sha256(a).hexdigest()
    target = DIST/(NAME + '.tar.gz')
    if '--check' in argv:
        ok = target.is_file() and target.read_bytes() == a
        print('RELEASE ASSET %s sha256 %s' % ('REPRODUCED' if ok else 'DIFFERS', digest))
        return 0 if ok else 1
    DIST.mkdir(exist_ok=True)
    target.write_bytes(a)
    (DIST/(NAME + '.tar.gz.sha256')).write_text('%s  %s.tar.gz\n' % (digest, NAME))
    print('wrote %s (%d bytes, %d files) sha256 %s' % (target.name, len(a), len(names), digest))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
