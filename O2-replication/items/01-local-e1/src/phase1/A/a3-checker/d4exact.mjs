// d4exact.mjs -- a3: exact (K arithmetic, certified signs) upper bound for a4b's count table (T2)
//   N(g, 1/10) = #{ i in core : min_j dist(g Q_i, Q_j) <= 1/10 },  dist = max(|dx|, |dy|, |da|_{pi/2}),
// for the 7 elements g != id of D4 acting on [0,U]^2 (refl (x,y)->(U-x,y), rot (x,y)->(U-y,x)).
// Upper bound uses the centre test only (dropping the angle term can only increase N): i counts as close if for
// some core j neither |gx_i - x_j| > 1/10 nor |gy_i - y_j| > 1/10 is certified. The unique-labelling repair needs
// N(g, 3 rho + 1e-4) <= 8 for all g != id (a4b Remark 5); with rho <= 1/30, 3 rho + 1e-4 <= 1/10.
import fs from 'node:fs';
import { Q, Kq, ksub, kneg, kadd, ksign } from './klib.mjs';
import { SQ, U, CORE } from './geom.mjs';
const TENTH = Kq(Q(1n, 10n));
const act = (rot, refl, p) => { let [x, y] = p; if (refl) x = ksub(U, x); for (let k = 0; k < rot; k++) [x, y] = [ksub(U, y), x]; return [x, y]; };
const farCert = (a, b) => { const d = ksub(a, b); const s1 = ksign(ksub(d, TENTH)), s2 = ksign(ksub(kneg(d), TENTH)); return s1 === 1 || s2 === 1; }; // |a-b| > 1/10 certified
const table = []; let ok = true; let und = 0;
for (const refl of [0, 1]) for (let rot = 0; rot < 4; rot++) {
  if (!refl && !rot) continue;
  const close = [];
  for (const i of CORE) {
    const [gx, gy] = act(rot, refl, [SQ[i].x, SQ[i].y]);
    let isClose = false;
    for (const j of CORE) if (!(farCert(gx, SQ[j].x) || farCert(gy, SQ[j].y))) { isClose = true; break; }
    if (isClose) close.push(i);
  }
  table.push({ g: [rot, refl], N_upper_centre_only: close.length, close });
  if (close.length > 8) ok = false;
}
// identity control: every core square is close to itself -> N(id) = 13 (must NOT pass the <= 8 test)
let idN = 0; for (const i of CORE) { let c = false; for (const j of CORE) if (!(farCert(SQ[i].x, SQ[j].x) || farCert(SQ[i].y, SQ[j].y))) { c = true; break; } if (c) idN++; }
const out = { table, max_N_upper: Math.max(...table.map((t) => t.N_upper_centre_only)), identity_N: idN, ok_leq_8: ok, negctl_identity_rejected: idN > 8 };
fs.writeFileSync(new URL('./out/d4exact.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out));
process.exit(ok && idN > 8 ? 0 : 1);
