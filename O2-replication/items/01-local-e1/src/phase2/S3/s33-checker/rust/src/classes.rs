//! Own raw-branch enumeration, first-order classes by EXACT gradient signatures (K arithmetic), and own
//! position-wise alignment of member branches to a representative.

use crate::chart::{parse_row, raw_branches, row_exact, RowExact};
use crate::e1::E1;
use std::collections::{BTreeMap, BTreeSet, HashMap};

pub struct Chart {
    pub rows: HashMap<String, RowExact>,
    pub branches: Vec<Vec<String>>,
    pub class_of: Vec<usize>,             // raw branch -> class id (own numbering)
    pub classes: Vec<Vec<usize>>,         // class id -> raw branches
}

pub fn signature(r: &RowExact) -> String {
    let mut s = format!("aL={};", r.al);
    for (k, v) in &r.grad {
        if v.is_zero() {
            continue;
        }
        s.push_str(&format!("{}:{};", k, v.key()));
    }
    s
}

impl Chart {
    pub fn build(e: &E1, extra_rows: &[&str]) -> Chart {
        let branches = raw_branches();
        let mut rows = HashMap::new();
        for b in &branches {
            for id in b {
                if !rows.contains_key(id) {
                    rows.insert(id.clone(), row_exact(&parse_row(id), e));
                }
            }
        }
        for id in extra_rows {
            let id = id.to_string();
            if !rows.contains_key(&id) {
                rows.insert(id.clone(), row_exact(&parse_row(&id), e));
            }
        }
        // classes: multiset of exact signatures
        let mut key2class: BTreeMap<Vec<String>, usize> = BTreeMap::new();
        let mut class_of = vec![0; branches.len()];
        let mut classes: Vec<Vec<usize>> = Vec::new();
        for (bi, b) in branches.iter().enumerate() {
            let mut key: Vec<String> = b.iter().map(|id| signature(&rows[id])).collect();
            key.sort();
            let c = *key2class.entry(key).or_insert_with(|| {
                classes.push(Vec::new());
                classes.len() - 1
            });
            classes[c].push(bi);
            class_of[bi] = c;
        }
        Chart { rows, branches, class_of, classes }
    }

    /// find the raw branch with exactly this row set
    pub fn branch_index(&self, rows: &[String]) -> Option<usize> {
        let set: BTreeSet<&String> = rows.iter().collect();
        if set.len() != rows.len() {
            return None;
        }
        self.branches.iter().position(|b| {
            let bs: BTreeSet<&String> = b.iter().collect();
            bs == set
        })
    }

    /// align member branch rows position-wise to the representative's row list by exact signature
    /// (a bijection; None if impossible)
    pub fn align(&self, rep: &[String], member: &[String]) -> Option<Vec<String>> {
        let mut pool: HashMap<String, Vec<String>> = HashMap::new();
        for id in member {
            pool.entry(signature(&self.rows[id])).or_default().push(id.clone());
        }
        let mut out = Vec::new();
        for id in rep {
            let sig = signature(&self.rows[id]);
            let v = pool.get_mut(&sig)?;
            // prefer the identical row id if present
            if let Some(p) = v.iter().position(|x| x == id) {
                out.push(v.remove(p));
            } else {
                if v.len() != 1 {
                    // ambiguous (several rows with the same gradient): take the first, deterministic
                    if v.is_empty() {
                        return None;
                    }
                }
                out.push(v.remove(0));
            }
        }
        if pool.values().any(|v| !v.is_empty()) {
            return None;
        }
        Some(out)
    }
}
