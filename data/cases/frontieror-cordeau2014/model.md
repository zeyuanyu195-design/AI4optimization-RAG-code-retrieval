Sets
- C = {1..n}: customers (instance.json: parameters.n_customers), with start depot 0 and return depot copy r = n + 1 (depot.index = 0); V^+ = {0} U C U {r}, V_arr = C U {r}
- A = ({0} x C) U {(i, j) in C x C : i != j} U (C x {r}): directed tour arcs; delta^+(i) = {j : (i, j) in A}, delta^-(j) = {i : (i, j) in A}
- P = {0..H-1}: consecutive time periods h with boundaries 0 = T_0 < T_1 < ... < T_H (parameters.H, period_boundaries)

Parameters (from data/instance.json)
- L_{ij}: travel distance on arc (i, j) in A, using depot 0's column for j = r (arcs.distances)
- v_{ijh}: travel speed on arc (i, j) in A during period h in P, using depot 0's column for j = r (arcs.speeds_v_ijh)
- U_h: period duration T_{h+1} - T_h for h < H - 1, and safe horizon tail bound max(T_H - T_{H-1}, T_{max} - T_{H-1}) for h = H - 1

Variables
- x_{ij} in {0,1}: 1 if directed arc (i, j) in A is traversed in the tour
- tau_{ijh} >= 0 (continuous): travel duration spent on arc (i, j) in A during period h in P
- S_{ijh} >= 0 (continuous): cumulative time elapsed in period h in P upon departing customer i in C along arc (i, j) in A
- q_{ih} in {0,1}: 1 if arrival time at node i in V_arr reaches or exceeds boundary T_{h+1}, for h in {0..H-2}

Objective
- Minimize total tour duration from depot departure to return:
  min sum_{(i,j) in A} sum_{h in P} tau_{ijh}

Constraints
- Tour degree equations: sum_{j in delta^+(i)} x_{ij} = 1 for all i in {0} U C, and sum_{i in delta^-(j)} x_{ij} = 1 for all j in V_arr
- Two-customer subtour elimination: x_{ij} + x_{ji} <= 1, for all i, j in C with i < j
- Step-speed arc distance completion: sum_{h in P} v_{ijh} * tau_{ijh} - L_{ij} * x_{ij} = 0, for all (i, j) in A
- Disaggregated period-time conservation at customers: sum_{j in delta^+(k)} S_{kjh} - sum_{i in delta^-(k)} tau_{ikh} - sum_{i in delta^-(k) \ {0}} S_{ikh} = 0, for all k in C, h in P
- Arc-period variable bounds: tau_{ijh} <= U_h * x_{ij} for all (i, j) in A, h in P; and S_{ijh} <= U_h * x_{ij} for all i in C, j in delta^+(i), h in P
- Period-slice regime at arrival nodes (with s_{ih} = sum_{j in delta^+(i)} S_{ijh} for i in C, and s_{rh} = sum_{(a,b) in A} tau_{abh}):
  s_{i,0} <= U_0 for i = r; s_{ih} >= U_h * q_{ih} for all i in V_arr, h in {0..H-2}; s_{ih} <= U_h * q_{i,h-1} for all i in V_arr, h in {1..H-1}; and q_{ih} <= q_{i,h-1} for all i in V_arr, h in {1..H-2}
