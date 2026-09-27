// certcheck.mjs -- a3 part (b): independent replay of a1b's chart-B' zero-cone certificates (certs_Bprime.json)
// and face-LP moduli certificates (moduli_Bprime.json), using a3's own chart rows/gradients (geom.mjs) and own
// K arithmetic (klib.mjs). Rank 39 is certified by a preconditioned interval test ||I - X M||_inf < 1 at t0
// (does not use irreducibility of P_t, different from a1b's det mod p). Negative controls must be rejected.
import fs from 'node:fs';
import crypto from 'node:crypto';
import { parseQ, Q, qadd, qcmp, qfloat, qstr, parseK, Kq, kadd, ksub, kmul, kneg, kscale, kiszero, keq, ksign, kfloat,
  kbounds, KZERO, KONE } from './klib.mjs';
import { VARS, VIDX, NV, FIXED_ROWS, MULTI, selections, rowData } from './geom.mjs';

const A1B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/';
const args = process.argv.slice(2);
const DO_MODULI = !args.includes('--no-moduli');
let nChecks = 0, nFail = 0; const fails = [];
function check(name, ok, info = '') { nChecks++; if (!ok) { nFail++; fails.push(name + ' ' + info); if (fails.length < 60) console.log('FAIL', name, info); } return ok; }
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const t0 = Date.now(); const el = () => ((Date.now() - t0) / 1000).toFixed(1) + 's';

const ROWCACHE = new Map();
const R = (id) => { if (!ROWCACHE.has(id)) ROWCACHE.set(id, rowData(id)); return ROWCACHE.get(id); };
function gradVec(id) { const d = R(id); const g = new Array(NV).fill(null); for (const [k, x] of d.grad) g[VIDX[k]] = x; return g; }

// A^T lam (lam: K elements or rationals via kscale) -> array of K
function ATlam(rows, lam, isRational = false) {
  const z = new Array(NV).fill(KZERO);
  rows.forEach((id, p) => {
    const l = lam[p]; if (l === null || l === undefined) return;
    if (isRational ? l.n === 0n : kiszero(l)) return;
    for (const [k, x] of R(id).grad) { const kk = VIDX[k]; if (kk === undefined) throw new Error('var outside chart ' + k); z[kk] = kadd(z[kk], isRational ? kscale(x, l) : kmul(x, l)); }
  });
  return z;
}
// ---------- rank certificate: ||I - X M||_inf < 1 with interval M at t0 ----------
function invFloat(M) {
  const n = M.length; const A = M.map((r, i) => [...r, ...Array.from({ length: n }, (_, j) => (i === j ? 1 : 0))]);
  for (let c = 0; c < n; c++) {
    let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
    if (Math.abs(A[p][c]) < 1e-300) return null;
    [A[c], A[p]] = [A[p], A[c]]; const piv = A[c][c];
    for (let j = 0; j < 2 * n; j++) A[c][j] /= piv;
    for (let r = 0; r < n; r++) if (r !== c) { const f = A[r][c]; if (f !== 0) for (let j = 0; j < 2 * n; j++) A[r][j] -= f * A[c][j]; }
  }
  return A.map((r) => r.slice(n));
}
const FB = 200, GB = 60;
function rankCert(gradRows) { // gradRows: array of 39 gradient vectors (K or null)
  const n = gradRows.length; if (n !== NV) return { ok: false, why: 'not square' };
  const lo = [], hi = [], Mf = [];
  for (let i = 0; i < n; i++) {
    lo.push([]); hi.push([]); Mf.push([]);
    for (let j = 0; j < n; j++) {
      const x = gradRows[i][j];
      if (!x || kiszero(x)) { lo[i].push(0n); hi[i].push(0n); Mf[i].push(0); continue; }
      const b = kbounds(x, FB); lo[i].push(b.lo); hi[i].push(b.hi); Mf[i].push(Number(b.lo) / 2 ** FB);
    }
  }
  const X = invFloat(Mf); if (!X) return { ok: false, why: 'float singular' };
  const Xi = X.map((r) => r.map((v) => BigInt(Math.round(v * 2 ** GB))));
  const ONE = 1n << BigInt(FB + GB); let worst = 0n;
  for (let i = 0; i < n; i++) {
    let rowsum = 0n;
    for (let j = 0; j < n; j++) {
      let slo = 0n, shi = 0n;
      for (let k = 0; k < n; k++) { const x = Xi[i][k]; if (x === 0n) continue; if (x > 0n) { slo += x * lo[k][j]; shi += x * hi[k][j]; } else { slo += x * hi[k][j]; shi += x * lo[k][j]; } }
      const I = i === j ? ONE : 0n; const rlo = I - shi, rhi = I - slo; // R = I - XM in [rlo, rhi]
      const m = (rlo < 0n ? -rlo : rlo) > (rhi < 0n ? -rhi : rhi) ? (rlo < 0n ? -rlo : rlo) : (rhi < 0n ? -rhi : rhi);
      rowsum += m;
    }
    if (rowsum > worst) worst = rowsum;
  }
  const normUp = Number(worst * 10n ** 18n / ONE) / 1e18;
  return { ok: worst < ONE, norm: normUp };
}

// ---------------- load certificates ----------------
const CERTP = A1B + 'certs_Bprime.json';
const certs = JSON.parse(fs.readFileSync(CERTP, 'utf8'));
const report = { certs_sha256: sha(CERTP) };
check('certs: chart Bp', certs.chart === 'Bp');
check('certs: variable order equals own', JSON.stringify(certs.variables) === JSON.stringify(VARS));
check('certs: squares', JSON.stringify(certs.squares) === JSON.stringify([0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]));
check('certs: multi_pairs equal own spec', JSON.stringify(certs.multi_pairs) === JSON.stringify(MULTI));
const myBranches = [...selections()];
check('own enumeration: 128 raw branches of 47 rows', myBranches.length === 128 && myBranches.every(([, r]) => r.length === 47));
const selKey = (s) => s.join(',');
const myBySel = new Map(myBranches.map(([s, r]) => [selKey(s), r]));

// first-order classes by exact gradient comparison (own)
function sameGrad(a, b) { const ga = R(a).grad, gb = R(b).grad; if (ga.size !== gb.size || R(a).aL !== R(b).aL) return false; for (const [k, x] of ga) { if (!gb.has(k) || !keq(x, gb.get(k))) return false; } return true; }
const classesOwn = [];
for (const [s, rows] of myBranches) {
  let found = null;
  for (const c of classesOwn) if (alignRows(rows, c.rows) !== null) { found = c; break; }
  if (found) found.members.push(selKey(s)); else classesOwn.push({ rows, members: [selKey(s)] });
}
check('own first-order classes: 32', classesOwn.length === 32, `${classesOwn.length}`);
report.own_first_order_classes = classesOwn.length;
console.log('classes', classesOwn.length, el());

// ---------------- zero-cone certificates ----------------
const covered = new Map(); let nBranchOK = 0; const rankNorms = []; let nPermuted = 0;
// member rows -> representative positions by exact gradient equality (greedy bijection); null if impossible
function alignRows(member, rep) {
  const used = new Array(member.length).fill(false); const out = [];
  for (const r of rep) { let f = -1; for (let q = 0; q < member.length; q++) if (!used[q] && (member[q] === r || sameGrad(member[q], r))) { f = q; break; } if (f < 0) return null; used[f] = true; out.push(member[f]); }
  return out;
}
function verifyCone(rows, lam, basis, tag, quiet = false) {
  // returns {eq, pos, rank}
  const z = ATlam(rows, lam);
  const eq = z.every(kiszero);
  const signs = lam.map(ksign);
  const pos = signs.every((s) => s === 1);
  let rk = { ok: false };
  if (basis) { const set = new Set(basis); if (set.size === NV && basis.every((b) => b >= 0 && b < rows.length)) rk = rankCert(basis.map((p) => gradVec(rows[p]))); }
  return { eq, pos, rank: rk.ok, norm: rk.norm, nUndec: signs.filter((s) => s === 'U').length };
}
certs.branches.forEach((C, ci) => {
  const lam = C.lam.map(parseK);
  check(`cert ${ci}: 47 rows and 47 multipliers`, C.rows.length === 47 && lam.length === 47);
  const rep = myBySel.get(selKey(C.selections[0]));
  check(`cert ${ci}: rows == own rows of its first selection`, JSON.stringify(rep) === JSON.stringify(C.rows));
  for (const s of C.selections) {
    const key = selKey(s);
    check(`cert ${ci}: selection ${key} not covered twice`, !covered.has(key)); covered.set(key, ci);
    const rowsRaw = myBySel.get(key);
    const rows = alignRows(rowsRaw, C.rows);
    if (!check(`cert ${ci} sel ${key}: member rows match representative rows by exact gradient (bijection)`, rows !== null)) return;
    if (JSON.stringify(rows) !== JSON.stringify(rowsRaw)) nPermuted++;
    const v = verifyCone(rows, lam, C.basis, `${ci}/${key}`);
    const ok = check(`cert ${ci} sel ${key}: A^T lam == 0 exactly (own rows)`, v.eq) & check(`cert ${ci} sel ${key}: all lam_r(t0) > 0 certified`, v.pos, `undecided ${v.nUndec}`) & check(`cert ${ci} sel ${key}: rank 39 (||I-XM||<1)`, v.rank, `norm ${v.norm}`);
    if (ok) nBranchOK++; if (v.norm !== undefined) rankNorms.push(v.norm);
  }
  // side normalisation: lam_r - tau * s_L > 0 with tau = 7216894943/10^12
  const tau = Q(7216894943n, 10n ** 12n);
  let sL = KZERO; C.rows.forEach((id, p) => { if (R(id).aL) sL = kadd(sL, lam[p]); });
  const okn = lam.every((l) => ksign(ksub(l, kmul(Kq(tau), sL))) === 1) && ksign(sL) === 1;
  check(`cert ${ci}: mu_r = lam_r/s_L >= 0.007216894943 for all r`, okn);
});
check('certs cover all 128 raw branches exactly once', covered.size === 128 && [...myBySel.keys()].every((k) => covered.has(k)));
report.cone = { branches_verified: nBranchOK, member_row_lists_needing_permutation: nPermuted, classes: certs.branches.length, rank_norm_max: Math.max(...rankNorms), rank_norm_min: Math.min(...rankNorms) };
console.log('cones', JSON.stringify(report.cone), el());

// ---------------- negative controls (must all be REJECTED) ----------------
const neg = [];
function negctl(name, rejected) { neg.push({ name, rejected }); check(`NEGCTL ${name} rejected`, rejected); }
{
  const C = certs.branches[0]; const rows = C.rows.slice(); const lam = C.lam.map(parseK);
  const bump = (l) => kadd(l, Kq(Q(1n, 10n ** 9n)));
  { const l2 = lam.slice(); l2[5] = bump(l2[5]); const v = verifyCone(rows, l2, C.basis); negctl('tampered stress coefficient lam[5] + 1e-9', !(v.eq && v.pos)); }
  { const l2 = lam.slice(); l2[3] = kneg(l2[3]); const v = verifyCone(rows, l2, C.basis); negctl('negated multiplier lam[3]', !(v.eq && v.pos)); }
  { const p = rows.indexOf('shelfmid:6'); const r2 = rows.filter((_, q) => q !== p), l2 = lam.filter((_, q) => q !== p); const v = verifyCone(r2, l2, null); negctl('midpoint shelf row removed (stress kept)', !(v.eq && v.pos)); }
  { const r2 = rows.slice(); r2[rows.indexOf('shelfmid:6')] = 'shelf:6:2'; const v = verifyCone(r2, lam, C.basis); negctl('midpoint row replaced by refuted vertex row shelf:6:2', !(v.eq && v.pos && v.rank)); }
  { const r2 = rows.slice(); r2[rows.indexOf('shelfmid:6')] = 'shelf:6:3'; const v = verifyCone(r2, lam, C.basis); negctl('midpoint row replaced by vertex row shelf:6:3', !(v.eq && v.pos && v.rank)); }
  { const p = rows.indexOf('strut:8:3:16:1'); const r2 = rows.filter((_, q) => q !== p), l2 = lam.filter((_, q) => q !== p); const v = verifyCone(r2, l2, null); negctl('strut S4 removed', !(v.eq && v.pos)); }
  { const p = rows.indexOf('strut:3:3:12:1'); const r2 = rows.filter((_, q) => q !== p), l2 = lam.filter((_, q) => q !== p); const v = verifyCone(r2, l2, null); negctl('strut S13 removed', !(v.eq && v.pos)); }
  { const l2 = lam.slice(); l2[10] = kadd(l2[10], l2[10]); const v = verifyCone(rows, l2, C.basis); negctl('multiplier lam[10] doubled', !(v.eq && v.pos)); }
  { const b2 = C.basis.slice(); b2[0] = b2[1]; const v = verifyCone(rows, lam, b2); negctl('duplicated basis row (rank)', !v.rank); }
  { // certificate of class 0 applied to a branch of another class
    const other = certs.branches[1]; const rows1 = myBySel.get(selKey(other.selections[0]));
    const v = verifyCone(rows1, lam, C.basis); negctl('class-0 stress applied to class-1 branch', !(v.eq && v.pos));
  }
  { // basis containing a row whose removal leaves a singular minor: replace the shelf row by a wall row twice
    const b2 = C.basis.slice(); const pw = rows.indexOf('wall:1:1:x>=0'); const pw2 = rows.indexOf('wall:1:2:x>=0');
    // rows 'wall:1:1:x>=0','wall:1:2:x>=0' differ; use a genuine singular: take gradient matrix with two identical rows
    const gv = b2.map((p) => gradVec(rows[p])); gv[0] = gv[1]; const rk = rankCert(gv); negctl('singular minor (two equal rows)', !rk.ok);
  }
}
report.negative_controls_cone = neg.slice();
console.log('negctl cone', neg.map((x) => x.rejected ? 1 : 0).join(''), el());

// ---------------- moduli certificates ----------------
if (DO_MODULI) {
  const MP = A1B + 'moduli_Bprime.json';
  const mod = JSON.parse(fs.readFileSync(MP, 'utf8'));
  report.moduli_sha256 = sha(MP);
  const KAPPA = Q(2767491n, 10n ** 9n), CC = Q(13482034521n, 10n ** 12n);
  let nK = 0, nC = 0, nF = 0; let minK = null, minC = null, minKface = '', minCface = '';
  const classKeys = new Set(certs.branches.map((C) => JSON.stringify(C.rows)));
  const faceE = (rows, y, i, sg) => {
    const z = ATlam(rows, y, true);
    let E = sg > 0 ? kneg(z[i]) : z[i]; let und = 0;
    for (let k = 0; k < NV; k++) { if (k === i) continue; const s = ksign(z[k]); if (s === 'U') und++; if (s === 1) E = ksub(E, z[k]); else if (s === -1) E = kadd(E, z[k]); }
    return { E, und };
  };
  const bump = (kind) => ({ K: KAPPA, C: CC, F: Q(0n) }[kind]);
  mod.branches.forEach((B, bi) => {
    const rows = B.rows;
    check(`moduli ${bi}: rows are a certified first-order class`, classKeys.has(JSON.stringify(rows)));
    const aL = rows.map((id) => R(id).aL);
    for (const kind of ['K', 'C']) {
      const faces = B[kind]; const seen = new Set();
      for (const f of faces) {
        const [i, sg] = f.face; seen.add(`${i},${sg}`);
        const y = rows.map((_, p) => (f.y[String(p)] !== undefined ? parseQ(f.y[String(p)]) : Q(0n)));
        const nonneg = y.every((q) => q.n >= 0n);
        let norm = Q(0n);
        if (f.type === 'K' || f.type === 'F') y.forEach((q) => { norm = qadd(norm, q); }); else y.forEach((q, p) => { if (aL[p]) norm = qadd(norm, q); });
        const normOK = qcmp(norm, Q(1n)) === 0 && (f.type !== 'F' || y.every((q, p) => !aL[p] || q.n === 0n));
        const typeOK = kind === 'K' ? f.type === 'K' : (f.type === 'C' || f.type === 'F');
        const { E, und } = faceE(rows, y, i, sg);
        const target = bump(f.type);
        const s = ksign(ksub(E, Kq(target)));
        const okE = f.type === 'F' ? s === 1 : (s === 1 || s === 0);
        check(`moduli ${bi} ${kind} face ${VARS[i]}${sg > 0 ? '+' : '-'} (${f.type})`, nonneg && normOK && typeOK && okE && und === 0, `nonneg ${nonneg} norm ${normOK} E ${kfloat(E)} und ${und}`);
        if (f.type === 'K') { nK++; const e = kfloat(E); if (minK === null || e < minK) { minK = e; minKface = VARS[i] + (sg > 0 ? '+' : '-'); } }
        else if (f.type === 'C') { nC++; const e = kfloat(E); if (minC === null || e < minC) { minC = e; minCface = VARS[i] + (sg > 0 ? '+' : '-'); } }
        else nF++;
      }
      check(`moduli ${bi} ${kind}: all 78 faces present once`, seen.size === 78 && faces.length === 78);
    }
    if (bi % 8 === 7) console.log('moduli branch', bi, el());
  });
  check('moduli: 32 branches', mod.branches.length === 32);
  check('moduli: faces 2496 K + (C+F) 2496', nK === 2496 && nC + nF === 2496, `${nK} ${nC} ${nF}`);
  report.moduli = { K_faces: nK, C_faces: nC, F_faces: nF, min_E_K_float: minK, min_E_K_face: minKface, min_E_C_float: minC, min_E_C_face: minCface, kappa_claim: '2767491/10^9', c_claim: '13482034521/10^12' };
  // negative controls on moduli: inflated claims must fail on the weakest face
  {
    const B = mod.branches[0]; const rows = B.rows;
    const f = B.K.find((ff) => VARS[ff.face[0]] === 't7' && ff.face[1] === 1);
    const y = rows.map((_, p) => (f.y[String(p)] !== undefined ? parseQ(f.y[String(p)]) : Q(0n)));
    const { E } = faceE(rows, y, f.face[0], f.face[1]);
    negctl('kappa x1.01 on face t7+', ksign(ksub(E, Kq(Q(2767491n * 101n, 10n ** 11n)))) === -1);
    negctl('kappa >= 0.00277 on face t7+', ksign(ksub(E, Kq(Q(277n, 10n ** 5n)))) === -1);
    const y2 = y.map((q) => Q(q.n * 2n, q.d)); const E2 = faceE(rows, y2, f.face[0], f.face[1]).E; // unnormalised y: bound not valid; normalisation check must catch it
    let norm2 = Q(0n); y2.forEach((q) => { norm2 = qadd(norm2, q); });
    negctl('unnormalised dual y (sum 2) rejected by normalisation check', qcmp(norm2, Q(1n)) !== 0);
    const fc = B.C.find((ff) => VARS[ff.face[0]] === 't7' && ff.face[1] === 1 && ff.type === 'C');
    const yc = rows.map((_, p) => (fc.y[String(p)] !== undefined ? parseQ(fc.y[String(p)]) : Q(0n)));
    const Ec = faceE(rows, yc, fc.face[0], fc.face[1]).E;
    negctl('c >= 0.0135 on face t7+', ksign(ksub(Ec, Kq(Q(135n, 10n ** 4n)))) === -1);
    // negative dual entry
    const y3 = y.slice(); const p0 = y3.findIndex((q) => q.n > 0n); y3[p0] = Q(-y3[p0].n, y3[p0].d);
    negctl('dual with a negative entry rejected', !y3.every((q) => q.n >= 0n));
    report.t7plus = { E_K_float: kfloat(E), E_C_float: kfloat(Ec) };
  }
  console.log('moduli', JSON.stringify(report.moduli), el());
}
report.negative_controls = neg; report.nChecks = nChecks; report.nFail = nFail; report.fails = fails.slice(0, 100); report.time = el();
fs.writeFileSync(new URL('./out/certcheck.json', import.meta.url), JSON.stringify(report, null, 1));
console.log(`certcheck: ${nChecks} checks, ${nFail} failures, negctl ${neg.filter((x) => x.rejected).length}/${neg.length} rejected, ${el()}`);
process.exit(nFail === 0 ? 0 : 1);
