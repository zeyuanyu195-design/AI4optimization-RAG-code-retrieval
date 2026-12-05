Sets
- T = (t_1, …, t_n): ordered time slices (time_slices.csv: time_slice), 1-based index k = ord(t)
- M = (m_1, …, m_{|M|}): ordered plant stages (stages.csv: stage), 1-based index ord(m); m_1 is idle
- IS, II: constant-operation and idle lead sets of sizes |IS|, |II| (constant_intervals.csv, idle_intervals.csv: interval)
- B = (b_1, …, b_{|B|}): ordered LFC tariff zones (lfc_segments.csv: segment), 1-based index j = ord(b)

Parameters
- D_t (power_forecast), D_max = max_{t∈T} D_t; ey_b, cv_b (annual_energy_border, unit_price)
- h, cp, Pmax, γ, ω, cbl, hbl, cpl, hpl, τ1, τ2, Pref, Y (parameters.csv: slice_hours, cPPvar, pPPMax, stage_fraction_step, stage_fraction_offset, cBL, base_contract_hours, cPL, peak_contract_hours, peak_start_ord, peak_end_ord, pLFCref, days_per_year)
- ipl_t = 1 if τ1 ≤ ord(t) ≤ τ2 else 0; f_m = γ(ord(m) + ω) for ord(m) > 1; eb_b = ey_b / Y
- cs_{b_1} = 0, cs_{b_2} = cv_{b_1} eb_{b_1}, cs_{b_j} = cs_{b_{j-1}} + cv_{b_{j-1}}(eb_{b_{j-1}} − eb_{b_{j-2}}) for j > 2

Variables
- cPP, cSM, cLFC, E ≥ 0; p_t, q_t, s_t, u_t ≥ 0, 0 ≤ r_t ≤ Pref (∀ t ∈ T); y_b ≥ 0 (∀ b ∈ B), continuous
- δ_{m,t} ∈ {0,1} (∀ m ∈ M, t ∈ T), μ_b ∈ {0,1} (∀ b ∈ B), binary; 0 ≤ α, β ≤ D_max, integer

Objective
- min cPP + cSM + cLFC

Constraints
- p_t + q_t + r_t = D_t, ∀ t ∈ T; cPP = cp Σ_{t∈T} h p_t; p_t = Pmax Σ_{m∈M : ord(m)>1} f_m δ_{m,t}, ∀ t ∈ T; Σ_{m∈M} δ_{m,t} = 1, ∀ t ∈ T
- s_t ≥ δ_{m,t} − δ_{m,t−1}, s_t ≥ δ_{m,t−1} − δ_{m,t}, ∀ t ∈ T (ord(t) > 1), m ∈ M; Σ_{d=1..|IS| : ord(t)+d≤n} s_{t+d} ≤ 1, ∀ t ∈ T (ord(t) ≤ n − |IS| + 1)
- u_{t_1} ≥ −δ_{m_1,t_1}; u_t ≥ δ_{m_1,t−1} − δ_{m_1,t}, ∀ t ∈ T (ord(t) > 1); Σ_{d=1..|II| : ord(t)+d≤n} u_{t+d} ≤ 1, ∀ t ∈ T (ord(t) ≤ n − |II| + 1)
- cSM = hbl·cbl·α + hpl·cpl·β; q_t = α + ipl_t β, ∀ t ∈ T
- cLFC = Σ_{b∈B} (cs_b μ_b + cv_b y_b); E = Σ_{t∈T} h r_t; Σ_{b∈B} μ_b = 1; E = Σ_{b∈B : ord(b)>1} eb_{b−1} μ_b + Σ_{b∈B} y_b
- y_{b_1} ≤ eb_{b_1} μ_{b_1}; y_b ≤ (eb_b − eb_{b−1}) μ_b, ∀ b ∈ B (ord(b) > 1)
