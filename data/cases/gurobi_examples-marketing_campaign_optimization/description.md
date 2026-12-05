A retail bank runs a multi-product marketing campaign across segmented customer clusters. Each individual customer belongs to a known cluster, and predictive response models provide the expected incremental profit and the variable offering cost of pitching each candidate financial product to each customer. From an upstream tactical planning stage, each cluster-product pair has an integer target quota specifying the exact number of customers in that cluster who must receive an offer for that product, along with an initial campaign budget and an approved budget increase correction.

In the operational campaign assignment problem, decide which individual customers in each cluster receive which product offers so as to maximize total expected customer profit. Every cluster-product pair must meet its exact target number of offers, each individual customer may receive at most one product offer across all products, and the total variable offering cost across all assigned offers cannot exceed the adjusted campaign budget (the initial budget plus the budget correction).

Available input files (paths relative to working directory):
- data/customer_offers.csv — one row per (cluster, customer, product) combination. Columns: cluster, customer, product, expected_profit, offering_cost.
- data/cluster_quotas.csv — tactical offer quotas per cluster and product. Columns: cluster, product, target_offers.
- data/parameters.csv — scalar campaign parameters. Columns: parameter, value. Contains initial_budget and budget_correction.
