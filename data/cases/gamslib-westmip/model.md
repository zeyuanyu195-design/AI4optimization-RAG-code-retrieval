Sets
- PE (periods.csv: period): base = first, term = last, T = PE∖{base} (index h, size nT), TB = PE∖{term}, p = predecessor
- I (sectors.csv: sector): IM, IE, INC where importable, exportable, nondecreasing_output = 1
- R (resources.csv: resource), φ_r = (is_foreign=1); IN (capacity_units.csv: sector, capacity_type), ES = {(i,n) ∈ IN : Σ_r fx_inr > 0}

Parameters
- α_i, cbb_i (consumption_share, base_demand); rb_r (base_endowment); a_ij (io_matrix.csv); u_ir (resource_use.csv)
- kb_in, km_i (base_capacity, is_main=1); fx_inr, pp_inr (fixed_cost, proportional_cost)
- cmin, dmax, ρ, vmax, clev, γ, τe, ω3, ω8 (parameters.csv: min_consumption_increase, debt_limit, discount_rate, max_plant_size, reference_capacity_use, domestic_value_of_converted_fx, first_excess_capacity_years, vc3_start_offset, vc8_start_offset)
- x0_i: Σ_j a_ij x0_j = α_i; aic_inr = fx_inr/(clev·x0_i) + pp_inr; ar_r = Σ_{IN} aic_inr x0_i; s_r = 1 if φ_r else −γ
- b = 1/(1+ρ); d1 = b^{nT}/(1−b); d3 = b^{nT+ω3}/(1−b); d8 = b^{nT+ω8}/(1−b)

Variables
- x_ti, m_ti, e_ti, c_t ≥ 0 (T); v_tin ≥ 0, f_tin ∈ {0,1} (TB); k_tin free on T, k_{base,in} = kb_in
- 0 ≤ ke3_in ≤ τe·cmin·x0_i, ke8_in ≥ 0; d_t ≤ dmax (free below), ufe_t ≥ 0 (TB); ms_t ≥ 0 (PE); vr, vc3, vc8, vc ≥ 0

Objective
- max Σ_h b^{h+1} c_{T[h]} + d1(vr + vc) + d3·vc3 + d8·vc8

Constraints
- Σ_j a_ij x_tj + m_ti(IM) − e_ti(IE) − α_i c_t = cbb_i, ∀ t ∈ T, i
- x_ti ≤ k_tin, k_tin = k_pin + v_pin ∀ t ∈ T, (i,n); ke3_in + ke8_in = k_{term,in} − x_{term,i} ∀ (i,n); v_tin ≤ vmax·f_tin ∀ t ∈ TB, (i,n) ∈ ES
- [Σ_i u_ir x_ti + φ_r(Σ_{IM} m_ti − Σ_{IE} e_ti − ufe_p) + (1+ρ)d_p](T) + [Σ_{IN} pp_inr v_tin + Σ_{ES} fx_inr f_tin − d_t + φ_r ufe_t](TB) + s_r ms_t + ar_r vr(term) ≤ rb_r(base), ∀ t ∈ PE, r
- Σ_{IN} aic_inr(ke3_in + ke8_in) ≥ ar_r(vc3 + vc8), ∀ r; c_t − c_p ≥ cmin, x_ti − x_pi ≥ 0 (INC) ∀ t ∈ T after first; Σ_j a_ij(x_{term,j} − km_j) ≥ α_i vc ∀ i
