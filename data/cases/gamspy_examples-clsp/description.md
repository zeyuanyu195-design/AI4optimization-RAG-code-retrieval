A manufacturer plans multi-period lot sizes and end-of-period inventories for a set of products over an ordered sequence of planning periods using shared production resources. Each product has a known demand in every period, a fixed setup cost incurred whenever any positive quantity of that product is manufactured in a period, and a per-unit inventory holding cost charged on end-of-period stock. Initial inventory prior to the first period is zero, and end-of-horizon inventory at the final period must be zero.

In each period and for each product, ending stock equals the previous period's ending stock (zero in the first period) plus current-period production minus current-period demand. Manufacturing a product in a period requires activating its binary setup indicator, which bounds that period's lot size by the product's cumulative demand over the entire planning horizon. Each shared production resource has a period-specific capacity, and the sum of lot sizes in a period across all products assigned to that resource cannot exceed the resource's capacity. Minimize total setup and inventory holding costs across all products and periods.

Available input files:
- data/products.csv — product cost parameters: product, setup_cost, holding_cost.
- data/periods.csv — ordered planning periods: period.
- data/resources.csv — shared production resources: resource.
- data/product_resources.csv — product–resource usage pairs: product, resource.
- data/demands.csv — product demands by period: product, period, demand.
- data/capacities.csv — resource capacities by period: resource, period, capacity.
