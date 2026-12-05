Sets
- V: ordered set of locations (data/nodes.csv: node), with origin r = first element of V and non-origin subset V_0 = V \setminus \{r\}
- A = \{(i, j) \in V \times V : i \neq j\}: directed inter-location arcs
- F = \{(i, j, k) : (i, j) \in A,\; j \neq r,\; k \in V_0,\; i \neq k\}: multi-commodity arc-destination triples carrying unit connectivity flow from r to destination k

Parameters
- c_{ij}: directed traversal cost on arc (i, j), \forall (i, j) \in A (data/arc_costs.csv: from_node, to_node, cost)

Variables
- x_{ij} \in \{0, 1\}, binary: 1 if directed arc (i, j) is selected in the tour, \forall (i, j) \in A
- 0 \le f_{ijk} \le 1, continuous: flow of commodity k on arc (i, j) from origin r to destination k, \forall (i, j, k) \in F

Objective
- \min \sum_{(i,j) \in A} c_{ij} \cdot x_{ij}

Constraints
- Out-degree: \sum_{j \in V : j \neq i} x_{ij} = 1, \forall i \in V
- In-degree: \sum_{j \in V : j \neq i} x_{ji} = 1, \forall i \in V
- Commodity dispatch at origin: \sum_{j \in V_0 : (r,j,k) \in F} f_{rjk} = 1, \forall k \in V_0
- Commodity absorption at destination: \sum_{i \in V : (i,k,k) \in F} f_{ikk} = 1, \forall k \in V_0
- Intermediate flow conservation: \sum_{j \in V : (j,i,k) \in F} f_{jik} - \sum_{j \in V : (i,j,k) \in F} f_{ijk} = 0, \forall k \in V_0,\; \forall i \in V_0 \setminus \{k\}
- Arc flow linking: f_{ijk} \le x_{ij}, \forall (i, j, k) \in F
