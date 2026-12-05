A company solicits bids from multiple vendors to procure an exact required total quantity of an item. Each vendor offers one or more contiguous volume segments (brackets) over which incremental unit prices apply. Every offered vendor–segment bracket specifies a minimum total purchase quantity, a positive maximum total purchase quantity, a marginal unit price within that bracket, and an initial setup charge recorded on the first bracket.

Because unit prices on higher brackets apply incrementally above the previous bracket's upper limit, the effective fixed intercept of any consecutive offered segment s+1 of a vendor equals the effective fixed intercept of segment s plus the upper quantity limit of segment s multiplied by the unit price drop from segment s to segment s+1. Under this piecewise-linear cost structure, purchasing a total quantity within bracket (v, s) incurs the bracket's effective fixed intercept plus its marginal unit price times the total quantity purchased from vendor v.

At most one volume segment may be selected per vendor, and if a segment is selected, the purchase quantity on that segment must lie between its minimum and maximum limits (otherwise zero is purchased on that segment). Purchase quantities may be fractional. Determine which vendor brackets to activate and how many units to purchase on each so that total purchases exactly match the company's requirement at minimum total procurement cost.

Available input files (paths relative to working directory):
- data/vendors.csv — candidate vendors. Columns: vendor.
- data/segments.csv — ordered volume segment labels. Columns: segment.
- data/bids.csv — offered vendor–segment brackets (only pairs with positive q_max). Columns: vendor, segment, setup, price, q_min, q_max.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains requirement.
