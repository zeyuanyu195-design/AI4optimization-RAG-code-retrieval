Sets
- C: containers c (instance.json: containers[].id); J: trades j (trades[].id)
- P' = {p in {2..P} : (exists j in J: s_j = p) or (exists c in C: f_c + 1 = p)}: critical periods; ordered S = sorted({1} U P') of size m defines windows W = {0..m-1} with [sw_i, fw_i) = [S[i], S[i+1]] (fw_{m-1} = P + 1)
- C_i = {c in C : s_c <= sw_i and f_c >= fw_i - 1}: containers available throughout window i in W
- J_i = {j in J : s_j <= sw_i <= f_j}: trades active in window i in W
- A_i = {(c1, c2) : c1 < c2, c1 in C_i, c2 in C_i, c2 in A_{c1}}: ordered adjacent pairs in window i in W; N_i(c) = {c2 in C_i : (min(c, c2), max(c, c2)) in A_i}

Parameters (from data/instance.json)
- P: number of project periods (problem_parameters.num_periods)
- s_c, f_c, A_c: availability start, availability end, and adjacent containers of c in C (containers)
- s_j, f_j, n_j, dmax_j: start period, end period, container demand, and max cluster dispersion of j in J (trades)

Variables
- x_{c,j,i} in {0,1}: 1 if trade j in J_i uses container c in C_i in window i in W
- y_{c1,c2,j,i} in {0,1}: 1 if adjacent pair (c1, c2) in A_i is in the same cluster of trade j in J_i in window i in W
- z_{c,j,i} in {0,1}: 1 if container c in C_i is a cluster flow source for trade j in J_i in window i in W
- f_{c1,c2,j,i} >= 0, f_{c2,c1,j,i} >= 0 (continuous): directed cluster flows on (c1, c2) in A_i for j in J_i, i in W
- 0 <= r_{j,i} <= 1 (continuous): re-assignment indicator for continuing trade j in J_i (s_j < sw_i), i in {1..m-1}

Objective
- Minimize total re-assignments: min sum_{i=1..m-1} sum_{j in J_i : s_j < sw_i} r_{j,i}

Constraints
- Demand: sum_{c in C_i} x_{c,j,i} = n_j, for all i in W, j in J_i
- Capacity: sum_{j in J_i} x_{c,j,i} <= 1, for all i in W (J_i != empty), c in C_i
- Activation & symmetry breaking: z_{c,j,i} <= x_{c,j,i} for all c in C_i; y_{c1,c2,j,i} <= x_{c1,j,i}, y_{c1,c2,j,i} <= x_{c2,j,i}, and y_{c1,c2,j,i} + z_{c2,j,i} <= 1 for all (c1, c2) in A_i, i in W, j in J_i
- Cluster flow balance: n_j * z_{c,j,i} + sum_{c2 in N_i(c)} (f_{c2,c,j,i} - f_{c,c2,j,i}) - x_{c,j,i} >= 0, for all i in W, j in J_i, c in C_i
- Flow capacity: f_{c1,c2,j,i} <= n_j * y_{c1,c2,j,i} and f_{c2,c1,j,i} <= n_j * y_{c1,c2,j,i}, for all i in W, j in J_i, (c1, c2) in A_i
- Dispersion: sum_{c in C_i} z_{c,j,i} <= dmax_j, for all i in W, j in J_i
- Re-assignment: x_{c,j,i} - x_{c,j,i-1} <= r_{j,i} for all c in C_i cap C_{i-1}, and x_{c,j,i} <= r_{j,i} for all c in C_i \ C_{i-1}, for all i in {1..m-1}, j in J_i with s_j < sw_i
