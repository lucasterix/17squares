// e1check.mjs -- a3 part (a): E1 feasibility and exact zero set of the active constraints; consistency of the
// chart-B' spec with the E1 zero set. Exit 0 iff all checks pass.
import fs from 'node:fs';
import { E1JSON, PT_DESC, T0_IN, TREF, SBITS, parseQ, Q, qcmp, qstr, qfloat, K, Kint, Kq, parseK, kadd, ksub, kmul, kneg,
  kiszero, keq, ksign, kfloat, kpolyDesc, kfromT, KZERO, KONE, kencl, DEG, ceilDiv, floorDiv } from './klib.mjs';
import { SQ, U, vert, normal, dot, vsub, center, rho, J, CORE, FIXED_ROWS, MULTI, rowData, EPS } from './geom.mjs';

let nChecks = 0, nFail = 0; const fails = [];
function check(name, ok, info = '') { nChecks++; if (!ok) { nFail++; fails.push(name + ' ' + info); console.log('FAIL', name, info); } }
const out = {};

// ---- t0 ----
{
  const [a, b] = T0_IN;
  // derivative P_t' on [a,b] by interval evaluation with exact rationals (all powers positive since a > 0)
  const n = PT_DESC.length - 1; let lo = Q(0n), hi = Q(0n);
  for (let i = 0; i < n; i++) { // term coefficient of t^(n-1-i) in P'
    const c = PT_DESC[i] * BigInt(n - i); const e = BigInt(n - 1 - i);
    const pa = Q(a.n ** e, a.d ** e), pb = Q(b.n ** e, b.d ** e);
    if (c >= 0n) { lo = { n: lo.n * pa.d + c * pa.n * lo.d, d: lo.d * pa.d }; hi = { n: hi.n * pb.d + c * pb.n * hi.d, d: hi.d * pb.d }; }
    else { lo = { n: lo.n * pb.d + c * pb.n * lo.d, d: lo.d * pb.d }; hi = { n: hi.n * pa.d + c * pa.n * hi.d, d: hi.d * pa.d }; }
  }
  const derivPos = lo.n > 0n; const derivNeg = hi.n < 0n;
  check('t0: given interval 0 < a < b', a.n > 0n && qcmp(a, b) < 0);
  check("t0: P_t' has constant sign on [a,b] (unique root)", derivPos || derivNeg, `lo=${qfloat(lo)} hi=${qfloat(hi)}`);
  const w = TREF.hi - TREF.lo;
  check('t0: refined dyadic bracket width <= 2^-S', w <= 1n);
  const t0f = Number((TREF.lo * 10n ** 30n) >> BigInt(SBITS)) / 1e30;
  out.t0 = { float: t0f, bisection_steps: TREF.steps, S: SBITS, dPt_sign: derivPos ? '+' : '-' };
  check('t0 float matches e1_exact t0_float', Math.abs(t0f - Number(E1JSON.t0_float)) < 1e-15, `${t0f}`);
}
// ---- field identities ----
const t = kfromT();
{
  const L = U;
  check('K: P_t(t) == 0', kiszero(kpolyDesc(PT_DESC, t)));
  const lhs = kmul(L, ksub(kadd(KONE, kadd(t, t)), kmul(t, t)));
  const rhs = kmul(kadd(t, KONE), kadd(t, Kint(5)));
  check('K: L (1+2t-t^2) == (t+1)(t+5)', keq(lhs, rhs));
  check('K: P_L(L) == 0', kiszero(kpolyDesc(E1JSON.P_L_desc.map(BigInt), L)));
  const c = parseK(E1JSON.K.c), s = parseK(E1JSON.K.s), c7 = parseK(E1JSON.K.c7), s7 = parseK(E1JSON.K.s7), wv = parseK(E1JSON.K.w);
  check('K: c^2+s^2 == 1', keq(kadd(kmul(c, c), kmul(s, s)), KONE));
  check('K: c7^2+s7^2 == 1', keq(kadd(kmul(c7, c7), kmul(s7, s7)), KONE));
  // tan(theta/2) = t:  c = (1-t^2)/(1+t^2), s = 2t/(1+t^2)
  const tt = kmul(t, t);
  check('K: c (1+t^2) == 1-t^2', keq(kmul(c, kadd(KONE, tt)), ksub(KONE, tt)));
  check('K: s (1+t^2) == 2t', keq(kmul(s, kadd(KONE, tt)), kadd(t, t)));
  const ww = kmul(wv, wv);
  check('K: c7 (1+w^2) == 1-w^2', keq(kmul(c7, kadd(KONE, ww)), ksub(KONE, ww)));
  check('K: s7 (1+w^2) == 2w', keq(kmul(s7, kadd(KONE, ww)), kadd(wv, wv)));
  // W(t) = W_num(t)/W_den
  const Wn = kpolyDesc(E1JSON.W_num_desc.map(BigInt), t);
  check('K: w == W_num(t)/W_den', keq(kmul(wv, Kint(E1JSON.W_den)), Wn));
  // U interval: P_L sign change and L(t0) inside
  const [cu, du] = E1JSON.U_isolating_interval.map(parseQ);
  const plq = (q) => { let acc = 0n; const cs = E1JSON.P_L_desc.map(BigInt); for (let i = 0; i < cs.length; i++) acc = acc * q.n + cs[i] * (q.d ** BigInt(i)); return acc; };
  check('U: P_L sign change at given endpoints', (plq(cu) > 0n) !== (plq(du) > 0n) && plq(cu) !== 0n && plq(du) !== 0n);
  check('U: L(t0) > cU', ksign(ksub(L, Kq(cu))) === 1); check('U: L(t0) < dU', ksign(ksub(Kq(du), L)) === 1);
  out.U_float = kfloat(L);
  check('U float', Math.abs(out.U_float - 4.67553009360455) < 1e-13, `${out.U_float}`);
  const thB = 2 * Math.atan(out.t0.float) * 180 / Math.PI, th7 = 2 * Math.atan(kfloat(wv)) * 180 / Math.PI;
  out.theta_B_deg = thB; out.theta_7_deg = th7;
  check('theta_B = 50.1950410202 deg', Math.abs(thB - 50.1950410202) < 1e-9, `${thB}`);
  check('theta_7 = 36.6237863834 deg', Math.abs(th7 - 36.6237863834) < 1e-9, `${th7}`);
}
// ---- squares ----
const ANG = {};
for (const S of SQ) {
  check(`sq${S.i}: cos^2+sin^2 == 1`, keq(kadd(kmul(S.c, S.c), kmul(S.s, S.s)), KONE));
  const ang = Math.atan2(kfloat(S.s), kfloat(S.c)) * 180 / Math.PI; ANG[S.i] = ang;
  const fl = [kfloat(S.x), kfloat(S.y), kfloat(S.c), kfloat(S.s)];
  check(`sq${S.i}: float display matches`, fl.every((z, a) => Math.abs(z - S.float[a]) < 1e-12));
  for (let k = 0; k < 4; k++) {
    const P = vert(S.i, k); const Vs = S.vertices[k].map(parseK);
    check(`sq${S.i}: vertex ${k} matches stored`, keq(P[0], Vs[0]) && keq(P[1], Vs[1]));
  }
}
out.angles_deg = ANG;
const tilted = { B: [0, 3, 4, 5, 8, 13], s7: [7], axis: [1, 2, 6, 9, 10, 11, 12, 14, 15, 16] };
for (const i of tilted.B) check(`angle sq${i} = theta_B`, Math.abs(ANG[i] - out.theta_B_deg) < 1e-9, `${ANG[i]}`);
check('angle sq7 = theta_7', Math.abs(ANG[7] - out.theta_7_deg) < 1e-9);
for (const i of tilted.axis) check(`angle sq${i} = 0 (exact)`, kiszero(SQ[i].s) && keq(SQ[i].c, KONE));

// ---- containment and exact wall zero set ----
const wallZero = []; let undecided = 0;
for (const S of SQ) for (let k = 0; k < 4; k++) {
  const P = vert(S.i, k);
  const tests = [['x>=0', P[0]], ['y>=0', P[1]], ['x<=L', ksub(U, P[0])], ['y<=L', ksub(U, P[1])]];
  for (const [w, val] of tests) {
    const sg = ksign(val); if (sg === 'U') undecided++;
    check(`wall sq${S.i} v${k} ${w} >= 0`, sg === 0 || sg === 1);
    if (sg === 0) wallZero.push(`wall:${S.i}:${k}:${w}`);
  }
}
out.wall_zero_set = wallZero;
// ---- pairwise SAT and exact zero set ----
const pairInfo = []; const tightIncid = [];
for (let i = 0; i < 17; i++) for (let j = i + 1; j < 17; j++) {
  const lines = [];
  for (const [o, q] of [[i, j], [j, i]]) for (let m = 0; m < 4; m++) {
    const n = normal(o, m), ao = center(o); const vals = [];
    for (let k = 0; k < 4; k++) vals.push(ksub(dot(n, vsub(vert(q, k), ao)), Kq(Q(1n, 2n))));
    const sg = vals.map(ksign); if (sg.includes('U')) undecided++;
    const sep = sg.every((s) => s === 0 || s === 1);
    if (sep) {
      const zeros = [0, 1, 2, 3].filter((k) => sg[k] === 0);
      // contact test for zero vertices: tangential coordinate within [-1/2,1/2]
      const onEdge = zeros.filter((k) => { const tg = dot(J(n), vsub(vert(q, k), ao)); const a1 = ksign(ksub(Kq(Q(1n, 2n)), tg)), a2 = ksign(kadd(Kq(Q(1n, 2n)), tg)); return (a1 === 0 || a1 === 1) && (a2 === 0 || a2 === 1); });
      lines.push({ o, m, q, zeros, onEdge, minpos: zeros.length === 0 });
    }
  }
  const ok = lines.length > 0;
  check(`pair (${i},${j}) separated by an edge line (SAT)`, ok);
  const tight = lines.filter((l) => l.zeros.length > 0);
  const contact = tight.some((l) => l.onEdge.length > 0) && !lines.some((l) => l.minpos);
  // if some separating line has strictly positive min, the squares are at positive distance
  if (tight.length) {
    pairInfo.push({ pair: [i, j], contact, tight_lines: tight.map((l) => ({ line: `${l.o}:${l.m}`, zero_vertices: l.zeros.map((k) => `${l.q}:${k}`), on_edge: l.onEdge.map((k) => `${l.q}:${k}`) })) });
    for (const l of tight) for (const k of l.zeros) tightIncid.push(`pair:${l.o}:${l.m}:${l.q}:${k}`);
  }
}
out.undecided_signs = undecided;
check('no undecided sign in E1 checks', undecided === 0);
out.pairs_with_tight_lines = pairInfo;
out.n_contact_pairs = pairInfo.filter((p) => p.contact).length;
out.n_tight_pairs = pairInfo.length;
out.n_tight_vertex_line_incidences = tightIncid.length;
out.n_wall_zero = wallZero.length;

// ---- chart B' spec vs E1 zero set ----
const coreSet = new Set(CORE);
const derivedWalls = wallZero.filter((w) => coreSet.has(+w.split(':')[1])).sort();
const specWalls = FIXED_ROWS.filter((r) => r.startsWith('wall')).sort();
check("chart B': wall rows == E1-zero wall incidences of core squares", JSON.stringify(derivedWalls) === JSON.stringify(specWalls), JSON.stringify({ derivedWalls, specWalls }));
// derived pair rows grouped by (pair, line)
const corePairs = pairInfo.filter((p) => coreSet.has(p.pair[0]) && coreSet.has(p.pair[1]));
const specPairLines = {}; // "i,j" -> array of sorted row sets
for (const r of FIXED_ROWS.filter((r) => r.startsWith('pair'))) { const p = r.split(':'); const key = [+p[1], +p[3]].sort((a, b) => a - b).join(','); (specPairLines[key] ||= []).push([r]); }
// merge fixed rows of same pair into one option
for (const key of Object.keys(specPairLines)) specPairLines[key] = [specPairLines[key].flat().sort()];
for (const [pr, opts] of MULTI) specPairLines[pr.join(',')] = opts.map((o) => o.slice().sort());
const derivedPairLines = {};
for (const p of corePairs.filter((p) => p.contact)) derivedPairLines[p.pair.join(',')] = p.tight_lines.map((l) => l.zero_vertices.map((zv) => `pair:${l.line}:${zv}`).sort());
const norm = (obj) => JSON.stringify(Object.keys(obj).sort().map((k) => [k, obj[k].map((o) => o.join('|')).sort()]));
check("chart B': core pair rows/options == E1-tight lines and their zero vertices", norm(derivedPairLines) === norm(specPairLines), '\nderived ' + norm(derivedPairLines) + '\nspec    ' + norm(specPairLines));
out.core_contact_pairs = Object.keys(derivedPairLines).length;
check('15 core contact pairs', out.core_contact_pairs === 15);
out.noncore_contact_pairs = pairInfo.filter((p) => p.contact && !(coreSet.has(p.pair[0]) && coreSet.has(p.pair[1]))).map((p) => ({ pair: p.pair, lines: p.tight_lines.map((l) => l.line + ' zeros ' + l.zero_vertices.join(',')) }));
out.noncore_walls = wallZero.filter((w) => !coreSet.has(+w.split(':')[1]));
// every core tight pair is a contact pair?
out.core_tight_pairs_not_contact = corePairs.filter((p) => !p.contact).map((p) => p.pair);
// all 47x128 rows vanish at E1
const allRows = new Set(FIXED_ROWS); for (const [, opts] of MULTI) for (const o of opts) for (const r of o) allRows.add(r);
let nz = 0; for (const r of allRows) { const d = rowData(r); if (!kiszero(d.val)) { nz++; check(`row ${r} vanishes at E1`, false); } }
check("chart B': all 63 distinct rows vanish exactly at E1", allRows.size === 63 && nz === 0, `${allRows.size}`);
out.n_distinct_rows = allRows.size;
// midpoint = average of the two vertex rows (exact)
{
  const m = rowData('shelfmid:6'), a = rowData('shelf:6:2'), b = rowData('shelf:6:3');
  check('shelfmid:6 == (shelf:6:2 + shelf:6:3)/2 at E1 (value)', keq(kadd(m.val, m.val), kadd(a.val, b.val)));
  const gsum = new Map(); for (const g of [a.grad, b.grad]) for (const [k, x] of g) gsum.set(k, gsum.has(k) ? kadd(gsum.get(k), x) : x);
  let okg = true; for (const [k, x] of gsum) { const mm = m.grad.get(k) || KZERO; if (!keq(kadd(mm, mm), x)) okg = false; }
  for (const [k] of m.grad) if (!gsum.has(k)) okg = false;
  check('shelfmid:6 gradient == average of vertex-row gradients', okg);
  out.shelfmid_grad = Object.fromEntries([...m.grad].map(([k, x]) => [k, kfloat(x)]));
}
// strut feet: tangential offset f = u_H.(P - a_H) interior
for (const [H, Kk] of [[8, 16], [3, 12]]) {
  const P = vert(Kk, 1); const f = dot([SQ[H].c, SQ[H].s], vsub(P, center(H)));
  const ff = kfloat(f); out[`strut_foot_f_H${H}`] = ff;
  check(`strut H=${H}: |f| < 1/2`, ksign(ksub(Kq(Q(1n, 2n)), f)) === 1 && ksign(kadd(Kq(Q(1n, 2n)), f)) === 1);
}
// ---- negative controls (must be detected): container shrunk to U - 1e-9; square 7 shifted by 1e-9 into square 8 ----
{
  const Us = ksub(U, Kq(Q(1n, 10n ** 9n))); let viol = 0;
  for (const S of SQ) for (let k = 0; k < 4; k++) { const P = vert(S.i, k); for (const val of [ksub(Us, P[0]), ksub(Us, P[1])]) if (ksign(val) === -1) viol++; }
  check('NEGCTL: E1 in [0, U-1e-9]^2 violates some wall (certified)', viol > 0, `${viol}`);
  out.negctl_shrunk_container_violations = viol;
  // shift square 7 by -1e-9 along the normal n_{8,1} of the contact line (pair:8:1:7:3): the row becomes negative
  const n = normal(8, 1); const d = Kq(Q(1n, 10n ** 9n));
  const P = vert(7, 3); const Psh = [ksub(P[0], kmul(n[0], d)), ksub(P[1], kmul(n[1], d))];
  const val = ksub(dot(n, vsub(Psh, center(8))), Kq(Q(1n, 2n)));
  // with square 7 moved, line 8:1 no longer separates; also check no other line of (7,8) separates the moved square
  let sep = false;
  for (const [o, q, mv] of [[7, 8, true], [8, 7, false]]) for (let m = 0; m < 4; m++) {
    const nn = normal(o, m); let all = true;
    for (let k = 0; k < 4; k++) {
      let Pq = vert(q, k), ao = center(o);
      if (q === 7) Pq = [ksub(Pq[0], kmul(n[0], d)), ksub(Pq[1], kmul(n[1], d))];
      if (o === 7) ao = [ksub(ao[0], kmul(n[0], d)), ksub(ao[1], kmul(n[1], d))];
      const s2 = ksign(ksub(dot(nn, vsub(Pq, ao)), Kq(Q(1n, 2n)))); if (!(s2 === 0 || s2 === 1)) { all = false; break; }
    }
    if (all) sep = true;
  }
  check('NEGCTL: square 7 shifted 1e-9 into square 8 -> pair (7,8) not separated by any edge line (certified)', ksign(val) === -1 && !sep);
  out.negctl_shift7_detected = ksign(val) === -1 && !sep;
}
out.nChecks = nChecks; out.nFail = nFail; out.fails = fails;
fs.writeFileSync(new URL('./out/e1check.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ t0: out.t0, U: out.U_float, n_wall_zero: out.n_wall_zero, n_tight_pairs: out.n_tight_pairs, n_contact_pairs: out.n_contact_pairs, n_incid: out.n_tight_vertex_line_incidences, core_contact_pairs: out.core_contact_pairs, core_tight_not_contact: out.core_tight_pairs_not_contact, undecided, noncore_contact: out.noncore_contact_pairs, noncore_walls: out.noncore_walls }, null, 0));
console.log(`e1check: ${nChecks} checks, ${nFail} failures`);
process.exit(nFail === 0 ? 0 : 1);
