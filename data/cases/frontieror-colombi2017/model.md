Sets
- V = {0..|V|-1}: directed network nodes j (instance.json: num_nodes), with depot d in V (depot)
- A: directed arcs (i, j) (arcs); delta^+(j) = {(j, k) in A}, delta^-(j) = {(i, j) in A}
- R subseteq A: profitable directed arcs (i, j) (profitable_arcs)
- E_1, E_2: strong and weak incompatibility pairs {i, j} (strong_incompatibilities, weak_incompatibilities); V_bar = {i in V : exists j with {i, j} in E_1 U E_2}

Parameters (from data/instance.json)
- c_{ij}: traversal cost of directed arc (i, j) in A (arcs[][2])
- p_{ij}: one-time service profit of profitable arc (i, j) in R (profitable_arcs[][2])
- cbar_{ij}: penalty cost of overriding weak incompatibility {i, j} in E_2 (weak_incompatibilities[][2])
- t_a in V \ {d}: non-depot endpoint of profitable arc a = (k_a, s_a) in R (s_a if k_a = d else k_a); M = |R|

Variables
- x_{ij} in Z_{>= 0} (integer): number of traversals of arc (i, j) in A
- y_{ij} in {0,1}: 1 if profitable arc (i, j) in R is served
- 0 <= z_i <= 1 (continuous): activity indicator equal to 1 if any profitable arc leaving i in V_bar is served
- 0 <= u_{ij} <= 1 (continuous): penalty indicator equal to 1 if weak incompatibility {i, j} in E_2 is overridden
- f_{ij} >= 0 (continuous): auxiliary depot-connectivity flow on directed arc (i, j) in A

Objective
- Maximize net tour profit (service profit minus travel cost minus weak-incompatibility penalties):
  max sum_{(i,j) in R} p_{ij} * y_{ij} - sum_{(i,j) in A} c_{ij} * x_{ij} - sum_{{i,j} in E_2} cbar_{ij} * u_{ij}

Constraints
- Service traversal: x_{ij} - y_{ij} >= 0, for all (i, j) in R
- Tour Eulerian balance: sum_{(j,k) in delta^+(j)} x_{jk} - sum_{(i,j) in delta^-(j)} x_{ij} = 0, for all j in V
- Tail-node activation: y_{ij} - z_i <= 0, for all i in V_bar, (i, j) in R
- Strong incompatibilities: z_i + z_j <= 1, for all {i, j} in E_1
- Weak incompatibilities: z_i + z_j - u_{ij} <= 1, for all {i, j} in E_2
- Depot connectivity flow balance: sum_{(i,j) in delta^-(j)} f_{ij} - sum_{(j,k) in delta^+(j)} f_{jk} - sum_{a in R : t_a = j} y_a = 0, for all j in V \ {d}
- Connectivity flow capacity: f_{ij} - M * x_{ij} <= 0, for all (i, j) in A
