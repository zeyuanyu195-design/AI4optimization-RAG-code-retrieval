A collection of items is partitioned into disjoint groups, where every item belongs to exactly one group and yields a nonnegative profit while consuming specified nonnegative amounts of several shared resources. Each shared resource has a fixed nonnegative capacity.

Select exactly one item from every group—neither omitting any group nor choosing multiple items from the same group—so that total consumption of each shared resource across all selected items does not exceed that resource's capacity, maximizing the total profit of the selected items.

Available input files:
- `data/instance.json`: JSON object containing `parameters.n_groups`, `parameters.m_resources`, `capacities` (list of resource capacities indexed `0 .. m_resources - 1`), and `groups` (list of group objects with `group_id` and `items`, each item having `item_id`, `profit`, and `weights` list across resources).
