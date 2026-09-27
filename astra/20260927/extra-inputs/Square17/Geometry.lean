import Mathlib.Topology.Instances.Real.Lemmas
import Mathlib.Topology.Homeomorph.Lemmas
import Mathlib.Tactic

/-!
# Geometry of freely rotated unit squares

The frame `(c,s),(-s,c)` is orthonormal. No restriction is placed on its angle.
Non-overlap means disjoint *topological interiors*; touching boundaries is allowed.
-/

noncomputable section

namespace Square17

abbrev Point := ℝ × ℝ

/-- A centre and an arbitrary positively oriented orthonormal frame. -/
structure UnitSquare where
  center : Point
  c : ℝ
  s : ℝ
  unit : c ^ 2 + s ^ 2 = 1

namespace UnitSquare

/-- Rigid motion from local coordinates to world coordinates. -/
def pose (q : UnitSquare) : Point ≃ₜ Point where
  toFun p := (q.center.1 + q.c * p.1 - q.s * p.2,
    q.center.2 + q.s * p.1 + q.c * p.2)
  invFun p := (q.c * (p.1 - q.center.1) + q.s * (p.2 - q.center.2),
    -q.s * (p.1 - q.center.1) + q.c * (p.2 - q.center.2))
  left_inv p := by
    apply Prod.ext
    · dsimp
      linear_combination p.1 * q.unit
    · dsimp
      linear_combination p.2 * q.unit
  right_inv p := by
    apply Prod.ext
    · dsimp
      linear_combination (p.1 - q.center.1) * q.unit
    · dsimp
      linear_combination (p.2 - q.center.2) * q.unit
  continuous_toFun := by fun_prop
  continuous_invFun := by fun_prop

/-- The displayed coordinate map preserves squared Euclidean distance.
This also records explicitly the metric meaning of the frame condition. -/
theorem pose_preserves_sqDistance (q : UnitSquare) (p r : Point) :
    ((q.pose p).1 - (q.pose r).1) ^ 2 + ((q.pose p).2 - (q.pose r).2) ^ 2 =
      (p.1 - r.1) ^ 2 + (p.2 - r.2) ^ 2 := by
  change (q.center.1 + q.c * p.1 - q.s * p.2 -
      (q.center.1 + q.c * r.1 - q.s * r.2)) ^ 2 +
    (q.center.2 + q.s * p.1 + q.c * p.2 -
      (q.center.2 + q.s * r.1 + q.c * r.2)) ^ 2 = _
  linear_combination ((p.1 - r.1) ^ 2 + (p.2 - r.2) ^ 2) * q.unit

/-- Closed reference square of side one. -/
def referenceBox : Set Point :=
  Set.Icc (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Icc (-(1 / 2 : ℝ)) (1 / 2)

/-- The actual closed region occupied by a unit square. -/
def body (q : UnitSquare) : Set Point := q.pose.symm ⁻¹' referenceBox

/-- Equivalently, the body is a rigid-motion image of the reference square. -/
theorem body_eq_image (q : UnitSquare) : q.body = q.pose '' referenceBox := by
  exact (q.pose.image_eq_preimage_symm referenceBox).symm

/-- Strict local inequalities describe exactly the topological interior. -/
theorem interior_body (q : UnitSquare) :
    interior q.body = q.pose.symm ⁻¹'
      (Set.Ioo (-(1 / 2 : ℝ)) (1 / 2) ×ˢ Set.Ioo (-(1 / 2 : ℝ)) (1 / 2)) := by
  rw [body, ← q.pose.symm.preimage_interior]
  simp only [referenceBox, interior_prod_eq, interior_Icc]

/-- Axis-aligned square with prescribed bottom-left corner. -/
def axisAligned (x y : ℝ) : UnitSquare where
  center := (x + 1 / 2, y + 1 / 2)
  c := 1
  s := 0
  unit := by norm_num

theorem mem_axisAligned_body (x y : ℝ) (p : Point) :
    p ∈ (axisAligned x y).body ↔
      x ≤ p.1 ∧ p.1 ≤ x + 1 ∧ y ≤ p.2 ∧ p.2 ≤ y + 1 := by
  change (-(1 / 2 : ℝ) ≤ 1 * (p.1 - (x + 1 / 2)) + 0 * (p.2 - (y + 1 / 2)) ∧
      1 * (p.1 - (x + 1 / 2)) + 0 * (p.2 - (y + 1 / 2)) ≤ 1 / 2) ∧
    (-(1 / 2 : ℝ) ≤ -0 * (p.1 - (x + 1 / 2)) + 1 * (p.2 - (y + 1 / 2)) ∧
      -0 * (p.1 - (x + 1 / 2)) + 1 * (p.2 - (y + 1 / 2)) ≤ 1 / 2) ↔ _
  constructor <;> rintro ⟨h₁, h₂, h₃⟩
  · rcases h₁ with ⟨h₁, h₄⟩
    exact ⟨by linarith, by linarith, by linarith, by linarith⟩
  · rcases h₃ with ⟨h₃, h₄⟩
    exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩

theorem mem_axisAligned_interior (x y : ℝ) (p : Point) :
    p ∈ interior (axisAligned x y).body ↔
      x < p.1 ∧ p.1 < x + 1 ∧ y < p.2 ∧ p.2 < y + 1 := by
  rw [interior_body]
  change (-(1 / 2 : ℝ) < 1 * (p.1 - (x + 1 / 2)) + 0 * (p.2 - (y + 1 / 2)) ∧
      1 * (p.1 - (x + 1 / 2)) + 0 * (p.2 - (y + 1 / 2)) < 1 / 2) ∧
    (-(1 / 2 : ℝ) < -0 * (p.1 - (x + 1 / 2)) + 1 * (p.2 - (y + 1 / 2)) ∧
      -0 * (p.1 - (x + 1 / 2)) + 1 * (p.2 - (y + 1 / 2)) < 1 / 2) ↔ _
  constructor <;> rintro ⟨h₁, h₂, h₃⟩
  · rcases h₁ with ⟨h₁, h₄⟩
    exact ⟨by linarith, by linarith, by linarith, by linarith⟩
  · rcases h₃ with ⟨h₃, h₄⟩
    exact ⟨⟨by linarith, by linarith⟩, ⟨by linarith, by linarith⟩⟩

end UnitSquare

/-- Closed outer square, fixed to the coordinate axes without restricting inner rotations. -/
def container (L : ℝ) : Set Point := Set.Icc 0 L ×ˢ Set.Icc 0 L

/-- A packing includes the full geometric non-overlap condition. -/
structure Packing (n : ℕ) (L : ℝ) where
  square : Fin n → UnitSquare
  contained : ∀ i, (square i).body ⊆ container L
  nonoverlap : Pairwise fun i j =>
    Disjoint (interior (square i).body) (interior (square j).body)

def Feasible (n : ℕ) (L : ℝ) : Prop := Nonempty (Packing n L)

theorem feasible_mono {n : ℕ} {L M : ℝ} (hLM : L ≤ M)
    (h : Feasible n L) : Feasible n M := by
  rcases h with ⟨P⟩
  refine ⟨⟨P.square, ?_, P.nonoverlap⟩⟩
  intro i p hp
  rcases P.contained i hp with ⟨⟨hx₀, hxL⟩, ⟨hy₀, hyL⟩⟩
  exact ⟨⟨hx₀, hxL.trans hLM⟩, ⟨hy₀, hyL.trans hLM⟩⟩

end Square17
