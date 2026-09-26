// genuinecheck.mjs -- a3 rule-5 controls with own interval row evaluation (fixed point 2^-256, Taylor trig):
//  G1 homothety of E1 (genuine packing): all rows of all 128 branches >= 0, dL > 0.
//  G2 chart-B' feasible near-optimal motions (face th7+): all 47 rows of the given branch >= 0; dL/|z| reported
//     (shows c_B' sharp and refutes any side-growth claim eps > dL/|z|, e.g. eps = 0.0137, which bootreplay rejects).
//  G3 configurations of the RELAXED charts (S4, S13 or shelf row removed) at side < U (dL < 0, down to U - 1.1e-9):
//     all remaining rows >= 0, omitted row < 0 -> genuine controls that the drop-row replays must NOT exclude.
//  G4 E1 scaled to U - 1e-9: some row certainly < 0 (not chart-feasible).
import fs from 'node:fs';
import { parseQ, kbounds, floorDiv, ceilDiv } from './klib.mjs';
import { SQ, U, EPS, FIXED_ROWS, MULTI, selections, parseRow } from './geom.mjs';
const G = JSON.parse(fs.readFileSync('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/genuine_configs.json', 'utf8'));
const FP = 256n, ONE = 1n << FP;
const iv = (lo, hi) => ({ lo, hi });
const ivQ = (q) => iv(floorDiv(q.n << FP, q.d), ceilDiv(q.n << FP, q.d));
const ivK = (a) => { const b = kbounds(a, Number(FP)); return iv(b.lo, b.hi); };
const iadd = (a, b) => iv(a.lo + b.lo, a.hi + b.hi), ineg = (a) => iv(-a.hi, -a.lo), isub = (a, b) => iv(a.lo - b.hi, a.hi - b.lo);
function imul(a, b) { const p = [a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi]; let mn = p[0], mx = p[0]; for (const x of p) { if (x < mn) mn = x; if (x > mx) mx = x; } return iv(mn >> FP, ceilDiv(mx, ONE)); }
const ihalf = (a) => iv(a.lo >> 1n, ceilDiv(a.hi, 2n));
function sincos(q) { // |q| <= 0.1 rational point
  const X = ivQ(q), X2 = imul(X, X); let T = X, S = X, TC = iv(ONE, ONE), C = iv(ONE, ONE), sg = -1n;
  for (let n = 1n; n < 30n; n++) { T = imul(T, X2); T = iv(floorDiv(T.lo, 2n * n * (2n * n + 1n)), ceilDiv(T.hi, 2n * n * (2n * n + 1n))); TC = imul(TC, X2); TC = iv(floorDiv(TC.lo, (2n * n - 1n) * 2n * n), ceilDiv(TC.hi, (2n * n - 1n) * 2n * n)); if (sg < 0n) { S = isub(S, T); C = isub(C, TC); } else { S = iadd(S, T); C = iadd(C, TC); } sg = -sg; }
  const rem = 16n; return { s: iv(S.lo - rem, S.hi + rem), c: iv(C.lo - rem, C.hi + rem) };
}
let nChecks = 0, nFail = 0; const fails = []; const check = (n, ok, info = '') => { nChecks++; if (!ok) { nFail++; fails.push(n + ' ' + info); console.log('FAIL', n, info); } return ok; };
function poseOf(z) {
  const P = {};
  for (const S of SQ) {
    const zx = z[`${S.i}:x`] ? parseQ(z[`${S.i}:x`]) : null, zy = z[`${S.i}:y`] ? parseQ(z[`${S.i}:y`]) : null, zt = z[`${S.i}:t`] ? parseQ(z[`${S.i}:t`]) : null;
    const x = zx ? iadd(ivK(S.x), ivQ(zx)) : ivK(S.x), y = zy ? iadd(ivK(S.y), ivQ(zy)) : ivK(S.y);
    let c = ivK(S.c), s = ivK(S.s);
    if (zt) { const t = sincos(zt); const c2 = isub(imul(c, t.c), imul(s, t.s)), s2 = iadd(imul(s, t.c), imul(c, t.s)); c = c2; s = s2; }
    P[S.i] = { x, y, c, s, moved: !!(zx || zy || zt) };
  }
  return P;
}
const rhoOf = (p, k) => { const [e1, e2] = EPS[k]; const ux = e1 > 0 ? p.c : ineg(p.c), uy = e1 > 0 ? p.s : ineg(p.s); const vx = e2 > 0 ? ineg(p.s) : p.s, vy = e2 > 0 ? p.c : ineg(p.c); return [ihalf(iadd(ux, vx)), ihalf(iadd(uy, vy))]; };
const nrm = (p, m) => [[p.c, p.s], [ineg(p.s), p.c], [ineg(p.c), ineg(p.s)], [p.s, ineg(p.c)]][m];
function rowVal(id, P, Lv) { // returns {iv, exactZero}
  const r = parseRow(id);
  if (r.type === 'wall') { const p = P[r.i], rr = rhoOf(p, r.k); const X = iadd(p.x, rr[0]), Y = iadd(p.y, rr[1]); const v = r.w === 'x>=0' ? X : r.w === 'y>=0' ? Y : r.w === 'x<=L' ? isub(Lv, X) : isub(Lv, Y); return { v, sq: [r.i], aL: r.w.endsWith('<=L') }; }
  if (r.type === 'shelfmid') { const p = P[6]; return { v: isub(isub(p.y, ihalf(p.c)), iv(ONE, ONE)), sq: [6], aL: false }; }
  const o = P[r.o], q = P[r.q]; const n = nrm(o, r.m), rr = rhoOf(q, r.k); const cst = ivQ(r.cst);
  const v = isub(iadd(imul(n[0], iadd(isub(q.x, o.x), rr[0])), imul(n[1], iadd(isub(q.y, o.y), rr[1]))), cst);
  return { v, sq: [r.o, r.q], aL: false };
}
const allBranches = [...selections()].map(([, r]) => r);
const report = [];
for (const C of G.configs) {
  const P = poseOf(C.z); const dL = parseQ(C.dL); const Lv = iadd(ivK(U), ivQ(dL));
  const evalRows = (rows) => { let minLo = null, neg = [], undec = 0; for (const id of rows) { const { v, sq, aL } = rowVal(id, P, Lv); const exact0 = sq.every((i) => !P[i].moved) && (!aL || dL.n === 0n); if (v.hi < 0n) neg.push(id); else if (v.lo < 0n && !exact0) undec++; const lo = Number(v.lo) / 2 ** 256; if (minLo === null || lo < minLo) minLo = lo; } return { minLo, neg, undec }; };
  const rec = { name: C.name, dL: Number(dL.n) / Number(dL.d), zinf: C.zinf };
  if (C.name.startsWith('G1')) {
    let ok = true; for (const rows of allBranches) { const e = evalRows(rows); if (e.neg.length || e.undec) ok = false; }
    rec.all_128_branches_rows_nonneg = ok; check(`${C.name}: genuine homothety satisfies all rows of all 128 branches, dL>0`, ok && dL.n > 0n);
  } else if (C.name.startsWith('G2')) {
    const rows = Array.isArray(C.branch_rows) ? C.branch_rows : JSON.parse(C.branch_rows.replace(/'/g, '"')); const e = evalRows(rows);
    rec.rows = rows.length; rec.min_row_lower = e.minLo; rec.ratio = rec.dL / C.zinf;
    check(`${C.name}: chart-B' feasible (47 rows >= 0 certified), dL/|z| = ${rec.ratio.toFixed(6)} >= c_B'`, rows.length === 47 && e.neg.length === 0 && e.undec === 0 && rec.ratio > 0.0134820345, JSON.stringify(e));
  } else if (C.name.startsWith('G3')) {
    const relax = Array.isArray(C.relax) ? C.relax : JSON.parse(C.relax.replace(/'/g, '"'));
    // relaxed chart rows: every branch of B' minus the relaxed rows -- use the config's own branch if given, else test all
    let okAny = false, bestE = null;
    for (const rows of allBranches) { const rr = rows.filter((id) => !relax.includes(id)); const e = evalRows(rr); if (e.neg.length === 0 && e.undec === 0) { okAny = true; bestE = e; break; } }
    const om = rowVal(relax[0], P, Lv).v; rec.omitted_row_hi = Number(om.hi) / 2 ** 256;
    rec.relaxed_feasible_some_branch = okAny; rec.side_below_U = dL.n < 0n;
    check(`${C.name}: feasible for the relaxed chart (some branch, rows >= 0 certified), side < U, omitted row < 0`, okAny && dL.n < 0n && om.hi < 0n, JSON.stringify(rec));
  } else if (C.name.startsWith('G4')) {
    let allInf = true; for (const rows of allBranches) { const e = evalRows(rows); if (e.neg.length === 0) allInf = false; }
    rec.infeasible_all_branches = allInf; check(`${C.name}: E1 scaled to U-1e-9 is infeasible in all 128 branches (a row certainly < 0)`, allInf);
  }
  report.push(rec);
}
fs.writeFileSync(new URL('./out/genuinecheck.json', import.meta.url), JSON.stringify({ report, nChecks, nFail, fails }, null, 1));
console.log(report.map((r) => `${r.name} dL=${r.dL.toExponential(3)}${r.ratio ? ' ratio=' + r.ratio.toFixed(6) : ''}`).join('\n'));
console.log(`genuinecheck: ${nChecks} checks, ${nFail} failures`);
process.exit(nFail ? 1 : 0);
