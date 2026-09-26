// Second-language check: P_L (e1_exact.json) vs external degree-18 polynomial text (BigInt). Exit 0 iff equal and tamper rejected.
const fs = require('fs');
const D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/';
const e1 = JSON.parse(fs.readFileSync(D + 'phase1/shared/e1_exact.json', 'utf8'));
const txt = fs.readFileSync(D + 'phase2/S7/s7-front/jlevy_n017_minpoly_de282a8.txt', 'utf8').trim().split('=')[0].replace(/\s/g, '');
const coef = new Map();
for (const m of txt.matchAll(/([+-]?\d+)(s(\^\{?\d+\}?)?)?/g)) {
  let k = 0; if (m[2] === 's') k = 1; else if (m[2]) k = parseInt(m[2].match(/\d+/)[0]);
  coef.set(k, (coef.get(k) || 0n) + BigInt(m[1]));
}
const ext = []; for (let k = 18; k >= 0; k--) ext.push(coef.get(k) || 0n);
const ours = e1.P_L_desc.map(c => BigInt(c));
const eq = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);
const bad = ours.slice(); bad[3] += 1n;
const r1 = eq(ext, ours), r2 = !eq(ext, bad);
console.log('P_L equal:', r1, '| tamper rejected:', r2, '| degree', ext.length - 1);
process.exit(r1 && r2 ? 0 : 1);
