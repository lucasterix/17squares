//! Exact E1 data from e1_exact.json (K elements), own isolation/refinement of t0 and own interval poses.

use crate::dy::{self, Iv, PREC};
use crate::kf::{parse_rat, sign_poly_at_dyadic, KE, PT_ASC};
use crate::Checks;
use num_bigint::BigInt;
use num_traits::{One, Signed, Zero};
use serde_json::Value;

pub struct Square {
    pub x: KE,
    pub y: KE,
    pub c: KE,
    pub s: KE,
    pub xi: Iv,
    pub yi: Iv,
    pub ci: Iv,
    pub si: Iv,
}

pub struct E1 {
    pub sq: Vec<Square>,
    pub u: KE,
    pub ui: Iv,
    pub t0: Iv,
    pub sha256: String,
}

fn strs(v: &Value) -> Vec<String> {
    v.as_array().expect("array").iter().map(|x| x.as_str().expect("str").to_string()).collect()
}

/// numerator/denominator of a rational string with a power-of-two denominator: returns (m, e) with value m/2^e
fn dyadic_of(s: &str) -> (BigInt, usize) {
    let (n, d) = parse_rat(s);
    let e = d.bits() as usize - 1;
    assert!(d == dy::pow2(e), "isolating interval end point not dyadic");
    (n, e)
}

pub fn load(path: &str, ck: &mut Checks) -> E1 {
    let raw = std::fs::read(path).expect("read e1_exact.json");
    let sha = crate::sha256_hex(&raw);
    let j: Value = serde_json::from_slice(&raw).expect("parse e1_exact.json");
    // P_t: compare JSON with the manuscript transcription
    let desc: Vec<i64> = j["P_t_desc"].as_array().unwrap().iter().map(|x| x.as_i64().unwrap()).collect();
    let asc: Vec<i64> = desc.iter().rev().cloned().collect();
    ck.check("P_t in e1_exact.json equals the manuscript polynomial (eq. src:Pt)", asc == PT_ASC.to_vec(), "");
    let pt: Vec<BigInt> = PT_ASC.iter().map(|&c| BigInt::from(c)).collect();
    // derivative
    let dpt: Vec<BigInt> = (1..pt.len()).map(|i| &pt[i] * BigInt::from(i as i64)).collect();
    // t0 isolating interval
    let iv = j["t0_isolating_interval"].as_array().unwrap();
    let (ma, ea) = dyadic_of(iv[0].as_str().unwrap());
    let (mb, eb) = dyadic_of(iv[1].as_str().unwrap());
    let e = ea.max(eb);
    let mut a = &ma << (e - ea);
    let mut b = &mb << (e - eb);
    let mut e = e;
    ck.check("t0 interval: a < b", a < b, "");
    ck.check("t0 interval: P_t(a) < 0 (exact)", sign_poly_at_dyadic(&pt, &a, e) < 0, "");
    ck.check("t0 interval: P_t(b) > 0 (exact)", sign_poly_at_dyadic(&pt, &b, e) > 0, "");
    // P_t' > 0 on [a, b] (interval Horner): unique root in [a, b]
    {
        let ta = Iv::from_ratio(&a, &dy::pow2(e));
        let tb = Iv::from_ratio(&b, &dy::pow2(e));
        let tt = ta.hull(&tb);
        let mut acc = Iv::from_int(&dpt[dpt.len() - 1]);
        for i in (0..dpt.len() - 1).rev() {
            acc = acc.mul(&tt).add(&Iv::from_int(&dpt[i]));
        }
        ck.check("P_t' > 0 on the t0 interval (interval Horner): the root is unique there", acc.is_pos(), "");
        // 3/8 < a, b < 1/2
        ck.check(
            "t0 interval inside (3/8, 1/2)",
            (&a << 3) > (BigInt::from(3) << e) && (&b << 1) < (BigInt::one() << e),
            "",
        );
    }
    // refine by exact bisection to width 2^-(PREC+16)
    let target = PREC + 16;
    let mut steps = 0;
    while e < target {
        a <<= 1;
        b <<= 1;
        e += 1;
        let m = (&a + &b) >> 1usize;
        // a, b now even-scaled: m exact on grid 2^-e
        let s = sign_poly_at_dyadic(&pt, &m, e);
        assert!(s != 0, "P_t vanishes at a dyadic point (impossible, P_t irreducible of degree 18)");
        if s < 0 {
            a = m;
        } else {
            b = m;
        }
        steps += 1;
    }
    ck.check(
        "t0 refined by exact bisection",
        sign_poly_at_dyadic(&pt, &a, e) < 0 && sign_poly_at_dyadic(&pt, &b, e) > 0 && (&b - &a) == BigInt::one(),
        &format!("{} steps, width 2^-{}", steps, e),
    );
    let t0 = Iv::from_ratio(&a, &dy::pow2(e)).hull(&Iv::from_ratio(&b, &dy::pow2(e)));
    // squares
    let mut sq = Vec::new();
    for (i, s) in j["squares"].as_array().unwrap().iter().enumerate() {
        assert_eq!(s["i"].as_u64().unwrap() as usize, i);
        let x = KE::from_strs(&strs(&s["x"]));
        let y = KE::from_strs(&strs(&s["y"]));
        let c = KE::from_strs(&strs(&s["cos"]));
        let sn = KE::from_strs(&strs(&s["sin"]));
        let one = KE::from_int(1);
        ck.check(&format!("E1 square {}: cos^2+sin^2 = 1 exactly in K", i), c.mul(&c).add(&sn.mul(&sn)).eq(&one), "");
        let (xi, yi, ci, si) = (x.eval(&t0), y.eval(&t0), c.eval(&t0), sn.eval(&t0));
        sq.push(Square { x, y, c, s: sn, xi, yi, ci, si });
    }
    ck.check("E1 has 17 squares", sq.len() == 17, "");
    let u = KE::from_strs(&strs(&j["K"]["L"]));
    // U = L(t0), L(t) (1 + 2t - t^2) = (t+1)(t+5) exactly in K
    let t = KE::t();
    let lhs = u.mul(&KE::from_int(1).add(&t.mul_rat(&BigInt::from(2), &BigInt::one())).sub(&t.mul(&t)));
    let rhs = t.add(&KE::from_int(1)).mul(&t.add(&KE::from_int(5)));
    ck.check("U: L(1+2t-t^2) = (t+1)(t+5) exactly in K", lhs.eq(&rhs), "");
    let ui = u.eval(&t0);
    // compare with the U isolating interval of the JSON (independent datum)
    let uiv = j["U_isolating_interval"].as_array().unwrap();
    let (cn, cd) = parse_rat(uiv[0].as_str().unwrap());
    let (dn, dd) = parse_rat(uiv[1].as_str().unwrap());
    let cu = Iv::from_ratio(&cn, &cd);
    let du = Iv::from_ratio(&dn, &dd);
    ck.check("U enclosure lies in the JSON U isolating interval", ui.lo >= cu.lo && ui.hi <= du.hi, "");
    // chain identity at the block angle: U (c + s) = 3 + 2c + 3s exactly in K (c, s of square 0)
    let (c0, s0) = (&sq[0].c, &sq[0].s);
    let l1 = u.mul(&c0.add(s0));
    let r1 = KE::from_int(3).add(&c0.mul_rat(&BigInt::from(2), &BigInt::one())).add(&s0.mul_rat(&BigInt::from(3), &BigInt::one()));
    ck.check("chain identity U(cos+sin) = 3+2cos+3sin exactly in K (block angle)", l1.eq(&r1), "");
    // every square inside [0,U]^2 is not needed here; sanity: centres in [1/2, U-1/2]^2 (interval)
    let half = Iv::from_ratio_i64(1, 2);
    let mut okc = true;
    for s in &sq {
        for v in [&s.xi, &s.yi] {
            if v.lo < half.lo || v.hi > ui.sub(&half).hi {
                okc = false;
            }
        }
    }
    ck.check("E1 centres in [1/2, U-1/2]^2 (interval)", okc, "");
    let _ = Signed::abs(&BigInt::zero());
    E1 { sq, u, ui, t0, sha256: sha }
}
