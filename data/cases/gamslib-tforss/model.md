Sets
- C: commodities (commodities.csv: commodity), subsets CL (role = log) and CF (role = final)
- S, K, P, M: species, site classes, processes, mills (species.csv, site_classes.csv, processes.csv, mills.csv)
- AT: ordered age classes, ord(a) = 1..|AT| (age_classes.csv: age_class)

Parameters
- land_s (land_1000ha); scd_k (share); pc_p (cost_per_m3_input); pd_c (sales_price); ν_m (investment_cost_per_m3)
- μ_p, μ_c, L, Δa, ρ (parameters.csv: planting_cost_per_ha, cutting_cost_per_m3, plant_life_years, age_step_years, discount_rate)
- age_a = Δa · ord(a); σ = ρ / (1 − (1 + ρ)^{−L}); ymf_aksc (managed_forest_yield.csv); a_cp (process_io.csv); b_mp (mill_usage.csv)

Variables (continuous)
- v_ska ≥ 0 ∀ s ∈ S, k ∈ K, a ∈ AT; r_c free ∀ c ∈ CL; z_p ≥ 0 ∀ p ∈ P; h_m free ∀ m ∈ M; x_c ≥ 0 ∀ c ∈ CF
- phik, phir, phix, phil, phip free: annual investment, process, sales, cutting, and planting totals (1000 US$/year)

Objective
- max phix − phik − phir − phil − phip

Constraints
- Log balance: r_c − Σ_{s∈S,k∈K,a∈AT} ymf_aksc · v_ska = 0, ∀ c ∈ CL
- Material balance: Σ_{p∈P} a_cp · z_p + r_c(c ∈ CL) − x_c(c ∈ CF) ≥ 0, ∀ c ∈ C
- Mill capacity: Σ_{p∈P} b_mp · z_p − h_m = 0, ∀ m ∈ M
- Land limit: Σ_{a∈AT} age_a · v_ska ≤ land_s · scd_k, ∀ s ∈ S, k ∈ K
- Cost/revenue definitions: phik = σ Σ_{m∈M} ν_m h_m; phir = Σ_{p∈P} pc_p z_p; phix = Σ_{c∈CF} pd_c x_c; phil = μ_c Σ_{c∈CL} r_c; phip = μ_p Σ_{s∈S,k∈K,a∈AT} (1 + ρ)^{age_a} v_ska
