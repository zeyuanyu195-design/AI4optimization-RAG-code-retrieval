Sets
- R: regions, zone z(r) (regions.csv); TM (region_month.csv); S = {winter, summer, nili}; NT = {protein, starch}; G = {0,…,K−1}
- C (crops.csv): CUP (capped=1), CT (trans=1), CFG (green), CFD (dry), SV_s (season=s), CF (Σ_z feed_cz>0); CN (demand.csv); TR (transfers.csv)

Parameters
- area_r, farm_r, dem_rk, veg_rs (regions); wage_rt (region_month); sc_rp (transfers); y_cr, ind_cr, ub_cr (crop_region); trc_cz, feed_cz (crop_zone)
- lnd_czt, lab_czt, wat_czt (crop_zone_month); p0_c, pm_c, pe_c, q0_c, el_c, ilim_c, xlim_c (demand); rc_c, oc_c, bp_c, los_c, nut_ck, misc_c, pest_c, nf_c, pf_c (crops)
- K, high, low, day, pnfl, ppfl, ptrl, grdf, totmd, prnut, wcap, vmult, fsh, tmult, ps (parameters)
- β_c = p0_c/(q0_c·el_c), α_c = p0_c−β_c q0_c, qs_cg = ((high+g(low−high)/(K−1))p0_c−α_c)/β_c, ws_cg = α_c qs_cg + 0.5β_c qs_cg^2
- yld_ncr = y_cr (n=rc_c or c), oc_c·y_cr (veg-oil); ncs_cr = [y_cr>0](trc_{c,z(r)}·ptrl+misc_c+pest_c+nf_c·pnfl+pf_c·ppfl−ind_cr·bp_c)

Variables
- xc_rc ≥ 0 (≤ ub_cr on CUP); sl_c, nq_cg, fd_rc, tr_crp, an_kr, tl_rt ≥ 0; 0 ≤ im_c ≤ ilim_c, 0 ≤ ex_c ≤ xlim_c, 0 ≤ fl_rt ≤ fsh·farm_r

Objective
- max totmd + Σ_CN(Σ_G ws_cg nq_cg + pe_c ex_c − pm_c im_c) − Σ_{CT,TR} sc_rp tr_crp − Σ_{R,C} ncs_cr xc_rc − Σ_{NT,R} prnut·an_kr − Σ_{R,TM}(fl_rt+tmult·tl_rt)wage_rt·day

Constraints
- sl_n ≤ Σ_{R,C} yld_ncr xc_rc, (1−los_n)sl_n + im_n = ex_n + Σ_G qs_ng nq_ng, Σ_G nq_ng = 1 ∀ n ∈ CN
- Σ_C lnd_{c,z(r),t} xc_rc ≤ area_r, Σ_C (lab_{c,z(r),t}/day)xc_rc ≤ tl_rt+fl_rt ∀ r, t; Σ_{R,C,TM} wat_{c,z(r),t} xc_rc ≤ wcap
- Σ_{SV_s} xc_rc ≤ vmult·veg_rs ∀ s, r; fd_rc = feed_{c,z(r)} xc_rc + [c∈CT]Σ_p(tr_cpr−tr_crp) ∀ r, c ∈ CF
- Σ_CF ps·nut_ck fd_rc + an_kr ≥ dem_rk ∀ k, r; grdf Σ_CFG fd_rc ≤ Σ_CFD fd_rc ∀ r
