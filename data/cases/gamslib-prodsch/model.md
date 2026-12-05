Sets
- Q: quarters in order, q−1 the previous quarter (data/quarters.csv: quarter)
- S: shifts (data/shifts.csv: shift)
- L: production levels in order (data/production_levels.csv: level)

Parameters
- d_q, lc_q, ei_q: demand, leasing cost, initial employment (quarters.csv)
- γ_q: output cap fraction, defined only for flagged quarters (quarters.csv: output_cap_fraction)
- a_l, o_l: crew size and motor output of level l (production_levels.csv: labor, motors)
- F_s, W_s: shift fixed cost and labor cost per employee (shifts.csv)
- mc, sr, hc, fc, ρ (parameters.csv: material_cost, space_rental, hiring_cost, firing_cost, discount_rate)
- δ_q = (1+ρ)^−(ord(q)−1); I^max = Σ_q d_q; P̄ = |S| · max_l o_l

Variables
- p_q ≥ 0 (p_q ≤ γ_q P̄ where defined), inv_q ≥ 0, src_q ≥ 0, h_q ≥ 0, f_q ≥ 0, e_q free, ∀ q ∈ Q
- se_qs free; shift_qs ∈ {0,1}, ∀ q, s
- ss_lqs ≥ 0; ssb_lqs ∈ {0,1}, ∀ l, q, s
- lease ∈ {0,1}

Objective (thousand dollars)
- min Σ_{q∈Q} δ_q · [ mc·p_q + Σ_{s∈S}(F_s·shift_qs + W_s·se_qs) + lc_q·lease + src_q + hc·h_q + fc·f_q ] / 1000

Constraints
- Output: p_q = Σ_{s∈S} Σ_{l∈L} o_l · ss_lqs, ∀ q
- Shift crew: se_qs = Σ_{l∈L} a_l · ss_lqs, ∀ q, s
- Shift link: Σ_{l∈L} ss_lqs = shift_qs, ∀ q, s
- Inventory balance: inv_q = inv_{q−1} + p_q − d_q, ∀ q (inv before first quarter = 0)
- Space rental: src_q ≥ sr · (inv_q − I^max · lease), ∀ q
- Employment: e_q = Σ_{s∈S} se_qs, ∀ q
- Employment balance: e_q = e_{q−1} + h_q − f_q + ei_q, ∀ q (e before first quarter = 0)
- Segment selector: Σ_{l∈L} ssb_lqs = 1, ∀ q, s
- Adjacency: ss_{l−1,qs} + ss_lqs ≤ ssb_{l−2,qs} + ssb_{l−1,qs} + ssb_lqs, ∀ l, q, s (terms with nonexistent levels omitted)
