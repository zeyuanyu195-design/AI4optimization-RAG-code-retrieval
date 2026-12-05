Sets
- V = {0..|V|-1}: network nodes i (instance.json: graph.num_nodes), with depot d in V (depot)
- E: undirected edges e with endpoints {u_e, v_e} (edges[].edge_id, endpoints); E_R = {e in E : is_required}
- delta(i) = {e in E : i in {u_e, v_e}}: edges incident to node i; delta_R(i) = delta(i) cap E_R
- K = {0..|K|-1}: homogeneous vehicles k (fleet.num_vehicles)

Parameters (from data/instance.json)
- Q: vehicle demand capacity (fleet.vehicle_capacity)
- c_e: deadheading traversal cost of edge e in E (edges[].cost)
- c^{serv}_e, q_e: service cost and demand of required edge e in E_R (edges[].service_cost, demand)
- t_e in V \ {d}: designated non-depot endpoint of e in E_R (v_e if u_e = d else u_e); M = |E_R|

Variables
- x^k_e in {0,1}: 1 if vehicle k in K services required edge e in E_R
- y^k_e in Z_{>= 0} (integer): deadheading traversals of edge e in E by vehicle k in K
- p^k_i in Z_{>= 0} (integer): half-degree parity variable at node i in V for vehicle k in K
- f^k_{e,u_e,v_e} >= 0, f^k_{e,v_e,u_e} >= 0 (continuous): auxiliary depot-connectivity flows in both directions along edge e = {u_e, v_e} in E for vehicle k in K

Objective
- Minimize total service cost plus deadheading cost across the fleet:
  min sum_{k in K} sum_{e in E_R} c^{serv}_e * x^k_e + sum_{k in K} sum_{e in E} c_e * y^k_e

Constraints
- Required-edge partitioning: sum_{k in K} x^k_e = 1, for all e in E_R
- Even node degree (Eulerian parity): sum_{e in delta_R(i)} x^k_e + sum_{e in delta(i)} y^k_e - 2 * p^k_i = 0, for all k in K, i in V
- Vehicle capacity: sum_{e in E_R} q_e * x^k_e <= Q, for all k in K
- Depot connectivity flow balance: sum_{e={i,j} in delta(i)} (f^k_{e,j,i} - f^k_{e,i,j}) - sum_{e in E_R : t_e = i} x^k_e = 0, for all k in K, i in V \ {d}
- Connectivity flow capacity on required edges: f^k_{e,u_e,v_e} <= M * (x^k_e + y^k_e) and f^k_{e,v_e,u_e} <= M * (x^k_e + y^k_e), for all k in K, e = {u_e, v_e} in E_R
- Connectivity flow capacity on non-required edges: f^k_{e,u_e,v_e} <= M * y^k_e and f^k_{e,v_e,u_e} <= M * y^k_e, for all k in K, e = {u_e, v_e} in E \ E_R
