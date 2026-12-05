Sets
- S: blending materials, comprising scrap bins and pure feedstocks (data/materials.csv: material)
- E: tracked chemical elements (data/elements.csv: element)

Parameters
- l_s: minimum required usage of material s in lb (data/materials.csv: min_use)
- u_s: available inventory of material s in lb, or +∞ if blank (data/materials.csv: inventory)
- c_s: unit cost of material s in dollars per lb (data/materials.csv: cost)
- b_min_e: minimum required mass of element e in the ingot in lb (data/elements.csv: min_spec)
- b_max_e: maximum allowable mass of element e in the ingot in lb, or +∞ if blank (data/elements.csv: max_spec)
- a_{e,s}: mass proportion of element e in material s, defaulting to 0 when absent (data/composition.csv: proportion)
- W: target finished ingot weight in lb (data/parameters.csv: ingot_weight)

Variables
- l_s ≤ x_s ≤ u_s, continuous: pounds of material s used in the blend, ∀ s ∈ S
- b_min_e ≤ bc_e ≤ b_max_e, continuous: pounds of chemical element e in the finished ingot, ∀ e ∈ E

Objective
- min Σ_{s∈S} c_s · x_s

Constraints
- Ingot yield requirement: Σ_{s∈S} x_s = W
- Element mass balance: bc_e − Σ_{s∈S} a_{e,s} · x_s = 0, ∀ e ∈ E
