A food-truck company is planning where to station its burrito trucks across a city for a single operating day so as to maximize daily profit. Candidate truck spots around the city are listed in `round1-day1_truck_node_data.csv`, and buildings with hungry customers (demand nodes) are listed in `round1-day1_demand_node_data.csv`. Placing a truck at any candidate spot for the day incurs a fixed daily operating cost `truck_cost`, while each burrito sold generates revenue `burrito_price` and requires `ingredient_cost` in ingredients.

Customer willingness to walk decreases with distance: `round1-day1_demand_truck_data.csv` lists pairs of customer buildings and candidate truck spots along with `scaled_demand`, the number of burritos sold to customers from that building if that truck spot serves the building. Pairs whose `scaled_demand` is zero win no customers and are excluded from service variables; only pairs with strictly positive `scaled_demand` can serve customers. A building can be served by at most one truck spot, and a building can be served by a truck spot only if a truck is placed at that spot. Map coordinates and building names in the node files are informational metadata and do not enter the optimization constraints.

Decide at which candidate spots to place burrito trucks and which placed truck (if any) serves each customer building to maximize total daily net burrito margin minus total daily truck placement costs.

Available input files (paths relative to working directory):
- data/round1-day1_truck_node_data.csv — candidate truck spots. Columns: index, x, y.
- data/round1-day1_demand_node_data.csv — customer buildings. Columns: index, name, x, y, demand.
- data/round1-day1_demand_truck_data.csv — building-to-truck-spot pairs and distance-scaled demand. Columns: demand_node_index, truck_node_index, distance, scaled_demand.
- data/parameters.csv — scalar parameters (parameter, value): burrito_price, ingredient_cost, truck_cost.
