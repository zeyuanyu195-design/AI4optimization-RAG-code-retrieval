Sets
- N (nodes.csv: node): NB = {n : has_balance = 1}, NR = {n : live_capacity > 0}
- M (months.csv: month): circular predecessor p(m), fixed subset MF = {m : is_initial_fixed = 1}
- C (canals.csv: canal, head node ν(c)); I (rim_stations.csv: station, entry node η(i)); G (width_curve.csv: grid)
- A (arcs.csv: from_node u, to_node v): link subset AL = A ∩ dom(ncap) (link_canals.csv), river subset AR = A ∖ AL

Parameters
- rcap_n, ircont_n (nodes.csv: live_capacity, initial_storage); ccap_c (canals.csv: capacity)
- ncap_uv, len_uv, wid_uv (link_canals.csv: capacity, length_miles, width_feet); x_g, y_g (width_curve.csv: width_input, loss_output)
- madj_uvm, pex_uvm, hcx_uvm, hwr_uvm (link_monthly.csv); seep_uvm (river_seepage.csv: seepage_taf)
- infl_im (rim_inflows.csv: inflow_maf); run_nm (node_runoff.csv: runoff_taf); trib_nwm (tributaries.csv: inflow_maf)
- rlo_nm, rup_nm, revap_nm (reservoir_monthly.csv: rule_lo_pct, rule_up_pct, evap_loss_taf)
- L_f, A_s, T_s, k_p, s_t, s_a (parameters.csv); caf = T_s/A_s, cmft = L_f/A_s
- ftn_uv = y_g + (wid_uv − x_g)(y_{g+1} − y_g)/(x_{g+1} − x_g) for x_g ≤ wid_uv < x_{g+1}; philc_uv = len_uv · L_f · ftn_uv · k_p · caf
- α_uvm = 1 − (len_uv · wid_uv · cmft · pex_uvm + philc_uv · madj_uvm · (hcx_uvm − hwr_uvm)) / (ncap_uv · s_a), ∀ (u, v) ∈ AL, m ∈ M

Variables (≥ 0 continuous)
- rcont_nm: fixed to ircont_n if m ∈ MF else in [rlo_nm·rcap_n/100, rup_nm·rcap_n/100], ∀ n ∈ NR, m ∈ M
- canaldiv_cm ≤ ccap_c ∀ c ∈ C, m ∈ M; f_uvm ≤ ncap_uv ((u,v) ∈ AL) or < +∞ ((u,v) ∈ AR) ∀ (u, v) ∈ A, m ∈ M

Objective
- max Σ_{n∈NR} Σ_{m∈M} rcont_nm

Constraints
- Node water balance (∀ n ∈ NB, m ∈ M):
  Σ_{v:(n,v)∈A} f_nvm + Σ_{c:ν(c)=n} canaldiv_cm − Σ_{u:(u,n)∈AL} α_unm f_unm − Σ_{u:(u,n)∈AR} f_unm + [n∈NR](rcont_nm − rcont_{n,p(m)}) = Σ_{i:η(i)=n} infl_im + run_nm/s_t + Σ_w trib_nwm − Σ_{u:(u,n)∈AR} seep_unm/s_t − [n∈NR] revap_nm/s_t
