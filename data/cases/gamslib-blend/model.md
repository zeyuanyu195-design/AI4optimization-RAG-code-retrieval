Sets
- A: commercially available alloys (data/alloys.csv: alloy)
- E: required constituent elements (data/elements.csv: element)

Parameters
- p_a: unit purchase price per pound of alloy a (alloys.csv: price), ∀ a ∈ A
- rb_e: required percentage of element e in the blended alloy (elements.csv: required_pct), ∀ e ∈ E
- c_{e,a}: percentage content of element e in alloy a (composition.csv: pct), ∀ e ∈ E, a ∈ A
- W: total blended batch weight in pounds (parameters.csv: total_blend_pounds)

Variables
- v_a ≥ 0, continuous: pounds of alloy a purchased, ∀ a ∈ A

Objective
- min Σ_{a∈A} p_a · v_a

Constraints
- Elemental composition balance: Σ_{a∈A} c_{e,a} · v_a = rb_e, ∀ e ∈ E
- Total material balance: Σ_{a∈A} v_a = W
