A service company wants to open a fixed number of facilities, chosen from a list of candidate sites, to serve a group of customers. Every customer has a demand, and serving one unit of a customer's demand from a given candidate site incurs a known unit cost that depends on the site–customer pair. The number of facilities that must be opened is given.

Each customer's demand must be fully covered, but it may be split among several open facilities (decide what fraction of each customer's demand is served by each site). A customer can only be served from a site where a facility is actually opened, and exactly the required number of facilities must be opened.

Decide which candidate sites to open and how to allocate each customer's demand among the open sites so as to minimize the total demand-weighted service cost.

Available input files (paths relative to working directory):
- data/costs.csv — one row per candidate site–customer pair. Columns: location (candidate site id), customer (customer id), unit_cost (cost per unit of demand served from that site).
- data/customers.csv — one row per customer. Columns: customer, demand.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains num_facilities_to_open.
