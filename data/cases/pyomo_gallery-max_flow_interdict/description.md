An adversary wants to disrupt a capacitated directed network that carries flow from a single source node to a single sink node. Each arc has a capacity, and some arcs are marked as attackable. The adversary may attack at most a given number of attackable arcs. After the attack, the network operator routes as much flow as possible from source to sink; flow conservation holds at every intermediate node and no arc may carry more than its capacity. Flow sent through an attacked arc is not physically blocked, but every unit carried on it is penalized: a fixed penalty (in flow units per unit of flow) is subtracted from the operator's delivered amount, which makes using attacked arcs unattractive.

The adversary wants to choose which arcs to attack so that the operator's best achievable net delivered flow is as small as possible. Solve this attacker–operator problem as a single minimization by replacing the operator's inner maximum-flow problem with its linear programming dual (node potentials and arc capacity prices), combined with binary attack decisions.

Available input files (paths relative to working directory):
- data/arcs.csv — one row per directed arc. Columns: start_node, end_node, capacity, attackable (1 if the arc may be attacked, 0 otherwise).
- data/nodes.csv — one row per node. Columns: node, role (source, sink or transshipment).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains attack_budget (maximum number of attacked arcs) and interdiction_penalty_per_unit_flow.
