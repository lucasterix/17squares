import Square17.ClippedPointCover

/-! Compositional proof certificates: numerical replay is confined to small
subtrees. Parent proofs combine coverage propositions, not large Boolean terms. -/
noncomputable section
namespace Square17.ComposedPointCover
open IntervalCertificate

def Covered (L : ℚ) (points : Fin 16 → ℚ × ℚ) (B : Box) : Prop :=
  ∀ (q : UnitSquare) (t : ℝ),
    (1+t^2)*q.c=1-t^2 → (1+t^2)*q.s=2*t → q.body ⊆ container L →
    B.Contains ![q.center.1,q.center.2,t] →
    ∃ i, PointCover.realPoint (points i) ∈ q.body

theorem of_verified (L : ℚ) (points : Fin 16 → ℚ × ℚ) (B : Box)
    (tree : IntervalCertificate.Tree ClippedPointCover.Leaf)
    (h : ClippedPointCover.verify L points B tree = true) : Covered L points B :=
  fun q t hc hs hq hv => ClippedPointCover.sound L points q t hc hs hq tree B h hv

theorem split (L : ℚ) (points : Fin 16 → ℚ × ℚ) (B : Box)
    (i : Fin 3) (cut : ℚ) (left right : Box)
    (hleft : (ClippedPointCover.contract L B).left i cut = left)
    (hright : (ClippedPointCover.contract L B).right i cut = right)
    (hl : Covered L points left) (hr : Covered L points right) :
    Covered L points B := by
  intro q t hc hs hq hv
  have hv' := ClippedPointCover.contract_contains L q t hc hs hq B hv
  by_cases h : (![q.center.1,q.center.2,t] : Fin 3 → ℝ) i ≤ (cut:ℝ)
  · apply hl q t hc hs hq
    rw [← hleft]
    intro j
    by_cases hji : j=i
    · subst j
      simpa [Box.left,Interval.Contains] using And.intro (hv' i).1 h
    · simpa [Box.left,hji] using hv' j
  · apply hr q t hc hs hq
    rw [← hright]
    intro j
    by_cases hji : j=i
    · subst j
      simpa [Box.right,Interval.Contains] using And.intro (le_of_lt (lt_of_not_ge h)) (hv' i).2
    · simpa [Box.right,hji] using hv' j

theorem certificate_hits (L : ℚ) (points : Fin 16 → ℚ × ℚ)
    (covered : Covered L points (PointCover.rootBox L))
    (q : UnitSquare) (hq : q.body ⊆ container L) :
    ∃ i, PointCover.realPoint (points i) ∈ q.body := by
  obtain ⟨r,hrc,hrs,hr⟩ := q.exists_firstQuadrant
  have hrq : r.body ⊆ container L := by rwa [hr]
  obtain ⟨t,ht0,ht1,hc,hs⟩ := r.halfAngle hrc hrs
  have h := covered r t hc hs hrq (PointCover.root_contains r t L hrc hrs ht0 ht1 hrq)
  rwa [hr] at h

theorem lower_bound (L : ℚ) (points : Fin 16 → ℚ × ℚ)
    (covered : Covered L points (PointCover.rootBox L))
    {S : ℝ} (h : Feasible 17 S) : (L:ℝ) ≤ S := by
  by_contra hlt
  exact exclude_below_of_closed_hitting_points (by norm_num : 16 < 17)
    (fun i => PointCover.realPoint (points i)) (certificate_hits L points covered)
    (lt_of_not_ge hlt) h

end Square17.ComposedPointCover
