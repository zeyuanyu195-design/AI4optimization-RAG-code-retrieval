A statistical agency applies Controlled Tabular Adjustments (CTA) to protect confidential cells in a three-dimensional statistical table indexed by rows, columns, and planes before publication. Each dimension includes an explicit marginal total index alongside its interior categories. Only cells with nonzero original values may be adjusted; for every nonzero cell, its published value equals its original unprotected value plus a nonnegative upward adjustment minus a nonnegative downward adjustment.

All three-dimensional adding-up relationships must remain consistent across the published table: for every row–plane slice, the sum of published values across all nonzero cells in that row and plane (including the column-total cell if nonzero) equals twice the published column-total cell; symmetrically, every column–plane slice sums to twice its published row-total cell, and every row–column slice sums to twice its published plane-total cell.

A subset of nonzero cells are designated as confidential and carry strictly positive protection levels. Each confidential cell must be perturbed either upward or downward (selected by a binary direction indicator): if perturbed upward, its upward adjustment must lie between its protection level and a big-M multiple of its protection level while its downward adjustment is forced to zero; if perturbed downward, its downward adjustment must lie between its protection level and the same big-M multiple of its protection level while its upward adjustment is forced to zero. Minimize the sum of upward and downward adjustments across all nonzero cells.

Available input files:
- data/rows.csv — table row indices: row, is_total (1 for the row-total index, 0 otherwise).
- data/columns.csv — table column indices: column, is_total (1 for the column-total index, 0 otherwise).
- data/planes.csv — table plane indices: plane, is_total (1 for the plane-total index, 0 otherwise).
- data/cells.csv — nonzero table cells and confidentiality thresholds: plane, row, column, value, protection_level (0 if non-sensitive).
- data/parameters.csv — scalar parameters (parameter, value): big_m_multiplier.
