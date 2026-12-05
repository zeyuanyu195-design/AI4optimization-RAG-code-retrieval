An inventory manager controls a large assortment of stocked items and must choose how often each item is replenished. For practical reasons every item's ordering frequency must be picked from a short menu of allowed frequencies (number of orders placed over the planning cycle), and each item gets exactly one frequency. Ordering an item more often lowers its average cycle stock: the average value tied up in cycle stock for an item equals a cycle-stock factor times the item's annual demand rate multiplied by its unit cost, divided by the chosen number of orders.

The purchasing department can only process a limited number of replenishment orders: the total number of orders over all items cannot exceed the replenishment multiplier times the maximum number of replenishments. Each item's resulting order count must lie between the smallest and largest allowed frequency.

Choose a frequency for every item so that the replenishment workload limit is respected and the total average cycle-stock value over all items is minimized.

Available input files (paths relative to working directory):
- data/items.csv — one row per stocked item. Columns: item, demand_value_rate (annual demand rate times unit cost).
- data/order_frequencies.csv — one row per allowed ordering option. Columns: option, orders (number of orders per cycle for that option).
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains max_replenishments, replenishment_multiplier, cycle_stock_factor.
