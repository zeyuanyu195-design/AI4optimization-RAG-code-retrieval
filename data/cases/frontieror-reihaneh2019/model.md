Sets
- S = {1, ..., |S|}: candidate delivery sites (instance.json: num_delivery_sites, delivery_sites[].id); N = {0} U S: central depot 0 and delivery sites
- K = {1, ..., |K|}: customers (num_customers, customers[].id)
- V = {1, ..., |V|}: available vehicle tours (num_vehicles)
- E = {(i, j) in N x N : i != j}: directed routing arcs

Parameters (from data/instance.json)
- Q: vehicle capacity (vehicle_capacity)
- d_k: pallet demand of customer k in K (customers[].demand)
- c_{ij}: routing cost on arc (i, j) in E (routing_cost_matrix[i][j])
- f_{ik}: cost of assigning customer k in K to delivery site i in S (assignment_cost_matrix[k-1][i-1])

Variables
- s_{ik} in {0, 1}: 1 if customer k in K is assigned to delivery site i in S
- e^v_{ij} in {0, 1}: 1 if arc (i, j) in E is traversed by vehicle tour v in V
- theta^v_{ik} >= 0, continuous: service-pairing variable equal to 1 iff site i in S is visited on tour v in V and customer k in K is assigned to site i
- q^v_i >= 0, continuous: cumulative quantity delivered upon serving site i in S on vehicle tour v in V

Objective
- Minimize total vehicle routing cost plus customer-to-site assignment cost:
  min sum_{v in V} sum_{(i,j) in E} c_{ij} * e^v_{ij} + sum_{i in S} sum_{k in K} f_{ik} * s_{ik}

Constraints
- Single tour visit per site: sum_{v in V} sum_{i in N \ {j}} e^v_{ij} <= 1, for all j in S
- Single depot departure per tour: sum_{j in S} e^v_{0j} <= 1, for all v in V
- Tour flow conservation: sum_{i in N \ {j}} e^v_{ij} - sum_{i in N \ {j}} e^v_{ji} = 0, for all v in V, j in N
- Lifted MTZ cumulative delivery propagation: q^v_i - q^v_j + sum_{k in K} d_k * s_{jk} + 2Q * e^v_{ij} + Q * e^v_{ji} <= 2Q, for all v in V, i, j in S (i != j)
- Linearization of theta^v_{ik}: s_{ik} - theta^v_{ik} + sum_{j in N \ {i}} e^v_{ij} <= 1, theta^v_{ik} - sum_{j in N \ {i}} e^v_{ij} <= 0, and theta^v_{ik} - s_{ik} <= 0, for all v in V, i in S, k in K
- Cumulative delivery bounds: q^v_i - Q * sum_{j in N \ {i}} e^v_{ij} <= 0 and sum_{k in K} d_k * theta^v_{ik} - q^v_i <= 0, for all v in V, i in S
- Full customer coverage: sum_{v in V} sum_{i in S} theta^v_{ik} = 1, for all k in K
