Sets
- R = {1..n}: customer requests (instance.json: parameters.num_requests_n); V = {0} U R: depot 0 and customer vertices in each region
- T in {P, D}: pickup (P) and delivery (D) tour regions; A = {(i, j) in V x V : i != j}: directed tour arcs
- K = {1..s}: vehicle stacks (parameters.num_stacks_s)

Parameters (from data/instance.json)
- n, s, l: number of requests, number of stacks, and max stack height (parameters.num_requests_n, num_stacks_s, stack_height_l)
- c^P_{ij}, c^D_{ij}: routing cost on directed arc (i, j) in A in pickup and delivery regions (pickup_region.distance_matrix, delivery_region.distance_matrix)

Variables
- x^T_{ij} in {0,1}: 1 if tour T in {P, D} traverses arc (i, j) in A
- o^T_{ij} in {0,1}: 1 if request i precedes request j in tour T in {P, D}, for all i, j in R (i != j)
- z_{ik} in {0,1}: 1 if request i in R is loaded into stack k in K

Objective
- Minimize combined pickup and delivery routing cost:
  min sum_{T in {P,D}} sum_{(i,j) in A} c^T_{ij} * x^T_{ij}

Constraints
- Tour out-degree and in-degree: sum_{j in V : j != i} x^T_{ij} = 1 and sum_{j in V : j != i} x^T_{ji} = 1, for all i in V, T in {P, D}
- Pairwise ordering antisymmetry: o^T_{ij} + o^T_{ji} = 1, for all i, j in R with i < j, T in {P, D}
- Ordering transitivity: o^T_{ij} + o^T_{jq} - o^T_{iq} <= 1, for all distinct i, j, q in R, T in {P, D}
- Tour-to-order and depot-endpoint linking: x^T_{ij} <= o^T_{ij}, x^T_{0i} <= o^T_{ij}, and x^T_{j0} <= o^T_{ij}, for all i, j in R (i != j), T in {P, D}
- Stack assignment: sum_{k in K} z_{ik} = 1, for all i in R
- Stack height capacity: sum_{i in R} z_{ik} <= l, for all k in K
- LIFO stack compatibility: z_{ik} + z_{jk} + o^P_{ij} + o^D_{ij} <= 3, for all i, j in R (i != j), k in K
