//! Certificate parsing (only the multipliers Lam and the class/row lists are taken from a2's files) and the
//! exact integer replays of the one-sided (manuscript Thm 10.6) and two-sided (Thm 10.7) bootstrap.

use crate::chart::{hess_box, parse_row, NV};
use crate::classes::Chart;
use crate::dy::{self, cdiv, fdiv, pow2, Iv, PREC};
use crate::e1::E1;
use crate::kf::parse_rat;
use crate::Checks;
use num_bigint::BigInt;
use num_traits::{Signed, Zero, One};
use serde_json::Value;
use std::collections::{BTreeMap, HashMap};

pub const SB: usize = 40; // beta grid 2^-40
pub const SW: usize = 48; // Hessian weight grid 2^-48
pub const SL: usize = 64; // Lam scaling 2^-64 (= error grid)

pub struct LamData {
    pub nz: Vec<(usize, BigInt)>,
    pub sl: BigInt,
    pub ek: Vec<BigInt>,
    pub elo: Vec<BigInt>,
    pub ehi: Vec<BigInt>,
}

pub struct Target {
    pub j: usize,
    pub sg: i32,
    pub lams: Vec<LamData>,
}

pub struct HEnt {
    pub a: usize,
    pub b: usize,
    pub w1: BigInt,  // one-sided weight: Hd (a==b) or 2*Ho (a<b), grid 2^-48, times inflation, rounded up
    pub wlo: BigInt, // signed enclosure, grid 2^-48 (outward), widened
    pub whi: BigInt,
}

pub struct ClassRun {
    pub index: usize,
    pub targets: Vec<Target>,
    pub hpos: Vec<Vec<HEnt>>,
}

pub struct Opts {
    pub delta: Option<(BigInt, BigInt)>,
    pub rcap: Option<(BigInt, BigInt)>,
    pub eps: Option<(BigInt, BigInt)>,
    pub hinf: (BigInt, BigInt),   // multiplies one-sided weights
    pub widen: (BigInt, BigInt),  // two-sided: [lo - w m, hi + w m], m = max(|lo|,|hi|)
    pub drop: Vec<String>,        // rows whose multiplier is set to 0 (relaxed chart)
    pub replace: Vec<(String, String)>, // row id replaced by another row (tampered chart)
    pub classes: Option<Vec<usize>>,
    pub tamper_lam: bool,         // negative control: one multiplier made negative (first list, first class)
    pub tamper_rowlist: bool,     // negative control: row list of the first class edited (shelfmid:6 -> shelf:6:2)
    pub force_method: Option<String>,
}

pub fn rat_of(s: &str) -> (BigInt, BigInt) {
    parse_rat(s)
}

/// per row id: gradient enclosures at E1 (var, lo, hi) at scale 2^-PREC
pub fn grad_ivs(ch: &Chart, e: &E1, id: &str) -> Vec<(usize, BigInt, BigInt)> {
    let r = &ch.rows[id];
    r.grad
        .iter()
        .map(|(k, v)| {
            let iv = v.eval(&e.t0);
            (*k, iv.lo, iv.hi)
        })
        .collect()
}

/// own Hessian enclosures of a row over the box of radius r (grid 2^-48, outward): (a, b, lo48, hi48)
pub fn hess48(e: &E1, id: &str, r: &Iv) -> Vec<(usize, usize, BigInt, BigInt)> {
    let row = parse_row(id);
    hess_box(&row, e, r)
        .into_iter()
        .map(|(a, b, enc, _)| {
            let (lo, hi) = enc.to_grid(SW);
            (a, b, lo, hi)
        })
        .collect()
}

pub struct HessCache {
    pub r: Iv,
    pub m: HashMap<String, Vec<(usize, usize, BigInt, BigInt)>>,
}
impl HessCache {
    pub fn get(&mut self, e: &E1, id: &str) -> Vec<(usize, usize, BigInt, BigInt)> {
        if !self.m.contains_key(id) {
            let v = hess48(e, id, &self.r);
            self.m.insert(id.to_string(), v);
        }
        self.m[id].clone()
    }
}

fn big(s: &str) -> BigInt {
    s.parse().expect("integer string")
}

pub struct ReplayOut {
    pub success: bool,
    pub max_beta: f64,
    pub argmax: usize,
    pub sweeps: usize,
    pub nlam: usize,
    pub final_b: Vec<BigInt>,
}

/// exact one-sided replay (Jacobi sweeps, beta grid 2^-40, as in the manuscript Thm 10.6)
pub fn replay_one(cr: &ClassRun, eps: &(BigInt, BigInt), delta: &(BigInt, BigInt), maxsweep: usize) -> ReplayOut {
    let (en, ed) = eps;
    let (dn, dd) = delta;
    let one_b = pow2(SB);
    let mut b: Vec<BigInt> = vec![one_b.clone(); NV];
    let c1 = BigInt::from(2) * dd * en * pow2(SW + 2 * SB);
    let c2 = BigInt::from(2) * ed * dd * pow2(SW + SB);
    let c3 = ed * dn;
    let den = BigInt::from(2) * ed * dd * pow2(SL + SW + 2 * SB);
    // targets by (j, sg)
    let mut tmap: HashMap<(usize, i32), &Target> = HashMap::new();
    for t in &cr.targets {
        tmap.insert((t.j, t.sg), t);
    }
    let mut sweeps = 0;
    for sw in 1..=maxsweep {
        sweeps = sw;
        let qp: Vec<BigInt> = cr
            .hpos
            .iter()
            .map(|ents| {
                let mut s = BigInt::zero();
                for h in ents {
                    if !h.w1.is_zero() {
                        s += &h.w1 * &b[h.a] * &b[h.b];
                    }
                }
                s
            })
            .collect();
        let mut nb = b.clone();
        for j in 0..NV {
            let mut worst: Option<BigInt> = None;
            for sg in [1i32, -1] {
                let t = tmap[&(j, sg)];
                let mut best: Option<BigInt> = None;
                for l in &t.lams {
                    let mut t2 = BigInt::zero();
                    for k in 0..NV {
                        if !l.ek[k].is_zero() {
                            t2 += &l.ek[k] * &b[k];
                        }
                    }
                    let mut t3 = BigInt::zero();
                    for (p, lam) in &l.nz {
                        t3 += lam * &qp[*p];
                    }
                    let num = &c1 * &l.sl + &c2 * &t2 + &c3 * &t3;
                    best = Some(match best {
                        None => num,
                        Some(x) => if num < x { num } else { x },
                    });
                }
                let best = best.expect("target without multipliers");
                worst = Some(match worst {
                    None => best,
                    Some(x) => if best > x { best } else { x },
                });
            }
            let ub = cdiv(&(worst.unwrap() << SB), &den);
            if ub < nb[j] {
                nb[j] = ub;
            }
        }
        if nb == b {
            break;
        }
        b = nb;
    }
    let (am, mx) = b.iter().enumerate().max_by(|x, y| x.1.cmp(y.1)).unwrap();
    ReplayOut {
        success: *mx < one_b,
        max_beta: dy::big_to_f64_scaled(mx, SB),
        argmax: am,
        sweeps,
        nlam: cr.targets.iter().map(|t| t.lams.len()).sum(),
        final_b: b.clone(),
    }
}

/// exact two-sided replay (Thm 10.7): separate bounds z_j/delta in [-BM_j, BP_j]
pub fn replay_two(cr: &ClassRun, eps: &(BigInt, BigInt), delta: &(BigInt, BigInt), maxsweep: usize) -> ReplayOut {
    let (en, ed) = eps;
    let (dn, dd) = delta;
    let one_b = pow2(SB);
    let mut bp: Vec<BigInt> = vec![one_b.clone(); NV];
    let mut bm: Vec<BigInt> = vec![one_b.clone(); NV];
    let c1 = BigInt::from(2) * dd * en * pow2(SW + 2 * SB);
    let c2 = BigInt::from(2) * ed * dd * pow2(SW + SB);
    let c3 = ed * dn;
    let den = BigInt::from(2) * ed * dd * pow2(SL + SW + 2 * SB);
    let mut tmap: HashMap<(usize, i32), &Target> = HashMap::new();
    for t in &cr.targets {
        tmap.insert((t.j, t.sg), t);
    }
    let mut sweeps = 0;
    for sw in 1..=maxsweep {
        sweeps = sw;
        let m: Vec<BigInt> = (0..NV).map(|a| if bp[a] > bm[a] { bp[a].clone() } else { bm[a].clone() }).collect();
        let qp: Vec<BigInt> = cr
            .hpos
            .iter()
            .map(|ents| {
                let mut s = BigInt::zero();
                for h in ents {
                    if h.a == h.b {
                        if h.whi.is_positive() {
                            s += &h.whi * &m[h.a] * &m[h.a];
                        }
                    } else {
                        let cs = [
                            &bp[h.a] * &bp[h.b],
                            &bm[h.a] * &bm[h.b],
                            -(&bp[h.a] * &bm[h.b]),
                            -(&bm[h.a] * &bp[h.b]),
                        ];
                        let mut mx: Option<BigInt> = None;
                        for hv in [&h.wlo, &h.whi] {
                            for c in cs.iter() {
                                let v = hv * c;
                                mx = Some(match mx {
                                    None => v,
                                    Some(x) => if v > x { v } else { x },
                                });
                            }
                        }
                        s += BigInt::from(2) * mx.unwrap();
                    }
                }
                s
            })
            .collect();
        let mut nbp = bp.clone();
        let mut nbm = bm.clone();
        for j in 0..NV {
            for sg in [1i32, -1] {
                let t = tmap[&(j, sg)];
                let mut best: Option<BigInt> = None;
                for l in &t.lams {
                    // sum_k max(EHI BP, ELO BP, -EHI BM, -ELO BM) = sum_k max(EHI BP, -ELO BM)  (BP, BM >= 0, ELO <= EHI)
                    let mut lin = BigInt::zero();
                    for k in 0..NV {
                        let a1 = &l.ehi[k] * &bp[k];
                        let a2 = -(&l.elo[k] * &bm[k]);
                        lin += if a1 > a2 { a1 } else { a2 };
                    }
                    let mut t3 = BigInt::zero();
                    for (p, lam) in &l.nz {
                        t3 += lam * &qp[*p];
                    }
                    let num = &c1 * &l.sl + &c2 * &lin + &c3 * &t3;
                    best = Some(match best {
                        None => num,
                        Some(x) => if num < x { num } else { x },
                    });
                }
                let mut ub = cdiv(&(best.unwrap() << SB), &den);
                if ub.is_negative() {
                    ub = BigInt::zero();
                }
                if sg > 0 {
                    if ub < nbp[j] {
                        nbp[j] = ub;
                    }
                } else if ub < nbm[j] {
                    nbm[j] = ub;
                }
            }
        }
        if nbp == bp && nbm == bm {
            break;
        }
        bp = nbp;
        bm = nbm;
    }
    let mut mx = BigInt::zero();
    let mut am = 0;
    for k in 0..NV {
        for v in [&bp[k], &bm[k]] {
            if *v > mx {
                mx = v.clone();
                am = k;
            }
        }
    }
    let mut fin = bp.clone();
    fin.extend(bm.iter().cloned());
    ReplayOut {
        success: mx < one_b,
        max_beta: dy::big_to_f64_scaled(&mx, SB),
        argmax: am,
        sweeps,
        nlam: cr.targets.iter().map(|t| t.lams.len()).sum(),
        final_b: fin,
    }
}

pub struct CertMeta {
    pub eps: (BigInt, BigInt),
    pub delta: (BigInt, BigInt),
    pub rcap: (BigInt, BigInt),
    pub two_sided: bool,
    pub sha256: String,
}

/// build the class runs of a certificate with OWN rows, alignment, E_k, s_L and Hessian bounds
pub fn build(
    j: &Value,
    ch: &Chart,
    e: &E1,
    opts: &Opts,
    ck: &mut Checks,
    meta: &CertMeta,
    hc: &mut HessCache,
    stats: &mut BTreeMap<String, f64>,
) -> Vec<ClassRun> {
    let classes = j["classes"].as_array().expect("classes");
    let mut covered: Vec<usize> = Vec::new();
    let mut out = Vec::new();
    let mut n_sl_mismatch = 0usize;
    let mut n_ek_above = 0usize;
    let mut n_ek_cmp = 0usize;
    let mut max_ek_ratio: f64 = 0.0;
    let mut n_align_agree = 0usize;
    let mut n_align_total = 0usize;
    let mut n_neg = 0usize;
    // gradient enclosure cache
    let mut gcache: HashMap<String, Vec<(usize, BigInt, BigInt)>> = HashMap::new();
    let scale_e = pow2(PREC); // acc scale 2^-(PREC+64) -> 2^-64
    let (hn, hd) = &opts.hinf;
    let (wn, wd) = &opts.widen;
    for cl in classes {
        let index = cl["index"].as_u64().unwrap() as usize;
        if let Some(sel) = &opts.classes {
            if !sel.contains(&index) {
                continue;
            }
        }
        let mut rep: Vec<String> = cl["rows"].as_array().unwrap().iter().map(|x| x.as_str().unwrap().to_string()).collect();
        if opts.tamper_rowlist && out.is_empty() {
            // negative control: tampered certificate row list (the refuted vertex shelf row instead of the
            // midpoint row, as if the file had been edited)
            for rr in rep.iter_mut() {
                if rr == "shelfmid:6" {
                    *rr = "shelf:6:2".to_string();
                }
            }
        }
        let m = rep.len();
        // structural: the representative is one of my raw branches
        let rb = ch.branch_index(&rep);
        ck.check(&format!("class {}: representative row set is one of the own 128 raw branches", index), rb.is_some(), "");
        let rb = match rb {
            Some(x) => x,
            None => continue,
        };
        let my_class = ch.class_of[rb];
        let my_members = ch.classes[my_class].clone();
        // a2's member row lists: as sets equal to my class members
        let a2_members: Vec<Vec<String>> = cl["member_rows"]
            .as_array()
            .unwrap()
            .iter()
            .map(|mr| mr.as_array().unwrap().iter().map(|x| x.as_str().unwrap().to_string()).collect())
            .collect();
        let mut a2_bis: Vec<usize> = a2_members.iter().filter_map(|mr| ch.branch_index(mr)).collect();
        a2_bis.sort();
        let mut mine_sorted = my_members.clone();
        mine_sorted.sort();
        ck.check(
            &format!("class {}: a2's member branches equal my exact-gradient class (as row sets)", index),
            a2_bis == mine_sorted,
            &format!("a2 {:?} own {:?}", a2_bis, mine_sorted),
        );
        covered.extend(my_members.iter().cloned());
        // own alignment of every member to the representative
        let mut aligned: Vec<Vec<String>> = Vec::new();
        for &mb in &my_members {
            let al = ch.align(&rep, &ch.branches[mb]);
            ck.check(&format!("class {}: member {} aligns to the representative by exact gradient", index, mb), al.is_some(), "");
            if let Some(al) = al {
                // compare with a2's alignment for this member (if present)
                if let Some(a2al) = a2_members.iter().find(|mr| ch.branch_index(mr) == Some(mb)) {
                    n_align_total += 1;
                    if *a2al == al {
                        n_align_agree += 1;
                    }
                }
                aligned.push(al);
            }
        }
        // tampered chart: replace a row id everywhere (rep and members)
        for (from, to) in &opts.replace {
            for rr in rep.iter_mut() {
                if rr == from {
                    *rr = to.clone();
                }
            }
            for al in aligned.iter_mut() {
                for rr in al.iter_mut() {
                    if rr == from {
                        *rr = to.clone();
                    }
                }
            }
        }
        // dropped rows: positions whose multiplier is zeroed
        let drop_pos: Vec<usize> = (0..m).filter(|&p| opts.drop.iter().any(|d| *d == rep[p])).collect();
        if !opts.drop.is_empty() {
            ck.check(&format!("class {}: dropped row present", index), !drop_pos.is_empty(), "");
        }
        // aL per position (own), consistent over members
        let al_pos: Vec<i64> = (0..m).map(|p| ch.rows.get(&rep[p]).map(|r| r.al).unwrap_or_else(|| crate::chart::row_exact(&parse_row(&rep[p]), e).al)).collect();
        for al in &aligned {
            for p in 0..m {
                let a = ch.rows.get(&al[p]).map(|r| r.al).unwrap_or(0);
                if a != al_pos[p] {
                    ck.check(&format!("class {}: aL consistent at position {}", index, p), false, "");
                }
            }
        }
        // gradient enclosures of the aligned member rows
        for al in &aligned {
            for id in al {
                if !gcache.contains_key(id) {
                    let v = if ch.rows.contains_key(id) {
                        grad_ivs(ch, e, id)
                    } else {
                        let r = crate::chart::row_exact(&parse_row(id), e);
                        r.grad.iter().map(|(k, v)| { let iv = v.eval(&e.t0); (*k, iv.lo, iv.hi) }).collect()
                    };
                    gcache.insert(id.clone(), v);
                }
            }
        }
        // Hessian bounds per position: min/max over members of own enclosures
        let mut hpos: Vec<Vec<HEnt>> = Vec::new();
        for p in 0..m {
            let mut ent: BTreeMap<(usize, usize), (BigInt, BigInt)> = BTreeMap::new();
            for al in &aligned {
                for (a, b, lo, hi) in hc.get(e, &al[p]) {
                    let en = ent.entry((a, b)).or_insert((lo.clone(), hi.clone()));
                    if lo < en.0 {
                        en.0 = lo.clone();
                    }
                    if hi > en.1 {
                        en.1 = hi.clone();
                    }
                }
            }
            let mut v = Vec::new();
            for ((a, b), (lo, hi)) in ent {
                // one-sided bound: Hd = max(hi, 0) on the diagonal, Ho = max(|lo|, |hi|) off it
                let bd = if a == b {
                    if hi.is_positive() { hi.clone() } else { BigInt::zero() }
                } else {
                    let x = -lo.clone();
                    if x > hi { x } else { hi.clone() }
                };
                let mult = if a == b { BigInt::one() } else { BigInt::from(2) };
                let w1 = cdiv(&(&bd * &mult * hn), hd);
                // two-sided: widen
                let mag = { let x = lo.abs(); let y = hi.abs(); if x > y { x } else { y } };
                let wv = cdiv(&(&mag * wn), wd);
                v.push(HEnt { a, b, w1, wlo: &lo - &wv, whi: &hi + &wv });
            }
            hpos.push(v);
        }
        // targets
        let mut targets = Vec::new();
        let certs = cl["certs"].as_array().unwrap();
        for (ti, t) in certs.iter().enumerate() {
            let jj = t["j"].as_u64().unwrap() as usize;
            let sg = t["sg"].as_i64().unwrap() as i32;
            let mut lams = Vec::new();
            for (li, l) in t["lams"].as_array().unwrap().iter().enumerate() {
                let mut lamv: Vec<BigInt> = vec![BigInt::zero(); m];
                for (ps, v) in l["Lam"].as_object().unwrap() {
                    let p: usize = ps.parse().unwrap();
                    assert!(p < m, "multiplier position out of range");
                    let x = big(v.as_str().unwrap());
                    if x.is_negative() {
                        n_neg += 1;
                    }
                    lamv[p] = x;
                }
                if opts.tamper_lam && ti == 0 && li == 0 && out.is_empty() {
                    // negative control: tampered multiplier (the largest one of the first list of the first class
                    // made negative; any certificate with a negative multiplier must be rejected)
                    let (pmax, _) = lamv.iter().enumerate().max_by(|a, b| a.1.cmp(b.1)).unwrap();
                    lamv[pmax] = -lamv[pmax].clone();
                    if lamv[pmax].is_negative() {
                        n_neg += 1;
                    }
                }
                for &p in &drop_pos {
                    lamv[p] = BigInt::zero();
                }
                let nz: Vec<(usize, BigInt)> = lamv.iter().enumerate().filter(|(_, x)| !x.is_zero()).map(|(p, x)| (p, x.clone())).collect();
                let mut sl = BigInt::zero();
                for (p, x) in &nz {
                    if al_pos[*p] == 1 {
                        sl += x;
                    }
                }
                if let Some(fsl) = l.get("sL") {
                    if opts.drop.is_empty() && !opts.tamper_lam && big(fsl.as_str().unwrap()) != sl {
                        n_sl_mismatch += 1;
                    }
                }
                // own E_k per member, then class bound
                let mut ek = vec![BigInt::zero(); NV];
                let mut elo: Vec<Option<BigInt>> = vec![None; NV];
                let mut ehi: Vec<Option<BigInt>> = vec![None; NV];
                for al in &aligned {
                    let mut acc_lo = vec![BigInt::zero(); NV];
                    let mut acc_hi = vec![BigInt::zero(); NV];
                    for (p, lam) in &nz {
                        for (k, glo, ghi) in &gcache[&al[*p]] {
                            acc_lo[*k] += lam * glo;
                            acc_hi[*k] += lam * ghi;
                        }
                    }
                    let unit = BigInt::from(sg) << (PREC + SL);
                    acc_lo[jj] += &unit;
                    acc_hi[jj] += &unit;
                    for k in 0..NV {
                        let lo = fdiv(&acc_lo[k], &scale_e);
                        let hi = cdiv(&acc_hi[k], &scale_e);
                        let mag = { let x = lo.abs(); let y = hi.abs(); if x > y { x } else { y } };
                        if mag > ek[k] {
                            ek[k] = mag;
                        }
                        elo[k] = Some(match &elo[k] { None => lo.clone(), Some(x) => if lo < *x { lo.clone() } else { x.clone() } });
                        ehi[k] = Some(match &ehi[k] { None => hi.clone(), Some(x) => if hi > *x { hi.clone() } else { x.clone() } });
                    }
                }
                if let Some(fek) = l.get("Ek") {
                    if opts.drop.is_empty() && opts.replace.is_empty() && !opts.tamper_lam {
                        for (k, v) in fek.as_array().unwrap().iter().enumerate() {
                            let f = big(v.as_str().unwrap());
                            n_ek_cmp += 1;
                            if ek[k] > f {
                                n_ek_above += 1;
                            }
                            if !f.is_zero() {
                                let r = dy::big_to_f64_scaled(&ek[k], 0) / dy::big_to_f64_scaled(&f, 0);
                                if r > max_ek_ratio {
                                    max_ek_ratio = r;
                                }
                            }
                        }
                    }
                }
                lams.push(LamData {
                    nz,
                    sl,
                    ek,
                    elo: elo.into_iter().map(|x| x.unwrap()).collect(),
                    ehi: ehi.into_iter().map(|x| x.unwrap()).collect(),
                });
            }
            ck.check(&format!("class {} target ({},{}): at least one multiplier list", index, jj, sg), !lams.is_empty(), "");
            targets.push(Target { j: jj, sg, lams });
        }
        let mut tt: Vec<(usize, i32)> = targets.iter().map(|t| (t.j, t.sg)).collect();
        tt.sort();
        tt.dedup();
        ck.check(&format!("class {}: 78 distinct targets (j, sigma)", index), tt.len() == 78 && targets.len() == 78, "");
        out.push(ClassRun { index, targets, hpos });
    }
    if opts.classes.is_none() {
        covered.sort();
        let expect: Vec<usize> = (0..128).collect();
        ck.check("classes cover exactly the own 128 raw branches", covered == expect, &format!("{} covered", covered.len()));
    }
    ck.check("all multipliers >= 0", n_neg == 0, &format!("{} negative", n_neg));
    stats.insert("sl_mismatch".into(), n_sl_mismatch as f64);
    stats.insert("ek_compared".into(), n_ek_cmp as f64);
    stats.insert("ek_own_above_file".into(), n_ek_above as f64);
    stats.insert("ek_own_over_file_max_ratio".into(), max_ek_ratio);
    stats.insert("align_agree".into(), n_align_agree as f64);
    stats.insert("align_total".into(), n_align_total as f64);
    let _ = meta;
    out
}

pub fn parse_meta(j: &Value, raw: &[u8]) -> CertMeta {
    let eps = rat_of(j["eps"].as_str().unwrap());
    let delta = rat_of(j["delta_max"].as_str().unwrap());
    let rcap = rat_of(j["r_cap"].as_str().unwrap());
    let two_sided = j.get("method").and_then(|x| x.as_str()) == Some("two-sided");
    CertMeta { eps, delta, rcap, two_sided, sha256: crate::sha256_hex(raw) }
}

pub fn iv_of_rat(r: &(BigInt, BigInt)) -> Iv {
    Iv::from_ratio(&r.0, &r.1)
}

pub fn rat_le(a: &(BigInt, BigInt), b: &(BigInt, BigInt)) -> bool {
    &a.0 * &b.1 <= &b.0 * &a.1
}

pub fn _unused(x: &Iv) -> Iv {
    x.clone()
}
