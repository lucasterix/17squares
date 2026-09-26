// bootreplay.mjs -- a3 part (c): independent exact replay of a2's per-coordinate bootstrap certificates
// (one-sided, a2 Theorem 'bootstrap') with a3's OWN rows, gradients, |e_k| bounds (exact K + interval at t0) and
// OWN Hessian box bounds (hessbound.mjs). Only a2's multipliers Lam (integers / 2^64) and the class/member lists are
// taken from the certificate. Arithmetic: exact BigInt, beta on the grid 2^-50 rounded up.
// Usage: node bootreplay.mjs <cert.json> [--drop-row <rowid>] [--delta <p/q>] [--rcap <p/q>] [--hinf <p/q>] [--classes a,b]
import fs from 'node:fs';
import crypto from 'node:crypto';
import { Q, parseQ, qfloat, parseK, kiszero, keq, kencl, KZERO, ceilDiv, SBITS, abs, gcd } from './klib.mjs';
import { VARS, VIDX, NV, selections, rowData } from './geom.mjs';
import { rowBounds } from './hessbound.mjs';

const argv = process.argv.slice(2);
const file = argv[0];
const opt = (name) => { const i = argv.indexOf(name); return i >= 0 ? argv[i + 1] : null; };
const dropRow = opt('--drop-row');
const t00 = Date.now(); const el = () => ((Date.now() - t00) / 1000).toFixed(1) + 's';
const raw = fs.readFileSync(file); const sha = crypto.createHash('sha256').update(raw).digest('hex');
const C = JSON.parse(raw.toString('utf8'));
const eps = parseQ(opt('--eps') || C.eps), deltaMax = parseQ(opt('--delta') || C.delta_max), rcap = parseQ(opt('--rcap') || C.r_cap);
const hinf = parseQ(opt('--hinf') || '1');
const onlyClasses = opt('--classes') ? new Set(opt('--classes').split(',').map(Number)) : null;
if (C.scaling.lam !== 64) throw new Error('unexpected lam scaling');
let nChecks = 0, nFail = 0; const fails = [];
const check = (name, ok, info = '') => { nChecks++; if (!ok) { nFail++; fails.push(name + ' ' + info); if (nFail < 40) console.log('FAIL', name, info); } return ok; };
check('delta_max <= r_cap (Hessian box contains the segment)', deltaMax.n * rcap.d <= rcap.n * deltaMax.d);
console.log(`cert ${file.split('/').pop()} sha256 ${sha.slice(0, 16)} eps ${C.eps} delta ${deltaMax.n}/${deltaMax.d} rcap ${rcap.n}/${rcap.d} hinf ${hinf.n}/${hinf.d}${dropRow ? ' DROP ' + dropRow : ''}`);

// ---- rows, gradients, own classes ----
const RC = new Map(); const R = (id) => { if (!RC.has(id)) RC.set(id, rowData(id)); return RC.get(id); };
function sameGrad(a, b) { const ga = R(a).grad, gb = R(b).grad; if (ga.size !== gb.size || R(a).aL !== R(b).aL) return false; for (const [k, x] of ga) if (!gb.has(k) || !keq(x, gb.get(k))) return false; return true; }
const branchKey = (rows) => rows.slice().sort().join(';');
const myBranches = new Set([...selections()].map(([, r]) => branchKey(r)));
// Hessian bounds (own), grid 2^-60, multiplied by hinf (rounded up)
const HB = 60; const HBC = new Map();
const widen = parseQ(opt('--widen') || '0'); // signed enclosures widened by widen*max(|lo|,|hi|) on both sides
const HBr = (id) => {
  if (!HBC.has(id)) HBC.set(id, rowBounds(id, rcap, HB).map((e) => {
    const mag = (e.hi > -e.lo ? e.hi : -e.lo); const w = ceilDiv(mag * widen.n, widen.d);
    const lo = e.lo - w, hi = e.hi + w; const Wd = e.a === e.b ? (hi > 0n ? hi : 0n) : (hi > -lo ? hi : -lo);
    return { ...e, lo, hi, W: ceilDiv(Wd * hinf.n, hinf.d) };
  }));
  return HBC.get(id);
};

const BB = 50n, ONEB = 1n << BB;
const coveredBranches = new Set();
const results = [];
for (const cls of C.classes) {
  if (onlyClasses && !onlyClasses.has(cls.index)) continue;
  const rows = cls.rows; const m = rows.length;
  // members: each is a permutation of one of my raw branches, position-wise equal gradients with rows
  let okm = cls.member_rows.length >= 1;
  for (const mr of cls.member_rows) {
    const k = branchKey(mr); if (!myBranches.has(k)) okm = false; coveredBranches.add(k);
    if (mr.length !== m || !mr.every((id, p) => id === rows[p] || sameGrad(id, rows[p]))) okm = false;
  }
  check(`class ${cls.index}: member rows are own raw branches with position-wise equal exact gradients`, okm);
  // per-position Hessian entries: max over members
  const Hpos = rows.map((_, p) => {
    const mp = new Map();
    for (const mr of cls.member_rows) for (const e of HBr(mr[p])) {
      const key = `${e.a}|${e.b}`; const w = mp.get(key);
      if (w === undefined) mp.set(key, { a: VIDX[e.a], b: VIDX[e.b], W: e.W, diag: e.a === e.b, lo: e.lo, hi: e.hi });
      else { if (e.W > w.W) w.W = e.W; if (e.lo < w.lo) w.lo = e.lo; if (e.hi > w.hi) w.hi = e.hi; }
    }
    return [...mp.values()];
  });
  const aL = rows.map((id) => R(id).aL);
  const dropPos = dropRow ? rows.indexOf(dropRow) : -1;
  if (dropRow) check(`class ${cls.index}: drop row present`, dropPos >= 0);
  // column structure for e = A^T lam: per var k list of (p, numerator vector over common denominator D_k)
  const cols = Array.from({ length: NV }, () => []);
  rows.forEach((id, p) => { for (const [v, x] of R(id).grad) cols[VIDX[v]].push({ p, x }); });
  const colD = cols.map((lst) => lst.reduce((D, { x }) => D / gcd(D, x.d) * x.d, 1n));
  const colN = cols.map((lst, k) => lst.map(({ p, x }) => ({ p, c: x.c.map((cc) => cc * (colD[k] / x.d)) })));
  // targets
  const targets = new Map(); let nLam = 0, negLam = 0;
  for (const t of cls.certs) {
    const lams = [];
    for (const L of t.lams) {
      const Lam = new Array(m).fill(0n);
      for (const [p, v] of Object.entries(L.Lam)) { const x = BigInt(v); if (x < 0n) negLam++; Lam[+p] = x; }
      if (dropPos >= 0) Lam[dropPos] = 0n;
      // e = A^T lam + sg e_j, bound |e_k| <= Ek / 2^64
      const Ek = new Array(NV), ELO = new Array(NV).fill(0n), EHI = new Array(NV).fill(0n);
      for (let k = 0; k < NV; k++) {
        const num = new Array(18).fill(0n);
        for (const { p, c } of colN[k]) { const l = Lam[p]; if (l === 0n) continue; for (let i = 0; i < 18; i++) if (c[i] !== 0n) num[i] += l * c[i]; }
        const den = colD[k] << 64n;
        if (k === t.j) num[0] += BigInt(t.sg) * den;
        const e = { c: num, d: den };
        if (num.every((x) => x === 0n)) { Ek[k] = 0n; continue; }
        const enc = kencl(e); const mx = abs(enc.lo) > abs(enc.hi) ? abs(enc.lo) : abs(enc.hi);
        Ek[k] = ceilDiv(mx << 64n, den << BigInt(SBITS));
        ELO[k] = -ceilDiv(-(enc.lo << 64n), den << BigInt(SBITS)); EHI[k] = ceilDiv(enc.hi << 64n, den << BigInt(SBITS));
      }
      let SL = 0n; Lam.forEach((l, p) => { if (aL[p]) SL += l; });
      lams.push({ Lam, Ek, SL, ELO, EHI }); nLam++;
    }
    targets.set(`${t.j},${t.sg}`, { j: t.j, sg: t.sg, lams });
  }
  check(`class ${cls.index}: all multipliers >= 0`, negLam === 0, `${negLam}`);
  check(`class ${cls.index}: 78 targets`, targets.size === 78);
  // replay
  // value = eps*SL/2^64 + sum Ek B_k / 2^(64+BB) + (delta/2) sum Lam_p Qp / 2^(64+HB+2BB);  common denominator D:
  const D = (eps.d * 2n * deltaMax.d) << (64n + BigInt(HB) + 2n * BB);
  const sh1 = BigInt(HB) + 2n * BB;   // term1: eps.n*SL*2*delta.d*2^sh1 / D
  const sh2 = BigInt(HB) + BB;        // term2: t2*eps.d*2*delta.d*2^sh2 / D ; term3: delta.n*eps.d*t3 / D
  const twoSided = C.method === 'two-sided';
  let B = new Array(NV).fill(ONEB); let sweeps = 0; let maxB = ONEB; const hist = [];
  if (twoSided) {
    // signed Hessian enclosures on 2^-HB grid, rescaled by hinf: widen symmetric as |.|*hinf is not meaningful for
    // signed bounds; hinf applies only to one-sided certificates
    let BP = new Array(NV).fill(ONEB), BM = new Array(NV).fill(ONEB);
    for (sweeps = 1; sweeps <= 3000; sweeps++) {
      const M = BP.map((x, a) => (x > BM[a] ? x : BM[a]));
      const Qp = Hpos.map((ents) => {
        let s = 0n;
        for (const e of ents) {
          if (e.diag) { if (e.hi > 0n) s += e.hi * M[e.a] * M[e.a]; continue; }
          const cs = [BP[e.a] * BP[e.b], BM[e.a] * BM[e.b], -BP[e.a] * BM[e.b], -BM[e.a] * BP[e.b]];
          let mx = null; for (const h of [e.lo, e.hi]) for (const c of cs) { const v = h * c; if (mx === null || v > mx) mx = v; }
          s += 2n * mx;
        }
        return s;
      });
      const nBP = BP.slice(), nBM = BM.slice();
      for (let j = 0; j < NV; j++) for (const sg of [1, -1]) {
        const T = targets.get(`${j},${sg}`); let mn = null;
        for (const L of T.lams) {
          let lin = 0n;
          for (let k = 0; k < NV; k++) { const a1 = L.EHI[k] * BP[k], a2 = L.ELO[k] * BP[k], a3 = -L.EHI[k] * BM[k], a4 = -L.ELO[k] * BM[k]; let mx = a1; if (a2 > mx) mx = a2; if (a3 > mx) mx = a3; if (a4 > mx) mx = a4; lin += mx; }
          let t3 = 0n; for (let p = 0; p < m; p++) if (L.Lam[p]) t3 += L.Lam[p] * Qp[p];
          const num = eps.n * L.SL * (2n * deltaMax.d) * (1n << sh1) + lin * eps.d * 2n * deltaMax.d * (1n << sh2) + deltaMax.n * eps.d * t3;
          let val = ceilDiv(num << BB, D); if (val < 0n) val = 0n;
          if (mn === null || val < mn) mn = val;
        }
        if (sg > 0) { if (mn < nBP[j]) nBP[j] = mn; } else { if (mn < nBM[j]) nBM[j] = mn; }
      }
      const changed = nBP.some((x, k) => x !== BP[k]) || nBM.some((x, k) => x !== BM[k]);
      BP = nBP; BM = nBM;
      maxB = [...BP, ...BM].reduce((a, x) => (x > a ? x : a), 0n); hist.push(Number(maxB) / 2 ** 50);
      if (!changed) break;
    }
    B = BP.map((x, a) => (x > BM[a] ? x : BM[a]));
  } else
  for (sweeps = 1; sweeps <= 400; sweeps++) {
    // q_p(beta) * 2^(HB + 2BB)
    const Qp = Hpos.map((ents) => { let s = 0n; for (const e of ents) { if (e.W === 0n) continue; s += (e.diag ? 1n : 2n) * e.W * B[e.a] * B[e.b]; } return s; });
    const newB = B.slice();
    for (let j = 0; j < NV; j++) {
      let best = null;
      for (const sg of [1, -1]) {
        const T = targets.get(`${j},${sg}`); let mn = null;
        for (const L of T.lams) {
          let t2 = 0n; for (let k = 0; k < NV; k++) if (L.Ek[k]) t2 += L.Ek[k] * B[k];
          let t3 = 0n; for (let p = 0; p < m; p++) if (L.Lam[p]) t3 += L.Lam[p] * Qp[p];
          const num = eps.n * L.SL * (2n * deltaMax.d) * (1n << sh1)
            + t2 * eps.d * 2n * deltaMax.d * (1n << sh2)
            + deltaMax.n * eps.d * t3;
          const val = ceilDiv(num << BB, D);
          if (mn === null || val < mn) mn = val;
        }
        if (best === null || mn > best) best = mn;
      }
      if (best < newB[j]) newB[j] = best;
    }
    const changed = newB.some((x, k) => x !== B[k]); B = newB;
    maxB = B.reduce((a, x) => (x > a ? x : a), 0n); hist.push(Number(maxB) / 2 ** 50);
    if (!changed) break;
    if (maxB < ONEB && sweeps > 3 && hist.length > 2 && hist[hist.length - 1] < 1e-9) break;
  }
  const success = maxB < ONEB;
  const mb = Number(maxB) / 2 ** 50;
  const argmax = B.indexOf(maxB);
  results.push({ cls: cls.index, success, maxBeta: mb, argmax: VARS[argmax], sweeps, nLam, producer_exact_max_beta: cls.exact_max_beta });
  check(`class ${cls.index}: replay success (max beta < 1)`, success, `maxbeta ${mb}`);
}
if (!onlyClasses) check('classes cover all 128 raw branches', coveredBranches.size === 128 && C.classes.length === 32, `${coveredBranches.size}`);
const worst = results.reduce((a, r) => (r.maxBeta > a.maxBeta ? r : a), results[0]);
const out = { file, sha256: sha, eps: C.eps, delta: `${deltaMax.n}/${deltaMax.d}`, rcap: `${rcap.n}/${rcap.d}`, hinf: `${hinf.n}/${hinf.d}`, dropRow, n_classes: results.length, n_success: results.filter((r) => r.success).length, worst, results, nChecks, nFail, time: el() };
const tag = file.split('/').pop().replace('.json', '') + (dropRow ? '_DROP_' + dropRow.replace(/:/g, '_') : '') + (opt('--delta') ? '_delta' + opt('--delta').replace('/', '_') : '') + (opt('--hinf') ? '_hinf' + opt('--hinf').replace('/', '_') : '') + (opt('--widen') ? '_widen' + opt('--widen').replace('/', '_') : '') + (opt('--eps') ? '_eps' + opt('--eps').replace('/', '_') : '');
fs.writeFileSync(new URL(`./out/replay_${tag}.json`, import.meta.url), JSON.stringify(out, null, 1));
console.log(`replay: ${out.n_success}/${out.n_classes} classes succeed; worst class ${worst.cls} max beta ${worst.maxBeta} (${worst.argmax}; producer ${worst.producer_exact_max_beta}); ${nChecks} checks ${nFail} failures ${el()}`);
process.exit(nFail === 0 ? 0 : 1);
