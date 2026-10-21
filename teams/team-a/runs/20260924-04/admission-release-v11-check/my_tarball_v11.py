"""Non-author rebuild of the release asset team-a-admission-v1.1.tar.gz (run 20260924-04, admission-release-v11-check).

Standard library only; no assert statements; the author's build_release.py is NOT used.  The ustar
stream is written BY HAND (512-byte headers, octal fields, checksum, two zero blocks, padding to the
10240-byte record) from the stated spec: directory team-a-admission-v1.1/ then the files of
v11/SHA256SUMS plus SHA256SUMS in sorted order, mtime 0, uid/gid 0, empty owner names, modes
0644/0755; gzip level 9, header mtime 0, no file name.  It is built twice (two independent passes
over the files, from the ORIGINAL author directory v11/ read-only) and compressed with gzip.compress.
Checks: (1) both builds byte-equal; (2) sha256 equals the author's .sha256 file and the asset bytes;
(3) the asset decompresses to exactly my hand-built tar stream; (4) the asset's members are safe
(no absolute path, no '..', only one directory and regular files) and equal the release files.
Then it extracts the asset into tmp/extract (safe members only) for the standalone test run.
Usage: /opt/homebrew/bin/python3 -B my_tarball_v11.py       last line: TARBALL11 OK|FAIL
"""
import gzip
import hashlib
import io
import shutil
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTH = HERE.parent/'admission-release-v11'
SRC = AUTH/'v11'
ASSET = AUTH/'dist'/'team-a-admission-v1.1.tar.gz'
SHAFILE = AUTH/'dist'/'team-a-admission-v1.1.tar.gz.sha256'
NAME = 'team-a-admission-v1.1'
BAD = []


def ok(label, cond, detail=''):
    print('%-4s %s%s' % ('OK' if cond else 'BAD', label, (' -- %s' % (detail,)) if detail and not cond else ''))
    if not cond:
        BAD.append(label)


def octal(n, width):
    return ('%0*o' % (width - 1, n)).encode('ascii') + b'\0'


def header(name, size, mode, typeflag):
    nm = name.encode('utf-8')
    if len(nm) > 100:
        raise SystemExit('name too long for this builder: %s' % name)
    h = bytearray(512)
    h[0:len(nm)] = nm
    h[100:108] = octal(mode, 8)
    h[108:116] = octal(0, 8)
    h[116:124] = octal(0, 8)
    h[124:136] = octal(size, 12)
    h[136:148] = octal(0, 12)
    h[148:156] = b' ' * 8
    h[156:157] = typeflag
    h[257:263] = b'ustar\0'
    h[263:265] = b'00'
    # devmajor/devminor (329:345) stay NUL for non-device members (as CPython 3.14 tarfile writes them;
    # my first draft used "0000000\0" there and did not match -- corrected after a byte diff)
    chk = sum(h)
    h[148:156] = ('%06o' % chk).encode('ascii') + b'\0 '
    return bytes(h)


def members():
    names = []
    for line in (SRC/'SHA256SUMS').read_text().splitlines():
        digest, n = line.split('  ', 1)
        if hashlib.sha256((SRC/n).read_bytes()).hexdigest() != digest:
            raise SystemExit('SHA256SUMS mismatch: %s' % n)
        names.append(n)
    return sorted(names + ['SHA256SUMS'])


def build_tar():
    out = bytearray(header(NAME + '/', 0, 0o755, b'5'))
    for n in members():
        data = (SRC/n).read_bytes()
        out += header('%s/%s' % (NAME, n), len(data), 0o644, b'0')
        out += data + b'\0' * ((-len(data)) % 512)
    out += b'\0' * 1024
    out += b'\0' * ((-len(out)) % 10240)
    return bytes(out)


def main():
    t1, t2 = build_tar(), build_tar()
    g1, g2 = gzip.compress(t1, compresslevel=9, mtime=0), gzip.compress(t2, compresslevel=9, mtime=0)
    ok('two hand builds byte-equal (tar and gz)', t1 == t2 and g1 == g2)
    mine = hashlib.sha256(g1).hexdigest()
    stated = SHAFILE.read_text().split()
    asset = ASSET.read_bytes()
    print('     my build sha256 %s, %d bytes' % (mine, len(g1)))
    ok('author .sha256 file names team-a-admission-v1.1.tar.gz with 9b5be34f...a26f',
       stated == ['9b5be34f069eef54409b59c0f497b497d15ee601662b075f8ac1ffad409fa26f', 'team-a-admission-v1.1.tar.gz'])
    ok('my rebuild == author sha256 == asset bytes (48519 bytes)', mine == stated[0] and g1 == asset and len(asset) == 48519)
    ok('asset decompresses to exactly my hand-built ustar stream', gzip.decompress(asset) == t1)
    with tarfile.open(fileobj=io.BytesIO(asset), mode='r:gz') as tar:
        ms = tar.getmembers()
        safe = all(not m.name.startswith('/') and '..' not in m.name.split('/') and m.name.split('/')[0] == NAME
                   and (m.isfile() or (m.isdir() and m.name == NAME)) for m in ms)
        nfile = sum(m.isfile() for m in ms)
        ok('asset: 17 entries = 1 directory + 16 regular files (15 listed + SHA256SUMS), all safe, under %s/' % NAME,
           safe and len(ms) == 17 and nfile == 16, (len(ms), nfile))
        eq = all(tar.extractfile(m).read() == (SRC/m.name.split('/', 1)[1]).read_bytes() for m in ms if m.isfile())
        ok('asset members byte-equal to the release directory v11/', eq)
        dest = HERE/'tmp'/'extract'
        shutil.rmtree(dest, ignore_errors=True)
        dest.mkdir(parents=True)
        if safe:
            tar.extractall(dest, filter='data')
    print('TARBALL11 %s (%d bad)' % ('OK' if not BAD else 'FAIL', len(BAD)))
    return 0 if not BAD else 1


if __name__ == '__main__':
    sys.exit(main())
