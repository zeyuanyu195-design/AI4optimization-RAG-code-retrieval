A logistics planner must choose exactly one candidate depot location from a set of potential facility sites to serve all customers in a region. Once a single depot site is selected, the entire demand of every customer is satisfied from that chosen site at a known customer-to-site satisfaction cost.

Formulate a mixed-integer linear program using binary site-selection indicator variables (selecting exactly one candidate site, equivalent to a special ordered set of type 1 over unit-bounded site indicators summing to one) so as to minimize the total cost of satisfying all customers from the selected depot.

Available input files (paths relative to working directory):
- data/customers.csv — customers whose demand must be served. Columns: customer.
- data/sites.csv — candidate depot locations. Columns: site.
- data/satisfaction_costs.csv — cost of satisfying each customer's demand from each candidate site. Columns: customer, site, cost.
