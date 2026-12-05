Sets
- $L$: public library locations, serving both as demand points and as candidate coffee shop sites (`data/libraries.csv`: `library_id`)

Parameters
- $d_{c,b}$: great-circle distance in miles between candidate site $c \in L$ and library $b \in L$, with $d_{c,c} = 0$ and $d_{c,b} = d_{b,c}$ (`data/distances.csv`: `distance_miles`)
- $K$: required number of coffee shops to open (`data/parameters.csv`: `nb_shops`)
- $M_{\text{dist}}$: upper distance validity threshold in miles (`data/parameters.csv`: `max_valid_distance_miles`)

Variables
- $y_c \in \{0, 1\}$: 1 if a coffee shop is opened at candidate site $c \in L$, 0 otherwise, $\forall c \in L$
- $x_{c,b} \in \{0, 1\}$: 1 if library $b \in L$ is assigned to the coffee shop at site $c \in L$, 0 otherwise, $\forall c \in L, b \in L$

Objective
- $\min \sum_{c \in L} \sum_{b \in L} d_{c,b} x_{c,b}$

Constraints
- Exclude invalid links: $x_{c,b} = 0, \quad \forall c \in L, b \in L \text{ such that } d_{c,b} \ge M_{\text{dist}}$
- Link only to open shops: $x_{c,b} - y_c \le 0, \quad \forall b \in L, c \in L$
- Single shop assignment per library: $\sum_{c \in L} x_{c,b} = 1, \quad \forall b \in L$
- Fixed shop count: $\sum_{c \in L} y_c = K$
