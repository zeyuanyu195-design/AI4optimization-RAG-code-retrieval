Sets
- `A = {1, ..., N_ACTIONS}` (`parameters.csv`): partitioned into `A_Q = [1..q_end]`, `A_S = [q_end+1..s_end]`, `A_B = [s_end+1..N_ACTIONS]`
- `P_cov`, `O_cov(p)` (`coverage_package_options.csv`); `P_cfg`, `O_cfg(p)` (`configuration_package_options.csv`)
- `C = {0, ..., n_chk - 1}`: checkpoints `c` with `ln = c // cpl`, `of = c mod cpl`, leaving set `Lv(c)`, entering set `En(c)`, disabled block `Db(c)`
- `B = {0, ..., n_tb - 1}`: time blocks `T(b)`, ordered pairs `W = {(p, m) in B x B : p != m}`, companion sets `Cp(p, m)`
- `D = [dt_0..dt_1] union union_{c in C} Db(c)`: disabled actions

Parameters
- `w_i`: cost weight of action `i` (`objective_terms.csv`: `score_weight`, 0 if omitted)
- Indexing scalars (`parameters.csv`): `q_end, s_end, n_chk, cpl, s_1, lv_1, lv_s, lv_l, db_s, db_sh, ap_1, ap_s, ap_l, rp_0, rp_s, n_tb, tb_1, tb_sz, tb_st, cb_0, cb_c, cb_sz, cb_st, cb_ps, dt_0, dt_1, u_w, c_w, R_tw`
- `Db(c) = [ls + ln*db_sh .. ls + ln*db_sh + db_s - 1]` with `ls = lv_1 + c*lv_s`; `Lv(c) = [ls .. ls + lv_l - 1] \ Db(c)`
- `AP(c) = [ap_1 + c + t*ap_s : t = 0..ap_l-1]`; `En(c) = {s_1 + c} union AP(c)` if `ln = 0`, else `{s_1 + c} union (AP(c) \ AP(c)[db_s*(ln-1):db_s*ln]) union {rp_0 + db_s*(ln-1) + of + j*rp_s : j = 0..db_s-1}`
- `T(b) = [tb_1 + b*tb_st .. tb_1 + b*tb_st + tb_sz - 1]`; `Cp(p, m) = union_{r=0..cb_c-1} [b_0 + r*cb_st .. b_0 + r*cb_st + cb_sz - 1]` with `b_0 = cb_0 + m*tb_sz + p*cb_ps`

Variables
- `x_i >= 0` continuous (`i in A_Q`); `0 <= x_i <= 1` continuous (`i in A_S`); `x_i in {0, 1}` binary (`i in A_B`)

Objective
- `min sum_{i in A} w_i * x_i`

Constraints
- `sum_{i in O_cov(p)} x_i = 1`, for all `p in P_cov`; `sum_{i in O_cfg(p)} x_i = 1`, for all `p in P_cfg`
- `sum_{i in Lv(c)} x_i - sum_{i in En(c)} x_i = 0`, for all `c in C`
- `sum_{i in T(p)} u_w * x_i - sum_{i in T(m)} u_w * x_i + sum_{i in Cp(p, m)} c_w * x_i <= R_tw`, for all `(p, m) in W`
- `x_i = 0`, for all `i in D`
