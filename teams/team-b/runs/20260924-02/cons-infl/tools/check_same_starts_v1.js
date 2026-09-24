'use strict';
// cons-infl: check_same_starts_v1.js -- verifies that gr_infl_v2.js generates bit-identical initial configurations to
// the baseline cons-free runner (baseline/cons_free_search.js @1908b1a) for the same (seed, family, k, L0).
// The baseline's own functions makeRng/startUniform/startGrid/startInsert/sqDist/largestHole are extracted from its
// source text and evaluated in a vm sandbox with N = 17, NV = 51 (the baseline file itself is not modified).
// Usage: node tools/check_same_starts_v1.js [--starts 100] [--L0 4.90]   (exit 0 iff all identical)
const fs = require('fs'), path = require('path'), vm = require('vm');
const src = fs.readFileSync(path.join(__dirname, '..', 'baseline', 'cons_free_search.js'), 'utf8');
function extract(name) {
  const i = src.indexOf('function ' + name + '('); if (i < 0) throw new Error('missing ' + name);
  let depth = 0, j = src.indexOf('{', i);
  for (let k = j; k < src.length; k++) { if (src[k] === '{') depth++; else if (src[k] === '}') { depth--; if (depth === 0) return src.slice(i, k + 1); } }
  throw new Error('unbalanced ' + name);
}
const code = 'const N = 17, NV = 51;\n' + ['makeRng', 'startUniform', 'startGrid', 'sqDist', 'largestHole', 'startInsert'].map(extract).join('\n') +
  '\nthis.B = { makeRng, startUniform, startGrid, startInsert };';
const ctx = { Math, Float64Array }; vm.createContext(ctx); vm.runInContext(code, ctx);
const G = require('../gr_infl_v2.js');
const a = process.argv.slice(2); const starts = a.includes('--starts') ? +a[a.indexOf('--starts') + 1] : 100; const L0 = a.includes('--L0') ? +a[a.indexOf('--L0') + 1] : 4.90;
let checked = 0, bad = 0;
for (const [fam, seed] of [['uniform', 1101], ['grid', 1102], ['insert', 1103]]) {
  for (let k = 0; k < starts; k++) {
    const r1 = ctx.B.makeRng(seed, k), r2 = G.makeRng(seed, k);
    let z1, z2;
    if (fam === 'uniform') { z1 = ctx.B.startUniform(r1, L0); z2 = G.startUniform(r2, L0, 17); }
    else if (fam === 'grid') { z1 = ctx.B.startGrid(r1, L0).z; z2 = G.startGrid(r2, L0, 17).z; }
    else { z1 = ctx.B.startInsert(r1, L0); z2 = G.startInsert(r2, L0, 17); }
    let same = z1.length === z2.length; for (let i = 0; same && i < z1.length; i++) if (!Object.is(z1[i], z2[i])) same = false;
    same = same && r1.u() === r2.u(); // RNG streams also in the same state after generation
    checked++; if (!same) { bad++; console.log('MISMATCH', fam, seed, k); }
  }
}
console.log(JSON.stringify({ checked, mismatches: bad, L0, result: bad === 0 ? 'IDENTICAL' : 'DIFFERENT' }));
process.exit(bad === 0 ? 0 : 1);
