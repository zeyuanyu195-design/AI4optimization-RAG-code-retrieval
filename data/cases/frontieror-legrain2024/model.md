Sets
- N: nurses i (nurses[].id); D = {1..nD}: days d (num_days)
- Sw: work shifts s (shifts), rest s0 = "None", S = Sw ∪ {s0}
- G: skills g (skills), G_i ⊆ G of nurse i; W: weekends k with days D_k (b_k = D_k[0])
- P: forbidden sequences p = (s_0..s_{L-1}); R_i: preferences r = (d_r, type_r, s_r, pen_r)

Parameters (data/instance.json)
- dem_dsg (demand); cz (unsatisfied_demand_penalty)
- Soft bounds/penalties (soft_constraints): total work [Lw, Uw] (pw-, pw+); weekends Uk (pk); consecutive work [Lcw, Ucw] (pcw-, pcw+); consecutive off [Lco, Uco] (pco-, pco+); same shift Ucs (pcs); consecutive weekends Uck (pck); identical weekend piw

Variables
- w_ids ∈ {0,1} ∀ i, d, s ∈ S (let w_id0 = w_{i,d,s0}, a_id = 1 − w_id0)
- y_idsg ∈ {0,1} ∀ i, d, s ∈ Sw, g ∈ G_i; z_dsg ≥ 0 ∀ d, s ∈ Sw, g ∈ G
- u_ik, q_ik ∈ {0,1} ∀ i, k; slacks o_i, l_i, v_i, p_id, m_idg, r_id, n_idg, h_isd, e_im, f_ir ≥ 0

Objective
- min Σ cz·z_dsg + Σ_i (pw+ o_i + pw- l_i + pk·v_i) + Σ pcw+ p_id + Σ pcw- m_idg + Σ pco+ r_id + Σ pco- n_idg + Σ pcs·h_isd + Σ pck·e_im + Σ piw·q_ik + Σ pen_r·f_ir

Constraints
- Σ_{s∈S} w_ids = 1 ∀ i, d; w_ids = Σ_{g∈G_i} y_idsg ∀ i, d, s ∈ Sw; Σ_i y_idsg + z_dsg ≥ dem_dsg ∀ d, s ∈ Sw, g
- Σ_{t<L} w_{i,d+t,s_t} ≤ L − 1 ∀ p ∈ P, i, d ≤ nD − L + 1; o_i ≥ Σ_d a_id − Uw, l_i ≥ Lw − Σ_d a_id ∀ i
- u_ik ≥ w_ids ∀ d ∈ D_k, s ∈ Sw; u_ik ≤ Σ_{d∈D_k,s∈Sw} w_ids ∀ i, k; v_i ≥ Σ_k u_ik − Uk ∀ i
- Σ_{t≤Ucw} a_{i,d+t} ≤ Ucw + p_id ∀ i, d ≤ nD − Ucw; m_idg ≥ w_{i,d-1,0} + Σ_{t<g} a_{i,d+t} + w_{i,d+g,0} − g − 1 ∀ i, 1 ≤ g < Lcw, 2 ≤ d ≤ nD − g
- Σ_{t≤Uco} w_{i,d+t,0} ≤ Uco + r_id ∀ i, d ≤ nD − Uco; n_idg ≥ a_{i,d-1} + Σ_{t<g} w_{i,d+t,0} + a_{i,d+g} − g − 1 ∀ i, 1 ≤ g < Lco, 2 ≤ d ≤ nD − g
- Σ_{t≤Ucs} w_{i,d+t,s} ≤ Ucs + h_isd ∀ i, s ∈ Sw, d ≤ nD − Ucs; Σ_{t≤Uck} u_{i,k_{m+t}} ≤ Uck + e_im ∀ i, m
- q_ik ≥ w_{i,b_k,s} − w_ids, q_ik ≥ w_ids − w_{i,b_k,s} ∀ i, k, d ∈ D_k∖{b_k}, s ∈ S
- f_ir ≥ a_{i,d_r} (day_off), w_{i,d_r,0} (day_on), 1 − w_{i,d_r,s_r} (shift_on), or w_{i,d_r,s_r} (shift_off) ∀ i, r ∈ R_i
