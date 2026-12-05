Sets
- $B = (b_1, \dots, b_n)$: ordered sequence of boxes from left to right (`data/boxes.csv`: `box_id`)
- $O$: set of objects (`data/objects.csv`: `object_id`)
- $L \subseteq O \times O$: ordered pairs $(u, v)$ with `rule_type = immediate_left` (`data/placement_rules.csv`: `first_object`, `second_object`)
- $A \subseteq O \times O$: ordered pairs $(p, q)$ with `rule_type = adjacent` (`data/placement_rules.csv`: `first_object`, `second_object`)

Parameters
- $(x^B_i, y^B_i)$: planar coordinates of box $i \in B$ (`data/boxes.csv`: `x`, `y`)
- $(x^O_j, y^O_j)$: planar coordinates of object $j \in O$ (`data/objects.csv`: `x`, `y`)
- $d_{i,j} = (x^O_j - x^B_i)^2 + (y^O_j - y^B_i)^2$: squared Euclidean distance between box $i \in B$ and object $j \in O$

Variables
- $x_{i,j} \in \{0, 1\}$: 1 if object $j \in O$ is stored in box $i \in B$, 0 otherwise, $\forall i \in B, j \in O$

Objective
- $\min \sum_{i \in B} \sum_{j \in O} d_{i,j} x_{i,j}$

Constraints
- One object per box: $\sum_{j \in O} x_{i,j} = 1, \quad \forall i \in B$
- One box per object: $\sum_{i \in B} x_{i,j} = 1, \quad \forall j \in O$
- Immediate-left boundary exclusion: $x_{b_1, v} = 0, \quad \forall (u, v) \in L$
- Immediate-left implication: $x_{b_{k-1}, u} - x_{b_k, v} \ge 0, \quad \forall (u, v) \in L, \forall k \in \{2, \dots, n\}$
- Left-end adjacency: $x_{b_1, p} - x_{b_2, q} \le 0, \quad \forall (p, q) \in A$
- Interior adjacency: $x_{b_k, p} - x_{b_{k-1}, q} - x_{b_{k+1}, q} \le 0, \quad \forall (p, q) \in A, \forall k \in \{2, \dots, n-1\}$
- Right-end adjacency: $x_{b_n, p} - x_{b_{n-1}, q} \le 0, \quad \forall (p, q) \in A$
