import Square17.Hitting
import Square17.Area

/-! Turning closed hitting certificates into lower bounds without losing boundary cases. -/
noncomputable section
namespace Square17
namespace UnitSquare

/-- Dilate the centre but keep the small square's side length equal to one. -/
def moveCenter (q : UnitSquare) (k : ℝ) : UnitSquare :=
  { q with center := (k * q.center.1, k * q.center.2) }

theorem inverse_moveCenter (q : UnitSquare) (k : ℝ) (hk : k ≠ 0) (p : Point) :
    q.pose.symm (p.1 / k, p.2 / k) =
      (((q.moveCenter k).pose.symm p).1 / k,
        ((q.moveCenter k).pose.symm p).2 / k) := by
  apply Prod.ext <;>
    dsimp [pose, moveCenter] <;> field_simp

theorem divide_mem_interior (q : UnitSquare) {k : ℝ} (hk : 1 < k)
    {p : Point} (hp : p ∈ (q.moveCenter k).body) :
    (p.1 / k, p.2 / k) ∈ interior q.body := by
  have hk₀ : 0 < k := by linarith
  rw [interior_body]
  change q.pose.symm (p.1 / k, p.2 / k) ∈
    (Set.Ioo (-(1/2:ℝ)) (1/2) ×ˢ Set.Ioo (-(1/2:ℝ)) (1/2))
  rw [inverse_moveCenter q k (ne_of_gt hk₀)]
  change ((q.moveCenter k).pose.symm p).1 ∈ Set.Icc (-(1/2:ℝ)) (1/2) ∧
    ((q.moveCenter k).pose.symm p).2 ∈ Set.Icc (-(1/2:ℝ)) (1/2) at hp
  constructor
  · constructor
    · apply (lt_div_iff₀ hk₀).mpr
      linarith [hp.1.1]
    · apply (div_lt_iff₀ hk₀).mpr
      linarith [hp.1.2]
  · constructor
    · apply (lt_div_iff₀ hk₀).mpr
      linarith [hp.2.1]
    · apply (div_lt_iff₀ hk₀).mpr
      linarith [hp.2.2]

theorem moveCenter_contained (q : UnitSquare) {L k : ℝ} (hk : 1 < k)
    (hq : q.body ⊆ container L) : (q.moveCenter k).body ⊆ container (k * L) := by
  intro p hp
  have hk₀ : 0 < k := by linarith
  have h := hq (interior_subset (divide_mem_interior q hk hp))
  change (0 ≤ p.1 / k ∧ p.1 / k ≤ L) ∧ (0 ≤ p.2 / k ∧ p.2 / k ≤ L) at h
  change (0 ≤ p.1 ∧ p.1 ≤ k * L) ∧ (0 ≤ p.2 ∧ p.2 ≤ k * L)
  constructor <;> constructor
  · simpa using (le_div_iff₀ hk₀).mp h.1.1
  · have := (div_le_iff₀ hk₀).mp h.1.2
    nlinarith
  · simpa using (le_div_iff₀ hk₀).mp h.2.1
  · have := (div_le_iff₀ hk₀).mp h.2.2
    nlinarith

end UnitSquare

/-- A closed hitting certificate at side S excludes every strictly smaller side.
The points are shrunk by L/S, ensuring *interior* hits in the alleged packing. -/
theorem exclude_below_of_closed_hitting_points {n m : ℕ} {S : ℝ}
    (hmn : m < n) (points : Fin m → Point)
    (hits : ∀ q : UnitSquare, q.body ⊆ container S →
      ∃ a : Fin m, points a ∈ q.body)
    {L : ℝ} (hLS : L < S) : ¬ Feasible n L := by
  intro h
  obtain ⟨P⟩ := h
  have hn : 0 < n := lt_of_le_of_lt (Nat.zero_le m) hmn
  have hL₀ := P.side_nonneg hn
  have harea := P.area_bound hL₀
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have hL : 0 < L := by nlinarith
  let k := S / L
  have hk : 1 < k := by dsimp [k]; apply (lt_div_iff₀ hL).mpr; linarith
  have hscale : k * L = S := by dsimp [k]; field_simp
  apply exclude_of_interior_hitting_points hmn
    (fun a => ((points a).1 / k, (points a).2 / k)) ?_ ⟨P⟩
  intro q hq
  have hq' := UnitSquare.moveCenter_contained q hk hq
  rw [hscale] at hq'
  obtain ⟨a, ha⟩ := hits (q.moveCenter k) hq'
  exact ⟨a, UnitSquare.divide_mem_interior q hk ha⟩

end Square17
