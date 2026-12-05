Sets
- N: terminal nodes i (instance.json: nodes)
- A: directed service arcs (i, j) (arcs[].from, arcs[].to); N_i^+ = {j in N : (i, j) in A}, N_i^- = {j in N : (j, i) in A}
- K: commodities k (commodities[].id)
- F: heterogeneous vehicle fleet types f (fleet_types[].id)

Parameters (from data/instance.json)
- c_{ij}: unit commodity flow cost on arc (i, j) in A (arcs[].flow_cost)
- o_k, t_k, d_k: origin node, destination node, and shipment demand of commodity k in K (commodities); net node supply w^k_i = d_k if i = o_k, -d_k if i = t_k, and 0 otherwise
- u_f, h_f: per-vehicle freight capacity and per-arc fixed deployment cost of fleet type f in F (fleet_types[].capacity, fixed_cost)

Variables
- x^k_{ij} >= 0 (continuous): flow quantity of commodity k in K routed on arc (i, j) in A
- y^f_{ij} in Z_{>= 0} (integer): number of vehicles of fleet type f in F deployed on arc (i, j) in A

Objective
- Minimize total commodity routing cost plus fixed vehicle deployment cost:
  min sum_{k in K} sum_{(i,j) in A} c_{ij} * x^k_{ij} + sum_{f in F} sum_{(i,j) in A} h_f * y^f_{ij}

Constraints
- Commodity flow conservation: sum_{j in N_i^+} x^k_{ij} - sum_{j in N_i^-} x^k_{ji} = w^k_i, for all k in K, i in N
- Fleet design balance: sum_{j in N_i^+} y^f_{ij} - sum_{j in N_i^-} y^f_{ji} = 0, for all f in F, i in N
- Arc capacity linking: sum_{k in K} x^k_{ij} - sum_{f in F} u_f * y^f_{ij} <= 0, for all (i, j) in A
