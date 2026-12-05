A venture capital firm is assembling a balanced multi-sector portfolio from a pool of candidate startup projects. Each candidate project may either be selected into the portfolio or omitted, and each selected project contributes specified exposure amounts across multiple market or resource dimensions simultaneously.

Every market dimension has an ideal cumulative target exposure benchmark. Rather than maximizing return, the investment mandate seeks uniform alignment across all dimensions simultaneously by minimizing the worst-case absolute deviation (sector drift) between the portfolio's achieved cumulative exposure and the target benchmark across every dimension. No cardinality or budget limits restrict how many projects are chosen.

Select a subset of candidate projects to minimize the maximum absolute deviation from target exposure across all dimensions.

Available input files:
- `data/items.csv` — candidate projects with columns `item_id, item_name, description`.
- `data/dimensions.csv` — target dimensions with columns `dimension_id, dimension_name, target_value, description`.
- `data/contributions.csv` — project-dimension exposure contributions with columns `item_id, dimension_id, contribution`.
