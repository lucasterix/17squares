//! s33check: foreign checker (Rust + num-bigint + own dyadic interval and K arithmetic) for the LOCAL-E1
//! chart-B' bootstrap certificates of a2 (p2-s33-checker, plan item S3.3).
//!
//! Subcommands:
//!   selftest                       E1, rows, exact comparison with a1b, classes, arithmetic and enclosure checks
//!   hess <rn> <rd> [a2_bounds] [a2_signed]   own Hessian box enclosures at r = rn/rd, comparison with a2
//!   hessval <rn> <rd> <a2_bounds> [--tamper row va vb num den]   validate a2 bounds (refute too-small ones)
//!   replay <cert.json> [options]   exact replay with own everything but the multipliers
//!   configs <genuine_configs.json> interval feasibility of explicit configurations (rule-5 controls)

mod cert;
mod chart;
mod classes;
mod dy;
mod e1;
mod kf;

use chart::{hess_box, parse_row, row_exact, var_name, var_of_name, NV};
use dy::Iv;
use num_bigint::BigInt;
use num_traits::{Signed, Zero};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::time::Instant;

pub const E1_PATH: &str = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json";
pub const ROWS_EXACT: &str = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime/rows_exact_Bprime.json";
pub const OUT_DIR: &str = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s33-checker/out";

pub fn sha256_hex(b: &[u8]) -> String {
    let mut h = Sha256::new();
    h.update(b);
    h.finalize().iter().map(|x| format!("{:02x}", x)).collect()
}

pub struct Checks {
    pub n: usize,
    pub fail: usize,
    pub fails: Vec<String>,
    pub quiet: bool,
}
impl Checks {
    pub fn new() -> Checks {
        Checks { n: 0, fail: 0, fails: Vec::new(), quiet: false }
    }
    pub fn check(&mut self, name: &str, ok: bool, info: &str) -> bool {
        self.n += 1;
        if !ok {
            self.fail += 1;
            let s = format!("{} {}", name, info);
            if self.fails.len() < 60 {
                println!("FAIL {}", s);
            }
            self.fails.push(s);
        } else if !self.quiet && !info.is_empty() {
            println!("ok   {} [{}]", name, info);
        }
        ok
    }
}

fn rat_str(r: &(BigInt, BigInt)) -> String {
    format!("{}/{}", r.0, r.1)
}

fn write_json(name: &str, v: &Value) {
    let p = format!("{}/{}", OUT_DIR, name);
    let s = serde_json::to_string_pretty(v).unwrap();
    std::fs::write(&p, s.as_bytes()).expect("write out json");
    println!("wrote {} sha256 {}", p, sha256_hex(s.as_bytes()));
}

fn load_all(ck: &mut Checks) -> (e1::E1, classes::Chart) {
    let e1p = std::env::var("S33_E1_PATH").unwrap_or_else(|_| E1_PATH.to_string());
    if e1p != E1_PATH { println!("NOTE: e1 data overridden by S33_E1_PATH={}", e1p); }
    let e = e1::load(&e1p, ck);
    let ch = classes::Chart::build(&e, &["shelf:6:2", "shelf:6:3"]);
    // Hypotheses of the bootstrap theorem checked in EVERY mode (added in attempt 2 after the negative control
    // NEG_R01_e1_tamper was wrongly accepted): (a) every chart row vanishes exactly at the base point z = 0 (in K);
    // (b) the E1 data file has the SHA-256 pinned in phase1/shared/e1_exact.json.sha256.
    let nrow = ch.rows.len();
    let nz = ch.rows.values().filter(|r| r.value.is_zero()).count();
    ck.check("[pre] every chart row vanishes exactly at the base point (E1)", nz == nrow, &format!("{}/{}", nz, nrow));
    let pinned = std::fs::read_to_string(format!("{}.sha256", E1_PATH)).unwrap_or_default();
    let pin = pinned.split_whitespace().next().unwrap_or("").to_string();
    ck.check("[pre] E1 data SHA-256 equals the pinned e1_exact.json.sha256", !pin.is_empty() && pin == e.sha256, &e.sha256);
    (e, ch)
}

// --------------------------------------------------------------------------------------------------------------
fn cmd_selftest() -> i32 {
    let t0 = Instant::now();
    let mut ck = Checks::new();
    let (e, ch) = load_all(&mut ck);
    println!("E1 loaded, t0 width 2^-{}  [{:.1}s]", dy::PREC + 16, t0.elapsed().as_secs_f64());
    // distinct rows of the 128 branches
    let mut ids: BTreeSet<String> = BTreeSet::new();
    for b in &ch.branches {
        for id in b {
            ids.insert(id.clone());
        }
    }
    ck.check("128 raw branches of 47 rows each", ch.branches.len() == 128 && ch.branches.iter().all(|b| b.len() == 47), "");
    ck.check("63 distinct rows over all raw branches", ids.len() == 63, &format!("{}", ids.len()));
    let mut nzero = 0;
    for id in &ids {
        if ch.rows[id].value.is_zero() {
            nzero += 1;
        }
    }
    ck.check("every row vanishes EXACTLY at E1 (in K)", nzero == 63, &format!("{}/63", nzero));
    // the refuted vertex shelf rows also vanish (they were tight at E1)
    ck.check("control rows shelf:6:2, shelf:6:3 vanish at E1", ch.rows["shelf:6:2"].value.is_zero() && ch.rows["shelf:6:3"].value.is_zero(), "");
    // L-rows: 13 per branch
    let nl: Vec<usize> = ch.branches.iter().map(|b| b.iter().filter(|id| ch.rows[*id].al == 1).count()).collect();
    ck.check("every branch has 13 rows of type x<=L / y<=L", nl.iter().all(|&x| x == 13), "");
    // exact comparison with a1b's export
    let rxp = std::env::var("S33_ROWS_EXACT").unwrap_or_else(|_| ROWS_EXACT.to_string());
    if rxp != ROWS_EXACT { println!("NOTE: a1b rows overridden by S33_ROWS_EXACT={}", rxp); }
    let raw = std::fs::read(&rxp).expect("rows_exact");
    let rx: Value = serde_json::from_slice(&raw).unwrap();
    let rows = rx["rows"].as_object().unwrap();
    ck.check("a1b export has the same 63 row ids", rows.len() == 63 && ids.iter().all(|id| rows.contains_key(id)), "");
    let (mut ng, mut nh, mut nhe) = (0, 0, 0);
    for id in &ids {
        let mine = &ch.rows[id];
        let r = &rows[id];
        // gradient
        let mut theirs: BTreeMap<usize, kf::KE> = BTreeMap::new();
        for (k, v) in r["grad"].as_object().unwrap() {
            let s: Vec<String> = v.as_array().unwrap().iter().map(|x| x.as_str().unwrap().to_string()).collect();
            theirs.insert(var_of_name(k), kf::KE::from_strs(&s));
        }
        let mut okg = r["dL"].as_i64().unwrap() == mine.al;
        let keys: BTreeSet<usize> = theirs.keys().chain(mine.grad.keys()).cloned().collect();
        for k in keys {
            let a = mine.grad.get(&k).cloned().unwrap_or_else(kf::KE::zero);
            let b = theirs.get(&k).cloned().unwrap_or_else(kf::KE::zero);
            if !a.eq(&b) {
                okg = false;
            }
        }
        if okg {
            ng += 1;
        }
        // Hessian
        let mut th: BTreeMap<(usize, usize), kf::KE> = BTreeMap::new();
        for (k, v) in r["hess"].as_object().unwrap() {
            let mut it = k.split('|');
            let a = var_of_name(it.next().unwrap());
            let b = var_of_name(it.next().unwrap());
            let s: Vec<String> = v.as_array().unwrap().iter().map(|x| x.as_str().unwrap().to_string()).collect();
            let key = if a <= b { (a, b) } else { (b, a) };
            th.insert(key, kf::KE::from_strs(&s));
        }
        let mut okh = true;
        let keys: BTreeSet<(usize, usize)> = th.keys().chain(mine.hess.keys()).cloned().collect();
        for k in keys {
            let a = mine.hess.get(&k).cloned().unwrap_or_else(kf::KE::zero);
            let b = th.get(&k).cloned().unwrap_or_else(kf::KE::zero);
            if !a.eq(&b) {
                okh = false;
            } else if !a.is_zero() {
                nhe += 1;
            }
        }
        if okh {
            nh += 1;
        }
    }
    ck.check("own exact gradients (and dL flags) equal a1b's export in K", ng == 63, &format!("{}/63 rows", ng));
    ck.check("own exact Hessians at E1 equal a1b's export in K", nh == 63, &format!("{}/63 rows, {} nonzero entries", nh, nhe));
    ck.check("263 nonzero exact Hessian entries at E1", nhe == 263, &format!("{}", nhe));
    // classes
    let sizes: Vec<usize> = ch.classes.iter().map(|c| c.len()).collect();
    ck.check("32 first-order classes (exact gradient multisets) of 4 raw branches each", ch.classes.len() == 32 && sizes.iter().all(|&s| s == 4), &format!("{} classes", ch.classes.len()));
    // second order: all 128 distinct
    let mut so: BTreeSet<Vec<String>> = BTreeSet::new();
    for b in &ch.branches {
        let mut key: Vec<String> = b
            .iter()
            .map(|id| {
                let r = &ch.rows[id];
                let mut s = classes::signature(r);
                for ((a, bb), v) in &r.hess {
                    if !v.is_zero() {
                        s.push_str(&format!("H{}_{}:{};", a, bb, v.key()));
                    }
                }
                s
            })
            .collect();
        key.sort();
        so.insert(key);
    }
    ck.check("128 raw branches distinct at second order (exact Hessians)", so.len() == 128, &format!("{}", so.len()));
    // within each class the members differ only in the (11,12) and (11,16) options
    let mu = chart::multi();
    let mut okc = true;
    for c in &ch.classes {
        let b0: BTreeSet<&String> = ch.branches[c[0]].iter().collect();
        for &bi in c {
            let bs: BTreeSet<&String> = ch.branches[bi].iter().collect();
            for id in b0.symmetric_difference(&bs) {
                let in1112 = mu[3].1.iter().chain(mu[4].1.iter()).any(|o| o.iter().any(|x| x == *id));
                if !in1112 {
                    okc = false;
                }
            }
        }
    }
    ck.check("class members differ only in the (11,12)/(11,16) line choice", okc, "");
    // arithmetic self-tests
    {
        let (s, c) = dy::sin_cos(&Iv::from_ratio_i64(1, 100));
        let sf = (0.01f64).sin();
        let cf = (0.01f64).cos();
        ck.check("sin(1/100) enclosure contains the f64 value", s.lo_f64() <= sf + 1e-16 && s.hi_f64() >= sf - 1e-16 && s.width_f64() < 1e-60, &format!("width {:.1e}", s.width_f64()));
        ck.check("cos(1/100) enclosure contains the f64 value", c.lo_f64() <= cf + 1e-16 && c.hi_f64() >= cf - 1e-16, "");
        let one = s.square().add(&c.square());
        ck.check("sin^2+cos^2 enclosure contains 1", one.lo <= Iv::from_i64(1).lo && one.hi >= Iv::from_i64(1).hi, "");
        // negative control: a deliberately wrong claim is not certified
        let third = Iv::from_ratio_i64(1, 3);
        let three = third.mul(&Iv::from_i64(3));
        ck.check("[1/3]*3 contains 1 and is not certified > 1", three.contains_zero() == false && three.lo <= Iv::from_i64(1).lo && !(three.lo > Iv::from_i64(1).lo), "");
        let tf: f64 = 0.46838145952353194203705134828297513607;
        ck.check("t0 enclosure contains t0_float", e.t0.lo_f64() <= tf + 1e-16 && e.t0.hi_f64() >= tf - 1e-16, &format!("t0 ~ {:.17}", e.t0.mid_f64()));
        ck.check("U enclosure", (e.ui.mid_f64() - 4.675530093604551).abs() < 1e-14, &format!("U ~ {:.16}", e.ui.mid_f64()));
    }
    // enclosure soundness test: Hessian entries at sampled points of the box (rigorous point values) must lie in
    // the box enclosures; and FLOAT finite-difference check of the closed forms
    {
        let r = Iv::from_ratio_i64(17, 1000);
        let mut rng: u64 = 0x9e3779b97f4a7c15;
        let mut next = || {
            rng ^= rng << 13;
            rng ^= rng >> 7;
            rng ^= rng << 17;
            (rng % 2001) as i64 - 1000 // in [-1000, 1000]
        };
        let mut nsamp = 0;
        let mut nout = 0;
        let mut fd_max: f64 = 0.0;
        let mut ids_all: Vec<String> = ids.iter().cloned().collect();
        ids_all.push("shelf:6:2".into());
        for id in &ids_all {
            let row = parse_row(id);
            let enc = hess_box(&row, &e, &r);
            let sv = chart::slot_vars(&row);
            for _ in 0..12 {
                // random point in the box (rationals k/1000 * 17/1000), include corners
                let dzl: Vec<Iv> = (0..6).map(|_| Iv::from_ratio_i64(17 * next(), 1_000_000)).collect();
                let pv = chart::hess_at(&row, &e, &dzl);
                for ((a, b, encv, _), (a2, b2, v)) in enc.iter().zip(pv.iter()) {
                    assert_eq!((a, b), (a2, b2));
                    nsamp += 1;
                    if v.lo < encv.lo || v.hi > encv.hi {
                        nout += 1;
                    }
                }
                // FLOAT finite differences at the same point
                let mut z = vec![0.0f64; NV];
                for (s, &gv) in sv.iter().enumerate() {
                    if s < dzl.len() {
                        z[gv] = dzl[s].mid_f64();
                    }
                }
                let h = 1e-4;
                for ((a, b, v), _) in pv.iter().map(|x| (x.clone(), 0)) {
                    let f = |da: f64, db: f64| {
                        let mut zz = z.clone();
                        zz[a] += da;
                        zz[b] += db;
                        chart::row_value_f64(&row, &e, &zz)
                    };
                    let fd = (f(h, h) - f(h, -h) - f(-h, h) + f(-h, -h)) / (4.0 * h * h);
                    let d = (fd - v.mid_f64()).abs();
                    if d > fd_max {
                        fd_max = d;
                    }
                }
            }
        }
        ck.check("sampled Hessian values (rigorous point enclosures) lie inside the box enclosures (r = 17/1000)", nout == 0, &format!("{} samples, {} outside", nsamp, nout));
        println!("FLOAT finite-difference check of the closed-form Hessians: max |FD - closed form| = {:.2e} over {} entries", fd_max, nsamp);
        ck.check("FLOAT: finite differences agree with the closed forms (< 1e-6)", fd_max < 1e-6, &format!("{:.2e}", fd_max));
    }
    println!("selftest: {} checks, {} failures  [{:.1}s]", ck.n, ck.fail, t0.elapsed().as_secs_f64());
    write_json(
        if std::env::var("S33_E1_PATH").is_ok() || std::env::var("S33_ROWS_EXACT").is_ok() { "selftest_OVERRIDE.json" } else { "selftest.json" },
        &json!({"checks": ck.n, "failures": ck.fail, "fails": ck.fails, "e1_sha256": e.sha256,
                "rows_exact_sha256": sha256_hex(&raw), "t0_mid": e.t0.mid_f64(), "U_mid": e.ui.mid_f64()}),
    );
    if ck.fail == 0 { 0 } else { 1 }
}

// --------------------------------------------------------------------------------------------------------------
/// rigorous LOWER bounds of sup h and sup |h| over the box, by evaluating h at the extreme corner selected by the
/// sign pattern of the centre derivatives (rigorous point evaluation)
fn sup_lower(row: &chart::Row, e: &e1::E1, r: &Iv) -> Vec<(usize, usize, Iv, Iv)> {
    // centre derivative signs from a FLOAT finite difference of the rigorous point evaluation (only selects a
    // corner; the value at the corner is then enclosed rigorously)
    let ns = chart::slot_vars(row).len();
    let zero: Vec<Iv> = vec![Iv::zero(); 6];
    let base = chart::hess_at(row, e, &zero);
    let mut grads: Vec<Vec<f64>> = vec![vec![0.0; ns]; base.len()];
    let hh = Iv::from_ratio_i64(1, 1_000_000);
    for s in 0..ns {
        let mut dz = zero.clone();
        dz[s] = hh.clone();
        let p = chart::hess_at(row, e, &dz);
        for (ei, (_, _, v)) in p.iter().enumerate() {
            grads[ei][s] = v.mid_f64() - base[ei].2.mid_f64();
        }
    }
    let mut out = Vec::new();
    for (ei, (a, b, _)) in base.iter().enumerate() {
        let mut vals = Vec::new();
        for dir in [1i64, -1] {
            let dz: Vec<Iv> = (0..6)
                .map(|s| {
                    if s < ns {
                        let g = grads[ei][s] * dir as f64;
                        if g > 0.0 { r.clone() } else if g < 0.0 { r.neg() } else { Iv::zero() }
                    } else {
                        Iv::zero()
                    }
                })
                .collect();
            let p = chart::hess_at(row, e, &dz);
            vals.push(p[ei].2.clone());
        }
        out.push((*a, *b, vals[0].clone(), vals[1].clone())); // value at argmax-corner, at argmin-corner
    }
    out
}

fn cmd_hess(args: &[String]) -> i32 {
    let t0 = Instant::now();
    let mut ck = Checks::new();
    ck.quiet = true;
    let (e, ch) = load_all(&mut ck);
    let rn: i64 = args[0].parse().unwrap();
    let rd: i64 = args[1].parse().unwrap();
    let r = Iv::from_ratio_i64(rn, rd);
    let mut ids: BTreeSet<String> = BTreeSet::new();
    for b in &ch.branches {
        for id in b {
            ids.insert(id.clone());
        }
    }
    let a2b: Option<Value> = args.get(2).map(|p| serde_json::from_slice(&std::fs::read(p).unwrap()).unwrap());
    let a2s: Option<Value> = args.get(3).map(|p| serde_json::from_slice(&std::fs::read(p).unwrap()).unwrap());
    let mut rows_out = serde_json::Map::new();
    let mut kmax: f64 = 0.0;
    let mut kmax_row = String::new();
    let (mut ncmp, mut nvalid, mut nrefuted) = (0, 0, 0);
    let mut ratio_min: f64 = f64::INFINITY;
    let mut ratio_max: f64 = 0.0;
    let mut ratio_sum_k: f64 = 0.0;
    let mut a2kmax: f64 = 0.0;
    let (mut nscmp, mut nscontain) = (0, 0);
    let two48 = dy::pow2(48);
    for id in &ids {
        let row = parse_row(id);
        let enc = hess_box(&row, &e, &r);
        let lower = sup_lower(&row, &e, &r);
        let mut ents = Vec::new();
        let mut kp: f64 = 0.0;
        for (i, (a, b, v, c)) in enc.iter().enumerate() {
            let (lo48, hi48) = v.to_grid(48);
            let bd48 = if a == b {
                if hi48.is_positive() { hi48.clone() } else { BigInt::zero() }
            } else {
                let x = -lo48.clone();
                if x > hi48 { x } else { hi48.clone() }
            };
            let bdf = dy::big_to_f64_scaled(&bd48, 48);
            kp += if a == b { bdf } else { 2.0 * bdf };
            // rigorous lower bound of the sup quantity
            let (_, _, vmax, vmin) = &lower[i];
            let lowb = if a == b {
                if vmax.lo.is_positive() { vmax.lo.clone() } else { BigInt::zero() }
            } else {
                let x = -vmin.hi.clone();
                if x > vmax.lo { x } else { vmax.lo.clone() }
            };
            ents.push(json!({"a": var_name(*a), "b": var_name(*b), "lo": format!("{}/2^48", lo48), "hi": format!("{}/2^48", hi48),
                "lo_f": dy::big_to_f64_scaled(&lo48, 48), "hi_f": dy::big_to_f64_scaled(&hi48, 48), "bound": format!("{}/2^48", bd48),
                "bound_f": bdf, "sup_lower_f": dy::big_to_f64_scaled(&lowb, dy::PREC), "centre_f": c.mid_f64()}));
            // comparison with a2's one-sided bound for this entry
            if let Some(a2) = &a2b {
                let ent = a2["rows"][id]["entries"].as_array().unwrap();
                for x in ent {
                    let va = var_of_name(x[0].as_str().unwrap());
                    let vb = var_of_name(x[1].as_str().unwrap());
                    let key = if va <= vb { (va, vb) } else { (vb, va) };
                    if key == (*a, *b) {
                        ncmp += 1;
                        let (bn, bdn) = kf::parse_rat(x[2].as_str().unwrap());
                        // a2 bound >= my upper bound  <=>  bn * 2^48 >= bd48 * bdn
                        if &bn * &two48 >= &bd48 * &bdn {
                            nvalid += 1;
                        }
                        // refuted if a2 bound < my rigorous lower bound of the sup:  bn/bdn < lowb/2^PREC
                        if (&bn << dy::PREC) < &lowb * &bdn {
                            nrefuted += 1;
                        }
                        let a2f = dy::big_to_f64_scaled(&bn, 0) / dy::big_to_f64_scaled(&bdn, 0);
                        if bdf > 0.0 {
                            let q = a2f / bdf;
                            if q < ratio_min {
                                ratio_min = q;
                            }
                            if q > ratio_max {
                                ratio_max = q;
                            }
                        }
                    }
                }
            }
            if let Some(a2) = &a2s {
                for x in a2["rows"][id].as_array().unwrap() {
                    let va = var_of_name(x[0].as_str().unwrap());
                    let vb = var_of_name(x[1].as_str().unwrap());
                    let key = if va <= vb { (va, vb) } else { (vb, va) };
                    if key == (*a, *b) {
                        nscmp += 1;
                        let (ln, ld) = kf::parse_rat(x[2].as_str().unwrap());
                        let (hn, hd) = kf::parse_rat(x[3].as_str().unwrap());
                        // a2 signed enclosure contains mine: ln/ld <= lo48/2^48 and hn/hd >= hi48/2^48
                        if &ln * &two48 <= &lo48 * &ld && &hn * &two48 >= &hi48 * &hd {
                            nscontain += 1;
                        }
                    }
                }
            }
        }
        if let Some(a2) = &a2b {
            let k = a2["rows"][id]["K"].as_str().map(|s| {
                let (n, d) = kf::parse_rat(s);
                dy::big_to_f64_scaled(&n, 0) / dy::big_to_f64_scaled(&d, 0)
            });
            if let Some(k) = k {
                if k > a2kmax {
                    a2kmax = k;
                }
                if kp > 0.0 {
                    ratio_sum_k = ratio_sum_k.max(k / kp);
                }
            }
        }
        if kp > kmax {
            kmax = kp;
            kmax_row = id.clone();
        }
        rows_out.insert(id.clone(), json!({"entries": ents, "K_f": kp}));
    }
    println!("own Hessian box bounds r = {}/{}: {} rows, max K_p = {:.6} ({})  [{:.1}s]", rn, rd, ids.len(), kmax, kmax_row, t0.elapsed().as_secs_f64());
    let mut res = json!({"r": format!("{}/{}", rn, rd), "rows": rows_out, "max_K": kmax, "max_K_row": kmax_row,
        "method": "mean-value form with interval first-order AD (own dyadic intervals, 2^-320), intersected with the natural extension; outward to 2^-48"});
    if a2b.is_some() {
        ck.check(&format!("every a2 hess_bounds entry is >= my rigorous upper bound (r = {}/{})", rn, rd), nvalid == ncmp && ncmp > 0, &format!("{}/{}", nvalid, ncmp));
        ck.check("no a2 hess_bounds entry is below my rigorous lower bound of the sup", nrefuted == 0, &format!("{}", nrefuted));
        println!("a2/own entry ratio in [{:.6}, {:.6}]; a2 max K = {:.6}, own max K = {:.6}; max over rows of a2 K_p/own K_p = {:.6}", ratio_min, ratio_max, a2kmax, kmax, ratio_sum_k);
        res["cmp_a2"] = json!({"entries": ncmp, "a2_ge_own": nvalid, "a2_refuted": nrefuted, "ratio_min": ratio_min, "ratio_max": ratio_max, "a2_max_K": a2kmax, "max_row_Kratio": ratio_sum_k});
    }
    if a2s.is_some() {
        println!("a2 signed enclosures containing mine: {}/{}", nscontain, nscmp);
        res["cmp_a2_signed"] = json!({"entries": nscmp, "a2_contains_own": nscontain});
    }
    res["checks"] = json!(ck.n);
    res["failures"] = json!(ck.fail);
    write_json(&format!("hess_{}_{}.json", rn, rd), &res);
    if ck.fail == 0 { 0 } else { 1 }
}

/// validate an a2 hess_bounds file against own rigorous LOWER bounds of the sup (refutation); optional tamper
fn cmd_hessval(args: &[String]) -> i32 {
    let mut ck = Checks::new();
    ck.quiet = true;
    let (e, _ch) = load_all(&mut ck);
    let rn: i64 = args[0].parse().unwrap();
    let rd: i64 = args[1].parse().unwrap();
    let r = Iv::from_ratio_i64(rn, rd);
    let mut a2: Value = serde_json::from_slice(&std::fs::read(&args[2]).unwrap()).unwrap();
    let mut tampered = String::new();
    if args.len() >= 9 && args[3] == "--tamper" {
        // --tamper row va vb num den : multiply that entry by num/den
        let (row, va, vb) = (&args[4], &args[5], &args[6]);
        let (fnum, fden): (i64, i64) = (args[7].parse().unwrap(), args[8].parse().unwrap());
        let ents = a2["rows"][row.as_str()]["entries"].as_array_mut().unwrap();
        for x in ents.iter_mut() {
            if x[0].as_str().unwrap() == va && x[1].as_str().unwrap() == vb {
                let (n, d) = kf::parse_rat(x[2].as_str().unwrap());
                let nn = &n * BigInt::from(fnum);
                let dd = &d * BigInt::from(fden);
                x[2] = json!(format!("{}/{}", nn, dd));
                tampered = format!("{} {}|{} x {}/{}", row, va, vb, fnum, fden);
            }
        }
        assert!(!tampered.is_empty(), "tamper target not found");
    }
    let mut nref = 0;
    let mut ncmp = 0;
    let mut nvalid = 0;
    let mut refuted = Vec::new();
    for (id, rv) in a2["rows"].as_object().unwrap() {
        let row = parse_row(id);
        let enc = hess_box(&row, &e, &r);
        let lower = sup_lower(&row, &e, &r);
        for x in rv["entries"].as_array().unwrap() {
            let va = var_of_name(x[0].as_str().unwrap());
            let vb = var_of_name(x[1].as_str().unwrap());
            let key = if va <= vb { (va, vb) } else { (vb, va) };
            let (bn, bd) = kf::parse_rat(x[2].as_str().unwrap());
            for (i, (a, b, v, _)) in enc.iter().enumerate() {
                if (*a, *b) != key {
                    continue;
                }
                ncmp += 1;
                let up = if a == b {
                    if v.hi.is_positive() { v.hi.clone() } else { BigInt::zero() }
                } else {
                    v.mag()
                };
                if (&bn << dy::PREC) >= &up * &bd {
                    nvalid += 1;
                }
                let (_, _, vmax, vmin) = &lower[i];
                let lowb = if a == b {
                    if vmax.lo.is_positive() { vmax.lo.clone() } else { BigInt::zero() }
                } else {
                    let y = -vmin.hi.clone();
                    if y > vmax.lo { y } else { vmax.lo.clone() }
                };
                if (&bn << dy::PREC) < &lowb * &bd {
                    nref += 1;
                    refuted.push(format!("{} {}|{}", id, var_name(*a), var_name(*b)));
                }
            }
        }
    }
    println!("hessval r={}/{} {}: {} entries, {} proved valid (>= own upper bound), {} REFUTED (< own rigorous lower bound of the sup) {:?}",
        rn, rd, if tampered.is_empty() { "(file as is)".to_string() } else { format!("TAMPERED {}", tampered) }, ncmp, nvalid, nref, refuted);
    ck.check("no Hessian bound refuted", nref == 0, &format!("{}", nref));
    ck.check("every Hessian bound proved valid", nvalid == ncmp, &format!("{}/{}", nvalid, ncmp));
    if ck.fail == 0 { 0 } else { 1 }
}

// --------------------------------------------------------------------------------------------------------------
fn parse_opt_rat(s: &str) -> (BigInt, BigInt) {
    kf::parse_rat(s)
}

fn cmd_replay(args: &[String]) -> i32 {
    let t0 = Instant::now();
    let mut ck = Checks::new();
    ck.quiet = true;
    let (e, ch) = load_all(&mut ck);
    let path = &args[0];
    let mut opts = cert::Opts {
        delta: None,
        rcap: None,
        eps: None,
        hinf: (BigInt::from(1), BigInt::from(1)),
        widen: (BigInt::zero(), BigInt::from(1)),
        drop: vec![],
        replace: vec![],
        classes: None,
        tamper_lam: false,
        tamper_rowlist: false,
        force_method: None,
    };
    let mut tag = path.rsplit('/').next().unwrap().trim_end_matches(".json").to_string();
    let mut extra_tag = String::new();
    let mut i = 1;
    while i < args.len() {
        let a = args[i].as_str();
        let v = args.get(i + 1).cloned().unwrap_or_default();
        match a {
            "--delta" => { opts.delta = Some(parse_opt_rat(&v)); extra_tag += &format!("_delta{}", v.replace('/', "_")); i += 2; }
            "--rcap" => { opts.rcap = Some(parse_opt_rat(&v)); extra_tag += &format!("_rcap{}", v.replace('/', "_")); i += 2; }
            "--eps" => { opts.eps = Some(parse_opt_rat(&v)); extra_tag += &format!("_eps{}", v.replace('/', "_")); i += 2; }
            "--hinf" => { opts.hinf = parse_opt_rat(&v); extra_tag += &format!("_hinf{}", v.replace('/', "_")); i += 2; }
            "--widen" => { opts.widen = parse_opt_rat(&v); extra_tag += &format!("_widen{}", v.replace('/', "_")); i += 2; }
            "--drop" => { opts.drop.push(v.clone()); extra_tag += &format!("_DROP_{}", v.replace(':', "_").replace("<=", "le").replace(">=", "ge")); i += 2; }
            "--replace" => { let mut it = v.split('='); let f = it.next().unwrap().to_string(); let t = it.next().unwrap().to_string(); extra_tag += &format!("_REPL_{}_{}", f.replace(':', "_"), t.replace(':', "_")); opts.replace.push((f, t)); i += 2; }
            "--classes" => { opts.classes = Some(v.split(',').map(|x| x.parse().unwrap()).collect()); extra_tag += &format!("_cl{}", v.replace(',', "-")); i += 2; }
            "--tamper-lam" => { opts.tamper_lam = true; extra_tag += "_TAMPERLAM"; i += 1; }
            "--tamper-rowlist" => { opts.tamper_rowlist = true; extra_tag += "_TAMPERROWLIST"; i += 1; }
            "--tag" => { tag = v.clone(); i += 2; }
            _ => panic!("unknown option {}", a),
        }
    }
    let tag = format!("{}{}", tag, extra_tag);
    let raw = std::fs::read(path).expect("read certificate");
    let j: Value = serde_json::from_slice(&raw).expect("parse certificate");
    let mut meta = cert::parse_meta(&j, &raw);
    println!("certificate {} sha256 {} eps {} delta {} r_cap {} method {}  [{:.1}s load]", path, meta.sha256, rat_str(&meta.eps), rat_str(&meta.delta), rat_str(&meta.rcap),
        if meta.two_sided { "two-sided" } else { "one-sided" }, t0.elapsed().as_secs_f64());
    if let Some(d) = &opts.delta { meta.delta = d.clone(); }
    if let Some(r) = &opts.rcap { meta.rcap = r.clone(); }
    if let Some(x) = &opts.eps { meta.eps = x.clone(); }
    ck.check("0 < delta_max <= r_cap <= 17/1000 (Hessian box contains every segment [0,z])",
        meta.delta.0.is_positive() && cert::rat_le(&meta.delta, &meta.rcap) && cert::rat_le(&meta.rcap, &(BigInt::from(17), BigInt::from(1000))), "");
    ck.check("eps >= 0", !meta.eps.0.is_negative(), "");
    ck.check("scaling of the certificate: lam 2^-64", j["scaling"]["lam"].as_u64() == Some(64), "");
    let r = cert::iv_of_rat(&meta.rcap);
    let mut hc = cert::HessCache { r, m: HashMap::new() };
    let mut stats = BTreeMap::new();
    let runs = cert::build(&j, &ch, &e, &opts, &mut ck, &meta, &mut hc, &mut stats);
    println!("built {} classes with own rows/E_k/s_L/Hessian bounds  [{:.1}s]; stats {:?}", runs.len(), t0.elapsed().as_secs_f64(), stats);
    drop(j);
    let mut results = Vec::new();
    let mut nsucc = 0;
    let mut worst = (0usize, -1.0f64, String::new());
    for cr in &runs {
        let tc = Instant::now();
        let ro = if meta.two_sided { cert::replay_two(cr, &meta.eps, &meta.delta, 3000) } else { cert::replay_one(cr, &meta.eps, &meta.delta, 3000) };
        if ro.success {
            nsucc += 1;
        }
        if ro.max_beta > worst.1 {
            worst = (cr.index, ro.max_beta, var_name(ro.argmax));
        }
        println!("class {:2}: {} max beta {:.6e} ({}) sweeps {} lam {}  [{:.1}s]", cr.index, if ro.success { "OK  " } else { "FAIL" }, ro.max_beta, var_name(ro.argmax), ro.sweeps, ro.nlam, tc.elapsed().as_secs_f64());
        results.push(json!({"class": cr.index, "success": ro.success, "max_beta": ro.max_beta, "argmax": var_name(ro.argmax), "sweeps": ro.sweeps, "nlam": ro.nlam,
            "final_B_2^-40": ro.final_b.iter().map(|x| x.to_string()).collect::<Vec<_>>()}));
    }
    let all = nsucc == runs.len() && !runs.is_empty();
    println!("replay {}: {}/{} classes succeed; worst class {} max beta {:.6e} ({}); {} checks {} failures  [{:.1}s]",
        tag, nsucc, runs.len(), worst.0, worst.1, worst.2, ck.n, ck.fail, t0.elapsed().as_secs_f64());
    write_json(
        &format!("replay_{}.json", tag),
        &json!({"certificate": path, "sha256": meta.sha256, "eps": rat_str(&meta.eps), "delta": rat_str(&meta.delta), "rcap": rat_str(&meta.rcap),
            "method": if meta.two_sided { "two-sided" } else { "one-sided" }, "hinf": rat_str(&opts.hinf), "widen": rat_str(&opts.widen),
            "drop": opts.drop, "replace": opts.replace.iter().map(|(a, b)| format!("{}={}", a, b)).collect::<Vec<_>>(), "tamper_lam": opts.tamper_lam, "tamper_rowlist": opts.tamper_rowlist,
            "n_classes": runs.len(), "n_success": nsucc, "worst": {"class": worst.0, "max_beta": worst.1, "argmax": worst.2},
            "checks": ck.n, "failures": ck.fail, "fails": ck.fails, "stats": stats, "results": results,
            "time_s": t0.elapsed().as_secs_f64()}),
    );
    if ck.fail == 0 && all { 0 } else { 1 }
}

// --------------------------------------------------------------------------------------------------------------
fn cmd_configs(args: &[String]) -> i32 {
    let t0 = Instant::now();
    let mut ck = Checks::new();
    let (e, ch) = load_all(&mut ck);
    let raw = std::fs::read(&args[0]).unwrap();
    let j: Value = serde_json::from_slice(&raw).unwrap();
    let mut out = Vec::new();
    for c in j["configs"].as_array().unwrap() {
        let name = c["name"].as_str().unwrap().to_string();
        let dl = kf::parse_rat(c["dL"].as_str().unwrap());
        let dli = Iv::from_ratio(&dl.0, &dl.1);
        let mut z = vec![Iv::zero(); NV];
        let mut zr: Vec<(BigInt, BigInt)> = vec![(BigInt::zero(), BigInt::from(1)); NV];
        if let Some(zz) = c.get("z").and_then(|x| x.as_object()) {
            for (k, v) in zz {
                let q = kf::parse_rat(v.as_str().unwrap());
                z[var_of_name(k)] = Iv::from_ratio(&q.0, &q.1);
                zr[var_of_name(k)] = q;
            }
        }
        // exact |z|_inf
        let mut zinf = (BigInt::zero(), BigInt::from(1));
        for q in &zr {
            let a = (q.0.abs(), q.1.clone());
            if &a.0 * &zinf.1 > &zinf.0 * &a.1 {
                zinf = a;
            }
        }
        let zinf_f = dy::big_to_f64_scaled(&zinf.0, 0) / dy::big_to_f64_scaled(&zinf.1, 0);
        let dl_f = dy::big_to_f64_scaled(&dl.0, 0) / dy::big_to_f64_scaled(&dl.1, 0);
        let relax: Vec<String> = c.get("relax").and_then(|x| x.as_array()).map(|a| a.iter().map(|x| x.as_str().unwrap().to_string()).collect()).unwrap_or_default();
        let expect_feasible = c.get("expect_feasible").and_then(|x| x.as_bool()).unwrap_or(true);
        // row values
        let mut vals: HashMap<String, Iv> = HashMap::new();
        for b in &ch.branches {
            for id in b {
                if !vals.contains_key(id) {
                    vals.insert(id.clone(), chart::row_value_at(&parse_row(id), &e, &z, &dli));
                }
            }
        }
        let branch_ok = |b: &Vec<String>| -> (bool, bool, f64) {
            // (certified feasible, certified infeasible, min lower bound)
            let mut feas = true;
            let mut inf = false;
            let mut mn = f64::INFINITY;
            for id in b {
                if relax.contains(id) {
                    continue;
                }
                let v = &vals[id];
                if v.lo.is_negative() {
                    feas = false;
                }
                if v.hi.is_negative() {
                    inf = true;
                }
                mn = mn.min(v.lo_f64());
            }
            (feas, inf, mn)
        };
        let mut nfeas = 0;
        let mut ninf = 0;
        let mut feas_branches = Vec::new();
        let mut minlo = f64::NEG_INFINITY;
        for (bi, b) in ch.branches.iter().enumerate() {
            let (f, inf, mn) = branch_ok(b);
            if f {
                nfeas += 1;
                feas_branches.push(bi);
                minlo = minlo.max(mn);
            }
            if inf {
                ninf += 1;
            }
        }
        let listed: Option<usize> = c.get("branch_rows").map(|br| {
            let v: Vec<String> = br.as_array().unwrap().iter().map(|x| x.as_str().unwrap().to_string()).collect();
            ch.branch_index(&v).expect("listed branch")
        });
        let kind = c["kind"].as_str().unwrap_or("");
        let ok = if !expect_feasible {
            ck.check(&format!("{}: certified infeasible in all 128 branches", name), ninf == 128, &format!("{} infeasible", ninf))
        } else if let Some(lb) = listed {
            ck.check(&format!("{}: certified feasible in its listed branch", name), feas_branches.contains(&lb), &format!("{} branches feasible", nfeas))
        } else {
            ck.check(&format!("{}: certified feasible in at least one branch{}", name, if relax.is_empty() { String::new() } else { format!(" of the relaxed chart (without {:?})", relax) }), nfeas > 0, &format!("{} branches", nfeas))
        };
        // for relaxed configurations: the dropped row is violated there (the relaxation is essential)
        if !relax.is_empty() && ok {
            let viol = relax.iter().all(|id| {
                let v = chart::row_value_at(&parse_row(id), &e, &z, &dli);
                v.hi.is_negative()
            });
            ck.check(&format!("{}: the removed row is certified violated at the configuration", name), viol, "");
            ck.check(&format!("{}: side below U (dL < 0 exactly)", name), dl.0.is_negative(), &format!("dL = {:.3e}", dl_f));
        }
        println!("{:40} {:45} |z|={:.3e} dL={:.4e} dL/|z|={:.6} feasible branches {} (classes {:?}) infeasible {}",
            name, kind, zinf_f, dl_f, if zinf_f > 0.0 { dl_f / zinf_f } else { 0.0 }, nfeas,
            feas_branches.iter().map(|&b| ch.class_of[b]).collect::<BTreeSet<_>>(), ninf);
        out.push(json!({"name": name, "kind": kind, "zinf": format!("{}/{}", zinf.0, zinf.1), "zinf_f": zinf_f, "dL_f": dl_f,
            "dL_over_z": if zinf_f > 0.0 { dl_f / zinf_f } else { 0.0 }, "relax": relax, "feasible_branches": feas_branches,
            "feasible_classes": feas_branches.iter().map(|&b| ch.class_of[b]).collect::<BTreeSet<_>>(), "n_infeasible": ninf, "certified": ok}));
    }
    println!("configs: {} checks, {} failures  [{:.1}s]", ck.n, ck.fail, t0.elapsed().as_secs_f64());
    write_json("configs.json", &json!({"source": args[0], "sha256": sha256_hex(&raw), "configs": out, "checks": ck.n, "failures": ck.fail}));
    if ck.fail == 0 { 0 } else { 1 }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() < 2 {
        eprintln!("usage: s33check selftest|hess|hessval|replay|configs ...");
        std::process::exit(2);
    }
    let rest = &args[2..];
    let code = match args[1].as_str() {
        "selftest" => cmd_selftest(),
        "hess" => cmd_hess(rest),
        "hessval" => cmd_hessval(rest),
        "replay" => cmd_replay(rest),
        "configs" => cmd_configs(rest),
        _ => {
            eprintln!("unknown command");
            2
        }
    };
    std::process::exit(code);
}

#[allow(dead_code)]
fn _unused() {
    let _ = row_exact;
}
