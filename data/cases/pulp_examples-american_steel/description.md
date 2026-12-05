A steel distributor ships integer tons of steel across a directed rail transportation network connecting producing mills, intermediate transshipment hubs, and regional customer nodes. Each network node has a given steel supply available (positive at mills, zero elsewhere) and a required steel demand (positive at customer destinations, zero elsewhere).

Shipments may only travel along established directed rail arcs. Every arc has a per-ton shipping cost, a contractual minimum shipment floor, and a maximum shipment capacity ceiling, and shipment quantities on each arc must take integer values. At every node in the network, the node's own supply plus total incoming shipments from upstream arcs must be at least its demand plus total outgoing shipments on downstream arcs (allowing unused supply or surplus steel to remain at nodes).

Determine the integer shipment tonnage on each directed rail arc that satisfies all arc bounds and node flow conservation requirements at minimum total transportation cost.

Available input files:
- data/nodes.csv — network nodes with columns: node, supply, demand.
- data/arcs.csv — directed rail links with columns: origin, destination, unit_cost, min_flow, max_flow.
