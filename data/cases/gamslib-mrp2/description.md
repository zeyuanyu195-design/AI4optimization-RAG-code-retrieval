A manufacturer plans production of a small product family over a horizon of consecutive time buckets using material requirements planning. Each stock-keeping unit (SKU) is either an end item with external demand or a component that is consumed when its parent items are produced, according to a bill of materials (how many units of a component are needed per unit of a parent). Production of an SKU started in one bucket becomes available only after the SKU's lead time (in buckets), and each SKU has an initial inventory on hand.

Material requirement: for every SKU and every bucket, the cumulative quantity of that SKU that has become available (all production started at least a lead time earlier, plus initial inventory) must cover the cumulative external demand up to that bucket plus the cumulative quantity consumed by production of its parents up to that bucket (parents consume components in the bucket in which their production starts).

Lot sizing: whenever an SKU is produced in a bucket, the quantity must be at least its lot size. The quantity is also bounded above by a big-M equal to the larger of the lot size and the SKU's total requirement over the horizon (its own total external demand plus, recursively, the per-parent usage times the total requirement of each parent).

Capacity: some SKUs use shared resources; each produced unit consumes a fraction of a resource's capacity per bucket, and in every bucket the total fraction used of each resource may not exceed one.

To discourage early production, each unit produced in a bucket is charged the number of buckets from that bucket to the end of the horizon (inclusive). Decide production quantities and production indicators to minimize the total charge.

Available input files (paths relative to working directory):
- data/skus.csv — one row per SKU. Columns: sku, lead_time (buckets), lot_size, initial_inventory.
- data/bom.csv — bill of materials. Columns: component, parent, quantity_per_parent.
- data/periods.csv — time buckets in chronological order. Columns: period.
- data/demand.csv — external demand (missing combinations are zero). Columns: sku, period, demand.
- data/resource_usage.csv — resource consumption. Columns: sku, resource, usage_fraction (share of the resource's per-bucket capacity used per unit produced).
