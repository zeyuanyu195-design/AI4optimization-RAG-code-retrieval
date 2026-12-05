Sets
- N: top n_airports airports by total degree (ori + des counts) in flight_rotations_2006-07-01.csv (parameters.csv: n_airports)
- F_0: flights in flight_rotations_2006-07-01.csv with ori ∈ N and des ∈ N; A: aircraft operating ≥ 1 flight in F_0
- F_a^0 ⊆ F_0: retained flights of aircraft a; F_a = F_a^0 ∪ {src_a, snk_a}
- E_a = {(u, v) ∈ F_a × F_a : u ≠ v, (e_u < b_v ∧ d_u = o_v) ∨ (u = src_a ∧ v = snk_a)}
- δ_a^+(u) = {v : (u, v) ∈ E_a}, δ_a^−(v) = {u : (u, v) ∈ E_a}
- D_i = {(a, f) : a ∈ A, f ∈ F_a, o_f = i}, R_i = {(a, f) : a ∈ A, f ∈ F_a, d_f = i}, ∀ i ∈ N

Parameters
- s_a, g_a: start and end airports of aircraft a (starting_positions.csv, ending_positions.csv: airport)
- o_f, d_f: origin and destination of f ∈ F_a (ori, des for f ∈ F_a^0; o_f = g_a, d_f = s_a for src_a, snk_a)
- b_f, e_f: start and end minutes since 00:00 (start_time, end_time for f ∈ F_a^0; 0 for src_a; 1439 for snk_a)
- r_f: revenue of f ∈ F_a^0, summing cost · n_pass from flight_iterinaries.csv (0 if absent)
- α: airport capacity survival fraction (parameters.csv: alpha)

Variables
- x_{a,f} ∈ {0,1}: node f selected for aircraft a, ∀ a ∈ A, f ∈ F_a
- y_{a,u,v} ∈ {0,1}: aircraft a traverses arc (u, v), ∀ a ∈ A, (u, v) ∈ E_a

Objective
- min Σ_{a∈A} Σ_{f∈F_a^0} r_f · (1 − x_{a,f})

Constraints
- Source / sink: Σ_{v∈δ_a^+(src_a)} y_{a,src_a,v} = 1 and Σ_{u∈δ_a^−(snk_a)} y_{a,u,snk_a} = 1, ∀ a ∈ A
- Flow balance: Σ_{v∈δ_a^+(f)} y_{a,f,v} − Σ_{u∈δ_a^−(f)} y_{a,u,f} = 0, ∀ a ∈ A, f ∈ F_a^0
- Linking: x_{a,f} − Σ_{v∈δ_a^+(f)} y_{a,f,v} ≤ 0, ∀ a ∈ A, f ∈ F_a
- Airport caps: Σ_{(a,f)∈D_i} x_{a,f} ≤ α · |D_i| and Σ_{(a,f)∈R_i} x_{a,f} ≤ α · |R_i|, ∀ i ∈ N
