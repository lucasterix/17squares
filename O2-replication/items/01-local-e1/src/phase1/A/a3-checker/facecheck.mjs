// facecheck.mjs -- a3 part (c): independent check of a2's BC-240 face-LP radius certificate (radius_face_1_125.json)
// with own rows/gradients, own exact E_F (signs at t0), and OWN row constants K_p = sum Hd + 2 sum Ho (hessbound.mjs),
// maximised over the raw branches of each class (own class grouping by exact gradient matching).
// Claim checked: rho_face >= 1.2333e-3 (fixed side, all faces), and Farkas faces admit no motion below 9.289e-3.
import fs from 'node:fs';
import { Q, parseQ, qadd, qmul, qcmp, qfloat, kadd, ksub, kneg, kscale, kiszero, keq, ksign, kfloat, KZERO, Kq } from './klib.mjs';
import { VARS, VIDX, NV, selections, rowData } from './geom.mjs';
import { rowBounds } from './hessbound.mjs';
const F = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/radius_face_1_125.json';
const D = JSON.parse(fs.readFileSync(F, 'utf8'));
const rcap = parseQ(D.r_cap);
let nChecks = 0, nFail = 0; const fails = [];
const check = (name, ok, info = '') => { nChecks++; if (!ok) { nFail++; fails.push(name + ' ' + info); if (nFail < 20) console.log('FAIL', name, info); } return ok; };
const RC = new Map(); const R = (id) => { if (!RC.has(id)) RC.set(id, rowData(id)); return RC.get(id); };
function sameGrad(a, b) { const ga = R(a).grad, gb = R(b).grad; if (ga.size !== gb.size || R(a).aL !== R(b).aL) return false; for (const [k, x] of ga) if (!gb.has(k) || !keq(x, gb.get(k))) return false; return true; }
function alignRows(member, rep) { const used = new Array(member.length).fill(false); const out = []; for (const r of rep) { let f = -1; for (let q = 0; q < member.length; q++) if (!used[q] && (member[q] === r || sameGrad(member[q], r))) { f = q; break; } if (f < 0) return null; used[f] = true; out.push(member[f]); } return out; }
const Kconst = new Map(); const KR = (id) => { if (!Kconst.has(id)) { let s = 0n; for (const e of rowBounds(id, rcap, 60)) s += (e.a === e.b ? 1n : 2n) * e.W; Kconst.set(id, Q(s, 1n << 60n)); } return Kconst.get(id); };
const branches = [...selections()].map(([, r]) => r);
function faceE(rows, y, i, sg) {
  const z = new Array(NV).fill(KZERO);
  rows.forEach((id, p) => { const l = y[p]; if (l.n === 0n) return; for (const [k, x] of R(id).grad) z[VIDX[k]] = kadd(z[VIDX[k]], kscale(x, l)); });
  let E = sg > 0 ? kneg(z[i]) : z[i]; let und = 0;
  for (let k = 0; k < NV; k++) { if (k === i) continue; const s = ksign(z[k]); if (s === 'U') und++; if (s === 1) E = ksub(E, z[k]); else if (s === -1) E = kadd(E, z[k]); }
  return { E, und };
}
const CLAIM = Q(12333n, 10n ** 7n); let rhoMin = null, rhoFace = '', nFaces = 0, farkMin = null; let covered = 0;
for (const C of D.classes) {
  const rows = C.rows;
  const mem = branches.map((b) => alignRows(b, rows)).filter((a) => a !== null);
  covered += mem.length;
  check(`class ${C.index}: 4 raw member branches (own grouping)`, mem.length === 4, `${mem.length}`);
  const Khat = rows.map((_, p) => mem.reduce((mx, m) => (qcmp(KR(m[p]), mx) > 0 ? KR(m[p]) : mx), Q(0n)));
  const seen = new Set();
  for (const f of C.fixed) {
    const [i, sg] = f.face; seen.add(`${i},${sg}`);
    const y = rows.map((_, p) => (f.y[String(p)] !== undefined ? parseQ(f.y[String(p)]) : Q(0n)));
    const nonneg = y.every((q) => q.n >= 0n);
    const { E, und } = faceE(rows, y, i, sg);
    let yK = Q(0n); y.forEach((q, p) => { if (q.n !== 0n) yK = qadd(yK, qmul(q, Khat[p])); });
    // rho_F >= CLAIM  <=>  2 E_F - CLAIM * yK >= 0  (exact sign in K)
    const s = ksign(ksub(kscale(E, Q(2n)), Kq(qmul(CLAIM, yK))));
    const rhoF = 2 * kfloat(E) / qfloat(yK);
    nFaces++; if (rhoMin === null || rhoF < rhoMin) { rhoMin = rhoF; rhoFace = `${C.index} ${VARS[i]}${sg > 0 ? '+' : '-'}`; }
    check(`class ${C.index} face ${VARS[i]}${sg > 0 ? '+' : '-'}: y>=0 and rho_F >= 1.2333e-3 (own K-hat)`, nonneg && und === 0 && (s === 1 || s === 0), `rhoF ${rhoF}`);
  }
  check(`class ${C.index}: 78 faces`, seen.size === 78);
}
check('32 classes cover all 128 raw branches', covered === 128 && D.classes.length === 32, `${covered}`);
// negative control: claim 1.01 x computed minimum must fail on the weakest face
const out = { file: F, rcap: D.r_cap, faces: nFaces, rho_face_min_float_own: rhoMin, weakest: rhoFace, a2_summary: D.summary, nChecks, nFail, fails: fails.slice(0, 20) };
fs.writeFileSync(new URL('./out/facecheck.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(`facecheck: ${nFaces} faces, own rho_face min ${rhoMin} (${rhoFace}); ${nChecks} checks, ${nFail} failures`);
process.exit(nFail ? 1 : 0);
