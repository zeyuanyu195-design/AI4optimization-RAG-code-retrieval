A vertically integrated forest-products company converts purchased timber logs into intermediate wood products, manufactures chemical and mechanical pulp grades, trades pulp on an external market within specified trade limits, and produces finished paper grades to maximize net operating income.

Timber logs are purchased in tons from multiple log suppliers at a uniform per-ton log price. Processing logs incurs a fixed conversion loss, so total tons of intermediate wood products shipped to pulp mills must equal the log conversion yield multiplied by total tons of logs purchased across all suppliers. Each ton of intermediate wood product shipped to a pulp type incurs both the unit wood-product processing price and a wood-to-pulp unit shipment cost, and the shipment of each wood product to each pulp type must equal that pulp type's wood input requirement per ton multiplied by internal production of that pulp type.

For each pulp type, internal pulp production plus external pulp purchases minus external pulp sales must equal total pulp shipments across all finished paper grades. External pulp purchases and external pulp sales of each pulp type are both priced at that pulp type's market price and cannot exceed their respective upper bounds. Shipping pulp of a given type to a finished paper grade incurs a pulp-to-paper unit shipment cost and must equal that paper grade's pulp input requirement per ton multiplied by production of that paper grade. Production and sales of each finished paper grade earn its unit sales price and must lie between its minimum and maximum market sales bounds. All quantities are nonnegative continuous decisions (in tons).

Determine log purchases, wood-product shipments, pulp production, external pulp purchases and sales, pulp shipments, and paper production to maximize net operating income.

Available input files (paths relative to working directory):
- data/log_suppliers.csv — log supply sources. Columns: supplier.
- data/wood_products.csv — intermediate wood products and unit wood processing prices. Columns: wood_product, wood_price.
- data/pulp_types.csv — pulp grades, market prices, and external trade caps. Columns: pulp_type, pulp_price, max_sales, max_purchase.
- data/paper_types.csv — finished paper grades, sales prices, and sales bounds. Columns: paper_type, sales_price, min_sales, max_sales.
- data/wood_to_pulp.csv — wood input requirements per ton of pulp and unit wood shipment costs. Columns: wood_product, pulp_type, input_req, shipment_cost.
- data/pulp_to_paper.csv — pulp input requirements per ton of paper and unit pulp shipment costs. Columns: pulp_type, paper_type, input_req, shipment_cost.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains log_price, log_yield.
