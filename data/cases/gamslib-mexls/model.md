Sets
- F = IM ∪ IR ∪ IS: mine, raw, mill sites, J: markets, owners O on IS (sites.csv)
- C: commodities, subsets CM, CR, CRAW, CRV, CMR, CMS, CRS, CSS, CF, U0, V0 (commodities.csv); tier sets C_m=CM, C_r=CR, C_s=C
- K: (u,s) with k_us > 0 (capacities); P_s: processes p at s ∈ F with units ∈ K and active I/O (a_{res(s),p,s} ≠ 0 on IM)
- P^+_s, P^-_s ⊆ C_{t(s)}: a_cps > 0 or < 0; X: (c,u,v) on IM→IR (CMR, link_com), IM→IS (CMS, link_com∪non-imres), IR→IS (CRS), IS→IS (CSS), IS→J (CF)
- UD: (c,s) ∈ CRAW×(IR∪IS), c ∈ P^-_s; VI: (c,s) ∈ CRV×IS (c ∈ P^-_s) ∪ CF×J; EX: (c,s) ∈ CF×IS, c ∈ P^+_s

Parameters
- k_us = cap·util·rmult, pct_o = oshare (capacities, sites); a_cps (io_coeffs); b_up, mc_p (unit_use); rg_cj (regional_demand)
- ls_c, pd_c, pv_c, pe_c = efac·pv_c, rsh_c, n_c = dem_c − semi_c (commodities); emax, etot, sh, U = scale (parameters)
- d_cj = (rsh_c n_rebars rg_{rebars,j} if rsh_c > 0 else n_c rg_cj) / pscale
- τ_uv = [km_uv>0](f+g·km_uv), τ^p_d = [sd_d>0](f+g·sd_d) at sd_d = min(gulf, pac): (ff,fk) on J and τ^e_s, (rf,rk) otherwise

Variables
- z_ps ≥ 0 (P_s); x_cuv ≥ 0 (X); u_cs ≥ 0 (≤0 on U0, UD); v_cd ≥ 0 (≤0 on V0, VI); e_cs ≥ 0 (EX)

Objective
- min (1/U)[Σ_{IM,P_m} mc_p z_pm + Σ_UD pd_c u_cs + Σ_X τ_uv x_cuv + Σ_VI(τ^p_d+sh·pv_c)v_cd + Σ_EX(τ^e_s−sh·pe_c)e_cs]

Constraints
- Σ_{P_s} a_cps z_ps + Σ_u ls_c x_cus − Σ_v x_csv + u_cs(UD) + v_cs(VI) − e_cs(EX) ≥ 0 ∀ s ∈ F, c ∈ C_{t(s)}
- Σ_{P_s} b_up z_ps ≤ k_us ∀ (u,s) ∈ K; Σ_s x_csj + v_cj ≥ d_cj ∀ c ∈ CF, j ∈ J
- Σ_s e_cs ≤ emax ∀ c ∈ CF; Σ_EX e_cs ≤ etot; Σ_{own=o} x_{pellets,penacol,s} ≤ pct_o k_{pellet,penacol} ∀ o ∈ O; Σ_{isex} x_{pellets,alzada,s} = 0
