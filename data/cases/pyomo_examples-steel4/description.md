A steel mill plans its weekly production quantities (in tons) across multiple steel products that must pass through multiple mill processing stages. Each product yields a known profit per ton produced and is subject to both a minimum weekly sales commitment and a maximum weekly market demand limit.

Every processing stage has a limited number of operating hours available during the week. Each product processes through each stage at a specified production rate measured in tons per hour, so producing one ton of a product consumes the reciprocal of its stage rate in stage operating hours. Determine the weekly tonnage to produce for each steel product so as to maximize total weekly profit without exceeding the available operating hours in any stage and while respecting every product's minimum commitment and market cap.

Available input files (paths relative to working directory):
- data/products.csv — steel products with unit profit, minimum weekly commitment, and maximum market limit. Columns: product, profit, commit, market.
- data/stages.csv — mill processing stages and weekly available operating hours. Columns: stage, available_hours.
- data/rates.csv — processing rate (tons per hour) of each product in each stage. Columns: product, stage, tons_per_hour.
