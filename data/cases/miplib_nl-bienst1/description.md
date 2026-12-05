A logistics operator plans directed linehaul lane commitments and multicommodity shipment routing across regional sites to minimize peak lane congestion.

Each candidate directed lane `a` from `from_node` to `to_node` can be activated by an amount `x[a]` within `[x_lb, x_ub]`, restricted to either integer or continuous values as specified per lane in `arcs.csv`. Every site must commit total outgoing lane activation equal to its `required_outgoing` target and total incoming lane activation equal to its `required_incoming` target.

Multiple independent product streams (commodities) must be routed from their designated origin sites (`source_node` in `commodities.csv`) through eligible lanes to satisfy signed `net_inflow` requirements (total inflow minus total outflow) at every non-origin site listed in `demands.csv`. A commodity `k` may traverse lane `a` only if `(k, a)` appears in `capacity_multipliers.csv`, and its flow `f[k, a]` on lane `a` cannot exceed `capacity_multiplier * x[a]`. Total flow `F[a]` on each lane sums `f[k, a]` over all eligible commodities on that lane, and a scalar congestion bound `z` must be at least `F[a]` on every lane. Minimize `z` (the maximum total flow carried on any single lane).

Available input files:
- data/nodes.csv: node_id, node_name.
- data/commodities.csv: commodity_id, source_node, commodity_name.
- data/arcs.csv: arc_id, from_node, to_node, x_decision_type, x_lb, x_ub.
- data/degree_requirements.csv: node_id, required_outgoing, required_incoming.
- data/demands.csv: commodity_id, node_id, net_inflow.
- data/capacity_multipliers.csv: commodity_id, arc_id, capacity_multiplier.
