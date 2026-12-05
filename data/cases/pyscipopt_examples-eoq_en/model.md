Sets
- I: stocked items (data/items.csv: item)
- \mathcal{K} = \{0, 1, \dots, K - 1\}: piecewise-linear grid indices, where K = \text{num\_breakpoints} (data/parameters.csv)

Parameters
- F_i: fixed ordering cost of item i, \forall i \in I (data/items.csv: ordering_cost)
- h_i: holding cost per unit and time of item i, \forall i \in I (data/items.csv: holding_cost)
- d_i: demand rate of item i, \forall i \in I (data/items.csv: demand)
- u_i: unit weight of item i, \forall i \in I (data/items.csv: unit_weight)
- W, a_0, a_K, K: shared order-weight limit, cycle-time grid bounds, and breakpoint count (data/parameters.csv: weight_capacity, cycle_time_lb, cycle_time_ub, num_breakpoints)
- \Delta = (a_K - a_0) / K: uniform grid step
- a_{ik} = a_0 + \Delta \cdot k: cycle-time breakpoint k for item i, \forall i \in I,\; k \in \mathcal{K}
- b_{ik} = F_i / a_{ik} + \tfrac{1}{2} h_i d_i a_{ik}: convex EOQ cost rate of item i at breakpoint a_{ik}, \forall i \in I,\; k \in \mathcal{K}

Variables
- x_i \ge 0, continuous: replenishment cycle time of item i, \forall i \in I
- c_i \ge 0, continuous: approximated ordering-and-holding cost rate of item i, \forall i \in I
- 0 \le \lambda_{ik} \le 1, continuous: convex combination weight on breakpoint k for item i, \forall i \in I,\; k \in \mathcal{K}

Objective
- \min \sum_{i \in I} c_i

Constraints
- Convexity weights: \sum_{k \in \mathcal{K}} \lambda_{ik} = 1, \forall i \in I
- Cycle-time interpolation: \sum_{k \in \mathcal{K}} a_{ik} \cdot \lambda_{ik} - x_i = 0, \forall i \in I
- Cost-rate interpolation: \sum_{k \in \mathcal{K}} b_{ik} \cdot \lambda_{ik} - c_i = 0, \forall i \in I
- Shared order-weight capacity: \sum_{i \in I} u_i d_i \cdot x_i \le W
