A wedding planner assigns an ordered list of guests—each identified by an uppercase English letter—to reception tables using a set-partitioning formulation over all feasible guest combinations. A candidate table is any non-empty subset of guests (preserving input order) whose size does not exceed the maximum allowed seats per table.

Each candidate table incurs an unhappiness (dispersion) penalty equal to the absolute difference in 26-letter English alphabet positions (A = 1 through Z = 26, equivalently ASCII code distance) between the first guest and the last guest in that table combination; a single-guest table therefore has zero penalty. Every guest must be seated at exactly one chosen table, and the total number of chosen tables cannot exceed the venue's maximum table limit.

Select binary table indicators to seat every guest at exactly one table within the table-count limit while minimizing total unhappiness across all chosen tables.

Available input files:
- data/guests.csv — ordered wedding guests (single uppercase English letters) with column: guest.
- data/parameters.csv — scalar parameters with columns: parameter, value (contains max_tables and max_table_size).
