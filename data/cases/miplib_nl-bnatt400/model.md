Sets
- V = {1, ..., n}: active Boolean network nodes (data/parameters.csv: n; data/network_rules.csv: i)
- V_0 = {0} union V: extended node set including constant-zero reference node 0
- M = {0, ..., 7}: 3-input binary truth-table configurations, with bit subsets M_4 = {4, 5, 6, 7}, M_2 = {2, 3, 6, 7}, M_1 = {1, 3, 5, 7}

Parameters
- j_i, k_i, l_i in V_0: first (weight 4), second (weight 2), and third (weight 1) input node indices for node i in V (data/network_rules.csv: j, k, l)
- b_{i,m} in {0, 1}: truth-table output of node i under input configuration m in M (data/network_rules.csv: b0..b7)

Variables
- x_i in {0, 1}, binary: binary state of node i, for all i in V_0
- z_{i,m} in {0, 1}, binary: 1 if node i receives input configuration m, for all i in V, m in M

Objective
- min x_1

Constraints
- Constant zero reference: x_0 = 0
- Unique input configuration: sum_{m in M} z_{i,m} = 1, for all i in V
- Input bit consistency (weight 4): x_{j_i} - sum_{m in M_4} z_{i,m} = 0, for all i in V
- Input bit consistency (weight 2): x_{k_i} - sum_{m in M_2} z_{i,m} = 0, for all i in V
- Input bit consistency (weight 1): x_{l_i} - sum_{m in M_1} z_{i,m} = 0, for all i in V
- Fixed-point output match: x_i - sum_{m in M} b_{i,m} * z_{i,m} = 0, for all i in V
