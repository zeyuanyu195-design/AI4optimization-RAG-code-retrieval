A pasta manufacturer plans how much of each product to manufacture in-house ("inside") versus procure from external subcontractors ("outside") so that customer demand for every product is satisfied at minimum total cost.

In-house production incurs a lower unit production cost per product, but each unit manufactured internally consumes fixed amounts of scarce internal raw-material resources whose total usage cannot exceed available resource capacities. External production incurs a higher unit procurement cost per product, consumes none of the company's internal resources, and has unlimited availability. Production and procurement quantities may be fractional.

Determine nonnegative inside and outside quantities for each product to meet or exceed all product demands without exceeding any internal resource capacity, while minimizing total combined inside and outside cost.

Available input files:
- data/products.csv — product catalog, customer demands, and unit inside/outside costs. Columns: product, demand, inside_cost, outside_cost.
- data/resources.csv — internal raw-material capacities. Columns: resource, capacity.
- data/consumptions.csv — internal resource usage per unit of inside production. Columns: product, resource, consumption.
