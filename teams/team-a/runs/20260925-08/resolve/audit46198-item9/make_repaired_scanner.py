"""Build scan_bounded_L.repaired.js from the frozen scanner (scratch copy only).
Replay: /opt/homebrew/bin/python3 make_repaired_scanner.py
"""
import hashlib
from pathlib import Path
B = Path(__file__).resolve().parent
src = (B/'inputs/scan_bounded_L.js').read_text()
assert hashlib.sha256(src.encode()).hexdigest() == '78b6322d485246c7d99e433f95a7702f2425305f6956ae817f14fbb450527772'
edits = [
 # 9a: no unsafe default; A comes from the certificate
 ("ASTR=arg('--A','99974999999/100000000000')", "AARG=arg('--A',null)"),
 # 9a/9b/9d: strict p/q parsing of L, A, bound; --A must equal c.A; L = A*bound; 17*Gamma > M
 ("const c=JSON.parse(raw);",
  "const c=JSON.parse(raw);const RAT=/^[1-9][0-9]*\\/[1-9][0-9]*$/;"
  "for(const k of ['L','A','bound'])if(typeof c[k]!=='string'||!RAT.test(c[k]))throw Error('certificate '+k+' must be p/q with p,q>0');"
  "const q2=s=>s.split('/').map(BigInt);const ASTR=c.A;"
  "if(AARG!==null){if(!RAT.test(AARG))throw Error('--A must be p/q with p,q>0');const[an,ad]=q2(AARG),[cn,cd]=q2(c.A);if(an*cd!==cn*ad)throw Error('--A differs from certificate A');}"
  "{const[ln,ld]=q2(c.L),[an,ad]=q2(c.A),[bn,bd]=q2(c.bound);if(ln*ad*bd!==an*bn*ld)throw Error('L != A*bound');"
  "if(!(Number.isSafeInteger(c.minimum_units)&&Number.isSafeInteger(c.budget_units)&&17n*BigInt(c.minimum_units)>BigInt(c.budget_units)))throw Error('17*minimum_units <= budget');}"),
 # 9c: complete only for a PASS covering the requested range
 ("complete:checked.length===stop-start", "complete:!bad.length&&checked.length===stop-start"),
]
out = src
for old, new in edits:
    assert out.count(old) == 1, old
    out = out.replace(old, new)
# 9b: the old lax L parser is now only reached after RAT validation; keep it (exact divisibility check retained)
(B/'scan_bounded_L.repaired.js').write_text(out)
print('WROTE scan_bounded_L.repaired.js', hashlib.sha256(out.encode()).hexdigest())
