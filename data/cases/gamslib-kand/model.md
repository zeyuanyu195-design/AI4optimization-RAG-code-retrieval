Sets
- I: raw materials (data/raw_materials.csv: raw_material)
- J: products (data/products.csv: product)
- T: ordered time periods, with t_1 denoting the first period and t_2 the second period (data/periods.csv: period)
- N: scenario tree nodes (data/nodes.csv: node)
- TN ⊆ T × N: time-period to scenario-node membership pairs (data/nodes.csv: period, node)
- E ⊆ N × N: parent-child scenario tree arcs (nn, n) (data/scenario_tree.csv: parent_node, child_node)

Parameters
- c_i: present unit purchase cost of raw material i (raw_materials.csv: purchase_cost)
- a_{j,i}: yield of product j per unit of raw material i processed (yields.csv: yield_rate)
- f_{j,t}: unit outsourcing cost of product j in period t (outsourcing_costs.csv: outsourcing_cost)
- b: total raw-material inventory capacity (parameters.csv: inventory_capacity)
- q_n: conditional branch probability at node n (nodes.csv: conditional_prob)
- d_{n,j}: demand for product j at scenario node n (demands.csv: demand)
- p_n: unconditional probability of scenario node n, defined as p_n = q_n for (t_1, n) ∈ TN and p_n = Σ_{(nn,n)∈E} q_{nn} · q_n for (t_2, n) ∈ TN

Variables
- x_{i,t} ≥ 0, continuous: quantity of raw material i purchased at present for use in period t, ∀ i ∈ I, t ∈ T
- y_{j,t,n} ≥ 0, continuous: quantity of product j outsourced at scenario node n in period t, ∀ j ∈ J, (t, n) ∈ TN

Objective
- min Σ_{i∈I} Σ_{t∈T} c_i · x_{i,t} + Σ_{j∈J} Σ_{(t,n)∈TN} p_n · f_{j,t} · y_{j,t,n}

Constraints
- Inventory capacity: Σ_{i∈I} Σ_{t∈T} x_{i,t} ≤ b
- Scenario demand satisfaction: Σ_{i∈I} a_{j,i} · x_{i,t} + y_{j,t,n} ≥ d_{n,j}, ∀ j ∈ J, (t, n) ∈ TN
