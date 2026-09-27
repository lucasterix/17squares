// hessbound.mjs -- a3: own rigorous Hessian enclosures of the 63 chart-B' rows over the box B(r) = {|z|_inf <= r},
// derived by hand (second derivatives of n_o.(P_q - a_o), vertex coordinates, midpoint row) and evaluated with
// fixed-point interval arithmetic (scale 2^HP, outward rounding). Single-angle trig entries are enclosed by the
// endpoint/critical-point method (near-exact); the (t_o,t_o) entry -n.(P-a_o) by natural interval extension.
// Also: exact Hessians and gradients at E1 in K, compared with a1b's rows_exact_Bprime.json.
import fs from 'node:fs';
import { Q, parseQ, parseK, Kq, kadd, ksub, kmul, kneg, kscale, kiszero, keq, kbounds, KZERO, KONE, ceilDiv, floorDiv } from './klib.mjs';
import { SQ, U, vert, normal, rho, dot, vsub, center, J, EPS, FIXED_ROWS, MULTI, parseRow, rowData, VIDX } from './geom.mjs';

export const HP = 128; const S = 1n << BigInt(HP);
const iv = (lo, hi) => ({ lo, hi });
const ivK = (a) => { const b = kbounds(a, HP); return iv(b.lo, b.hi); };
const ivQ = (q) => iv(floorDiv(q.n << BigInt(HP), q.d), ceilDiv(q.n << BigInt(HP), q.d));
const iadd = (a, b) => iv(a.lo + b.lo, a.hi + b.hi);
const ineg = (a) => iv(-a.hi, -a.lo);
const isub = (a, b) => iadd(a, ineg(b));
function imul(a, b) {
  const p = [a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi];
  let mn = p[0], mx = p[0]; for (const x of p) { if (x < mn) mn = x; if (x > mx) mx = x; }
  return iv(mn >> BigInt(HP), ceilDiv(mx, S)); // >> is floor for BigInt
}
const ihull = (a, b) => iv(a.lo < b.lo ? a.lo : b.lo, a.hi > b.hi ? a.hi : b.hi);
function isqrtUp(n) { if (n <= 0n) return 0n; let x = BigInt(Math.floor(Math.sqrt(Number(n)))) + 2n; while (x * x > n) x = (x + n / x) >> 1n; while (x * x < n) x++; return x; }
// sin w, cos w for rational w in [0, 1/2]: alternating Taylor bounds
function sincos(w) {
  const W = ivQ(w); const w2 = imul(W, W), w3 = imul(w2, W), w4 = imul(w2, w2), w5 = imul(w4, W);
  const sixth = ivQ(Q(1n, 6n)), o120 = ivQ(Q(1n, 120n)), half = ivQ(Q(1n, 2n)), o24 = ivQ(Q(1n, 24n));
  const sLo = isub(W, imul(w3, sixth)).lo, sHi = iadd(isub(W, imul(w3, sixth)), imul(w5, o120)).hi;
  const one = ivQ(Q(1n));
  const cLo = isub(one, imul(w2, half)).lo, cHi = iadd(isub(one, imul(w2, half)), imul(w4, o24)).hi;
  return { sin: iv(sLo, sHi), cos: iv(cLo, cHi) };
}
// range of g(phi) = A cos phi + B sin phi over |phi| <= w, A,B given as K elements (exact at E1)
function trigRange(Ak, Bk, w) {
  const A = ivK(Ak), B = ivK(Bk); const { sin, cos } = sincos(w);
  const gp = iadd(imul(A, cos), imul(B, sin)), gm = isub(imul(A, cos), imul(B, sin));
  // at phi = 0 (value A) also included for safety (interval contains it anyway if critical point there)
  let r = ihull(gp, gm);
  // interior critical point possible unless |B| > |A| tan w;  tan w <= sin_hi / cos_lo
  const absA = iv(0n, (A.hi > -A.lo ? A.hi : -A.lo)); const Blo = B.lo > 0n ? B.lo : (B.hi < 0n ? -B.hi : 0n);
  const tanUp = ceilDiv(sin.hi * S, cos.lo);
  const crit = !(Blo * S > absA.hi * tanUp);
  if (crit) {
    const R2 = iadd(imul(A, A), imul(B, B)); const Rup = isqrtUp(R2.hi * S);
    r = ihull(r, ihull(ivK(Ak), ivK(Ak)));
    if (A.hi > 0n) r = ihull(r, iv(r.lo, Rup));
    if (A.lo < 0n) r = ihull(r, iv(-Rup, r.hi));
  }
  return r;
}
// f(theta) = a cos(theta) + b sin(theta), theta = theta0 + phi, with c0 = cos theta0, s0 = sin theta0 in K
const trigAt = (a, b, c0, s0) => ({ A: kadd(kscale(c0, a), kscale(s0, b)), B: kadd(kscale(s0, qneg(a)), kscale(c0, b)) });
function qneg(q) { return { n: -q.n, d: q.d }; }
const ZQ = Q(0n);

// exact Hessian at E1 (K) and enclosure over B(r) for one row. Returns Map "a|b" (VIDX order a<=b) -> {k: K, iv}
export function rowHessian(id, r) {
  const p = parseRow(id); const out = new Map();
  const put = (va, vb, k, box) => { let a = va, b = vb; if (VIDX[a] > VIDX[b]) [a, b] = [b, a]; out.set(`${a}|${b}`, { k, iv: box }); };
  const w = r; const w2 = Q(2n * r.n, r.d);
  if (p.type === 'wall') {
    const [e1, e2] = EPS[p.k]; const i = p.i; const c0 = SQ[i].c, s0 = SQ[i].s;
    // rho_x = (e1 cos - e2 sin)/2, rho_y = (e1 sin + e2 cos)/2; H = -rho_x (x>=0), -rho_y (y>=0), +rho_x (x<=L), +rho_y (y<=L)
    const ax = p.w[0] === 'x'; const sgn = p.w.endsWith('>=0') ? -1n : 1n;
    const a = ax ? Q(sgn * BigInt(e1), 2n) : Q(sgn * BigInt(e2), 2n);
    const b = ax ? Q(-sgn * BigInt(e2), 2n) : Q(sgn * BigInt(e1), 2n);
    const { A, B } = trigAt(a, b, c0, s0);
    put(`t${i}`, `t${i}`, A, trigRange(A, B, w));
  } else if (p.type === 'shelfmid') {
    const i = p.i; const { A, B } = trigAt(Q(1n, 2n), ZQ, SQ[i].c, SQ[i].s);
    put(`t${i}`, `t${i}`, A, trigRange(A, B, w));
  } else if (p.type === 'shelfvert') {
    const [e1, e2] = EPS[p.k]; const i = p.i; const { A, B } = trigAt(Q(-BigInt(e2), 2n), Q(-BigInt(e1), 2n), SQ[i].c, SQ[i].s);
    put(`t${i}`, `t${i}`, A, trigRange(A, B, w));
  } else {
    const { o, m, q, k } = p; const n0 = [[1n, 0n], [0n, 1n], [-1n, 0n], [0n, -1n]][m]; const [e1, e2] = EPS[k];
    const co = SQ[o].c, so = SQ[o].s;
    // n = R(th_o) n0:  n_x = n0x cos - n0y sin ; n_y = n0x sin + n0y cos
    const nx = trigAt(Q(n0[0]), Q(-n0[1]), co, so), ny = trigAt(Q(n0[1]), Q(n0[0]), co, so);
    const nxR = trigRange(nx.A, nx.B, w), nyR = trigRange(ny.A, ny.B, w);
    put(`x${o}`, `t${o}`, ny.A, nyR); put(`y${o}`, `t${o}`, kneg(nx.A), ineg(nxR));
    put(`x${q}`, `t${o}`, kneg(ny.A), ineg(nyR)); put(`y${q}`, `t${o}`, nx.A, nxR);
    // n.rho = n0 . R(psi) r0, psi = th_q - th_o: a = n0.r0, b = n0y r0x - n0x r0y  (r0 = (e1,e2)/2)
    const cpsi = kadd(kmul(SQ[q].c, co), kmul(SQ[q].s, so)), spsi = ksub(kmul(SQ[q].s, co), kmul(SQ[q].c, so));
    const a = Q(n0[0] * BigInt(e1) + n0[1] * BigInt(e2), 2n), b = Q(n0[1] * BigInt(e1) - n0[0] * BigInt(e2), 2n);
    const nr = trigAt(a, b, cpsi, spsi); const nrR = trigRange(nr.A, nr.B, w2);
    put(`t${o}`, `t${q}`, nr.A, nrR); put(`t${q}`, `t${q}`, kneg(nr.A), ineg(nrR));
    // (t_o,t_o): -n.(a_q - a_o) - n.rho ; box: a_q - a_o in Da0 + [-2r,2r]^2
    const dax = ksub(SQ[q].x, SQ[o].x), day = ksub(SQ[q].y, SQ[o].y);
    const two_r = ivQ(w2); const box = iv(-two_r.hi, two_r.hi);
    const daxR = iadd(ivK(dax), box), dayR = iadd(ivK(day), box);
    const hoo = ineg(iadd(iadd(imul(nxR, daxR), imul(nyR, dayR)), nrR));
    const hooK = kneg(kadd(kadd(kmul(nx.A, dax), kmul(ny.A, day)), nr.A));
    put(`t${o}`, `t${o}`, hooK, hoo);
  }
  return out;
}
// all distinct rows of chart B'
export function allRows() { const s = new Set(FIXED_ROWS); for (const [, opts] of MULTI) for (const o of opts) for (const r of o) s.add(r); return [...s]; }
const toF = (x) => Number(x * 10n ** 15n / S) / 1e15;
// bounds on grid 2^-G (rounded up): Hd = max(hi,0) (diag), Ho = max(|lo|,|hi|) (off-diag); signed lo/hi outward
export function rowBounds(id, r, G = 60) {
  const H = rowHessian(id, r); const ent = [];
  const sh = BigInt(HP - G);
  for (const [key, { k, iv: box }] of H) {
    const [a, b] = key.split('|');
    const hi = ceilDiv(box.hi, 1n << sh), lo = box.lo >> sh; // outward on 2^-G grid
    const bound = a === b ? (hi > 0n ? hi : 0n) : (hi > -lo ? hi : -lo);
    ent.push({ a, b, lo, hi, W: bound, kE1: k });
  }
  return ent;
}

// ---------------- self-test / comparison (run as script) ----------------
if (import.meta.url === `file://${process.argv[1]}`) {
  let nChecks = 0, nFail = 0; const fails = [];
  const check = (name, ok, info = '') => { nChecks++; if (!ok) { nFail++; fails.push(name); if (nFail < 30) console.log('FAIL', name, info); } };
  const rowsX = JSON.parse(fs.readFileSync('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/rows_exact_Bprime.json', 'utf8')).rows;
  const ids = allRows(); check('63 rows', ids.length === 63);
  const cv = (s) => { const [i, v] = s.split(':'); return `${v}${i}`; }; // "0:t" -> "t0"
  let nH = 0, nG = 0;
  for (const id of ids) {
    const X = rowsX[id]; check(`rows_exact has ${id}`, !!X); if (!X) continue;
    // gradients
    const d = rowData(id); const gx = new Map(Object.entries(X.grad).map(([k, v]) => [cv(k), parseK(v)]).filter(([, v]) => !kiszero(v)));
    let okg = gx.size === d.grad.size; for (const [k, v] of d.grad) if (!gx.has(k) || !keq(v, gx.get(k))) okg = false;
    check(`${id}: own gradient == a1b exported gradient (exact K)`, okg && X.dL === d.aL); nG++;
    // exact Hessian at E1
    const H = rowHessian(id, Q(0n));
    const hx = new Map(Object.entries(X.hess).map(([k, v]) => { const [a, b] = k.split('|').map(cv); const key = VIDX[a] <= VIDX[b] ? `${a}|${b}` : `${b}|${a}`; return [key, parseK(v)]; }).filter(([, v]) => !kiszero(v)));
    let okh = true; for (const [key, v] of hx) { if (!H.has(key) || !keq(H.get(key).k, v)) okh = false; nH++; }
    for (const [key, e] of H) if (!kiszero(e.k) && !hx.has(key)) okh = false;
    check(`${id}: own exact Hessian at E1 == a1b exported Hessian (exact K)`, okh);
    // enclosure at r=0 contains exact value; at r>0 contains r=0 enclosure
    for (const [key, e] of H) { const b = kbounds(e.k, HP); check(`${id} ${key}: r=0 enclosure contains exact`, e.iv.lo <= b.lo && e.iv.hi >= b.hi); }
  }
  console.log('gradients compared', nG, 'nonzero exact Hessian entries compared', nH);
  // compare own bounds with a2's at r_cap in {1/200, 7/1000, 1/125, 1/100, 17/1000}
  const A2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/';
  const summary = {};
  for (const [rs, file] of [['1/200', 'hess_bounds_1_200.json'], ['7/1000', 'hess_bounds_7_1000.json'], ['1/125', 'hess_bounds_1_125.json'], ['1/100', 'hess_bounds_1_100.json'], ['17/1000', 'hess_bounds_17_1000.json']]) {
    const r = parseQ(rs); const hb = JSON.parse(fs.readFileSync(A2 + file, 'utf8')).rows;
    let Kmax = 0, worstRatio = 0, worstKey = '', nEnt = 0, looserThanA2 = 0, maxExcess = 0;
    for (const id of ids) {
      const ent = rowBounds(id, r); let K = 0;
      const theirs = new Map(hb[id].entries.map(([a, b, v]) => { const A = cv(a), B = cv(b); const key = VIDX[A] <= VIDX[B] ? `${A}|${B}` : `${B}|${A}`; return [key, Number(parseQ(v).n) / Number(parseQ(v).d)]; }));
      for (const e of ent) {
        const mine = Number(e.W) / 2 ** 60; K += (e.a === e.b ? 1 : 2) * mine; nEnt++;
        const th = theirs.has(`${e.a}|${e.b}`) ? theirs.get(`${e.a}|${e.b}`) : 0;
        if (mine > th + 1e-12) { looserThanA2++; if (mine - th > maxExcess) { maxExcess = mine - th; worstKey = `${id} ${e.a}|${e.b} mine ${mine} a2 ${th}`; } }
        if (th > 0) worstRatio = Math.max(worstRatio, mine / th);
      }
      // entries a2 has that I do not: must be zero in my analysis
      for (const [key, v] of theirs) if (v > 0 && !ent.some((e) => `${e.a}|${e.b}` === key)) check(`${id} ${key}: a2 has entry, own analysis has none`, false);
      if (K > Kmax) Kmax = K;
    }
    summary[rs] = { Kmax_own: Kmax, entries: nEnt, own_looser_than_a2: looserThanA2, max_excess: maxExcess, worst: worstKey, max_ratio_own_over_a2: worstRatio };
    console.log(rs, JSON.stringify(summary[rs]));
  }
  fs.writeFileSync(new URL('./out/hessbound.json', import.meta.url), JSON.stringify({ nChecks, nFail, fails, summary }, null, 1));
  console.log(`hessbound: ${nChecks} checks, ${nFail} failures`);
  process.exit(nFail ? 1 : 0);
}
