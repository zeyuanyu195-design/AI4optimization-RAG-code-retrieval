Sets
- N: network sites (data/nodes.csv: node_id)
- K: product streams / commodities, each with origin s_k in N (data/commodities.csv: commodity_id, source_node)
- A: candidate directed lanes a = (u_a, v_a), with subsets A^+_n = {a in A : u_a = n} and A^-_n = {a in A : v_a = n} (data/arcs.csv: arc_id, from_node, to_node)
- E subseteq K x A: eligible commodity-lane pairs (data/capacity_multipliers.csv: commodity_id, arc_id)
- D subseteq K x N: non-origin commodity-site demand pairs with n != s_k (data/demands.csv: commodity_id, node_id)

Parameters
- tau_a in {integer, continuous}, l_a, u_a_ub: domain type and bounds for lane activation x_a (data/arcs.csv: x_decision_type, x_lb, x_ub)
- r^{out}_n, r^{in}_n: required total outgoing and incoming lane activations at site n (data/degree_requirements.csv: required_outgoing, required_incoming)
- b_{k,n}: required net inflow (inflow minus outflow) of commodity k at site n for (k, n) in D (data/demands.csv: net_inflow)
- M_{k,a} >= 0: flow capacity multiplier of commodity k per unit activation of lane a for (k, a) in E (data/capacity_multipliers.csv: capacity_multiplier)

Variables
- z >= 0, continuous: peak total lane flow across all lanes
- x_a in [l_a, u_a_ub] with domain tau_a: activation commitment on lane a, for all a in A
- F_a >= 0, continuous: total flow across all commodities on lane a, for all a in A
- f_{k,a} >= 0, continuous: flow of commodity k on lane a, for all (k, a) in E

Objective
- min z

Constraints
- Outgoing degree: sum_{a in A^+_n} x_a = r^{out}_n, for all n in N
- Incoming degree: sum_{a in A^-_n} x_a = r^{in}_n, for all n in N
- Lane total flow: F_a - sum_{k : (k,a) in E} f_{k,a} = 0, for all a in A
- Peak congestion: F_a - z <= 0, for all a in A
- Commodity-lane capacity: f_{k,a} - M_{k,a} * x_a <= 0, for all (k, a) in E
- Flow balance: sum_{a in A^-_n : (k,a) in E} f_{k,a} - sum_{a in A^+_n : (k,a) in E} f_{k,a} = b_{k,n}, for all (k, n) in D
