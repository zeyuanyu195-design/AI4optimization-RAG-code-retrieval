Sets
- C: crude oils (crudes.csv: crude)
- F: distillation fractions; N ⊂ F: naphthas; O ⊂ F: crackable oils; K: cracked products (yields.csv by process)
- M, J: motor-fuel and oil blending components (blending_components.csv: group = motor_fuel, oil)
- P: end products (end_products.csv: product); G = {p ∈ P : min_octane_p > 0} motor fuels

Parameters
- B_c: crude purchase limit (crudes.csv: buy_limit)
- α_cf, ρ_n, γ_ok: distillation, reforming, and cracking yields (yields.csv: yield)
- θ_m, ν_j, φ_j: component octane, vapor pressure, and fuel-oil share (blending_components.csv)
- π_p, L_p, U_p, θmin_g: unit profit, output bounds, and minimum octane (end_products.csv)
- Kd, Kr, Kc, λ, β, νmax: distill_cap, reform_cap, crack_cap, lube_oil_factor, pmf_rmf_ratio, jet_fuel_max_vapor_pressure (parameters.csv)

Variables (continuous)
- 0 ≤ x_c ≤ B_c (∀ c ∈ C); L_p ≤ y_p ≤ U_p (∀ p ∈ P)
- d_f ≥ 0 (∀ f ∈ F); r_n ≥ 0 (∀ n ∈ N); rg ≥ 0; u_o ≥ 0 (∀ o ∈ O); q_k ≥ 0 (∀ k ∈ K)
- w_mg ≥ 0 (∀ m ∈ M, g ∈ G); z_j ≥ 0 (∀ j ∈ J); s ≥ 0 (residuum to lube oil)

Objective
- max Σ_{p∈P} π_p · y_p

Constraints
- Capacities: Σ_{c∈C} x_c ≤ Kd; Σ_{n∈N} r_n ≤ Kr; Σ_{o∈O} u_o ≤ Kc
- Yields: Σ_{c∈C} α_cf x_c = d_f ∀ f ∈ F; Σ_{n∈N} ρ_n r_n = rg; Σ_{o∈O} γ_ok u_o = q_k ∀ k ∈ K; λ s = y_{Lube_oil}
- Blended volumes: Σ_{m∈M} w_mg = y_g ∀ g ∈ G; Σ_{j∈J} z_j = y_{Jet_fuel}
- Mass balances: r_n + Σ_{g∈G} w_ng = d_n ∀ n ∈ N; u_o + z_o + φ_o y_{Fuel_oil} = d_o ∀ o ∈ O; z_{Cracked_oil} + φ_{Cracked_oil} y_{Fuel_oil} = q_{Cracked_oil}; s + z_{Residuum} + φ_{Residuum} y_{Fuel_oil} = d_{Residuum}; Σ_{g∈G} w_{Cracked_gasoline,g} = q_{Cracked_gasoline}; Σ_{g∈G} w_{Reformed_gasoline,g} = rg
- Quality & mix: y_{Premium_fuel} ≥ β y_{Regular_fuel}; Σ_{m∈M} θ_m w_mg ≥ θmin_g y_g ∀ g ∈ G; Σ_{j∈J} ν_j z_j ≤ νmax y_{Jet_fuel}
