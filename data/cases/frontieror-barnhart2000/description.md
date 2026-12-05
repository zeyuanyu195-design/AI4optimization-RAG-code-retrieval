A telecommunications operator routes origin-destination commodities over a directed network of nodes and capacitated physical arcs. Each physical arc has a bandwidth capacity and a per-unit flow cost. Each commodity specifies an origin node, a destination node, a bandwidth demand quantity, and a per-unit artificial-arc rejection cost.

Every commodity is unsplittable: its entire demand must either traverse a single directed path of physical arcs from its origin to its destination or take its dedicated uncapacitated artificial arc directly from origin to destination (representing rejection). Total bandwidth demand of commodities routed over any physical arc cannot exceed that arc's capacity. Binary flow conservation holds for every commodity at every node (net outflow equals `1` at the commodity's origin, `-1` at its destination, and `0` at intermediate nodes, counting both physical arcs and the commodity's artificial origin-to-destination arc). Assigning commodity `k` with demand `q_k` to an arc with unit cost `c` contributes `c * q_k` to total cost. Choose binary physical-arc and artificial-arc routing decisions for all commodities to minimize total routing and rejection cost.

Available input files:
- `data/instance.json`: JSON object containing:
  - `network`: dict with `nodes` (list of node IDs) and `arcs` (list of physical arc dicts with `arc_id`, `from_node`, `to_node`, `capacity`, `cost`).
  - `commodities`: dict with `commodity_list` (list of commodity dicts with `commodity_id`, `origin`, `destination`, `demand`, `revenue`, `artificial_arc_cost`).
