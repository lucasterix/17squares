import Square17.Area
import Square17.Bidwell
import Square17.Cover43
import Square17.Cover44
import Square17.Cover446C

namespace Square17

/-- Both sides use exactly the same unrestricted geometric packing definition.
The lower bound is the classical area bound, not a new packing result. -/
theorem certified_bounds :
    (∀ L : ℝ, Feasible 17 L → Real.sqrt 17 ≤ L) ∧
      Feasible 17 (233777 / 50000 : ℝ) :=
  ⟨fun _ h => seventeen_side_ge_sqrt h, Bidwell.seventeen_in_4_67554⟩

/-- A completely checked point certificate improves the area lower bound.
This is a bound on arbitrary packings, not an optimality theorem. -/
theorem certified_point_bounds :
    (∀ L : ℝ, Feasible 17 L → (223/50 : ℝ) ≤ L) ∧
      Feasible 17 (233777 / 50000 : ℝ) :=
  ⟨fun _ h => Cover446C.seventeen_side_ge h, Bidwell.seventeen_in_4_67554⟩

end Square17
