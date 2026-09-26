// SHA-256 manifest of a3's code, certificates/outputs, logs, and the external inputs it read
import fs from 'node:fs'; import crypto from 'node:crypto'; import path from 'node:path';
const ROOT = new URL('.', import.meta.url).pathname;
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const files = {};
const walk = (d) => { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); const st = fs.statSync(p); if (st.isDirectory()) { if (f === 'a4b_npz' || f === 'node_modules' || f === '__pycache__') continue; walk(p); } else if (f !== 'MANIFEST.json') files[path.relative(ROOT, p)] = { sha256: sha(p), bytes: st.size }; } };
walk(ROOT);
const EXT = ['/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json',
  '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/certs_Bprime.json',
  '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/moduli_Bprime.json',
  '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/rows_exact_Bprime.json',
  '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/cones_extra_Bprime.json',
  '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/CHART_Bprime.md',
  ...fs.readdirSync('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius').filter((f) => /^(bootstrap_.*|radius_face_1_125|hess_bounds_.*|hess_signed_.*)\.json$/.test(f)).map((f) => '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a2-radius/' + f),
  ...fs.readdirSync('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact').filter((f) => /^cert_(bb|slot)_rho0\.0(05|08|1)_L[45](_TAMPERSLOT)?\.npz$/.test(f)).map((f) => '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/' + f)];
const inputs = {}; for (const p of EXT) inputs[p] = { sha256: sha(p), bytes: fs.statSync(p).size };
fs.writeFileSync(path.join(ROOT, 'MANIFEST.json'), JSON.stringify({ label: 'a3-independent-checker', created: new Date().toISOString(), files, external_inputs: inputs }, null, 1));
console.log('manifest', Object.keys(files).length, 'files,', Object.keys(inputs).length, 'inputs');
