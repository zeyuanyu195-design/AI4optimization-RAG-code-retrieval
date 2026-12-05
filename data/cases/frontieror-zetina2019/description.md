A logistics or telecommunications operator designs a directed network over a set of nodes and candidate directed arcs to route multiple commodities. Each commodity is specified by an origin node, a destination node, and a total demand quantity that must be shipped from origin to destination.

Installing a candidate arc incurs a one-time fixed cost and allows unlimited flow across any number of commodities, whereas uninstalled arcs carry zero flow. Routing a fraction of a commodity's demand along an installed arc incurs a transportation cost equal to the commodity's demand multiplied by its commodity-specific unit arc cost and the routed demand fraction.

At every node and for every commodity, total incoming fractional flow minus total outgoing fractional flow must equal -1 at the origin, +1 at the destination, and 0 at all intermediate nodes. Decide which candidate arcs to install and how to route fractional commodity flows so as to minimize the sum of fixed arc installation costs and total commodity routing costs.

Available input files:
- `data/instance.json`: JSON object containing `num_nodes`, `num_commodities`, `arcs` (list of `[i, j]` 0-indexed directed node pairs), `fixed_costs` (mapping `"i_j"` to fixed arc cost), `variable_costs` (mapping `"i_j"` to list of unit routing costs per commodity `0 .. num_commodities - 1`), and `commodities` (list of objects with `origin`, `destination`, and `demand`).
