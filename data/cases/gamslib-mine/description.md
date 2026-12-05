An opencast mining operation plans which blocks to extract from a pyramidal grid of square blocks arranged across ordered depth levels, rows, and columns (with the surface at the first level).

Using the ordered index set of size N for levels, rows, and columns, the complete set of extractable blocks consists of all (level, row, col) triples whose 1-based ordinal positions satisfy ord(level) + ord(row) <= N + 1 and ord(level) + ord(col) <= N + 1. Each block has an estimated metal ore concentration (in percent), and every depth level has a fixed extraction cost per block. Extracting a full block yields revenue equal to its ore concentration percentage divided by 100 multiplied by the full-metal block value, minus its level's extraction cost.

Because of the 45-degree pit wall slope requirement, extracting a block at depth position ord(level) + 1 requires extracting all four overlying neighbor blocks at depth position ord(level) displaced by the directional row and column offsets (for every (level, row, col) with ord(level) + ord(row) <= N and ord(level) + ord(col) <= N, and every neighbor direction, the extraction fraction of the overlying neighbor block must be at least that of the underlying block). Block extraction fractions are modeled as continuous variables bounded between 0 and 1.

Determine the extraction fraction of each block to maximize total net profit.

Available input files (paths relative to working directory):
- data/levels.csv — ordered index labels (used for levels, rows, and columns) and extraction cost per block at each depth level. Columns: level, extraction_cost.
- data/neighbors.csv — four overlying neighbor directions and their ordinal row and column offsets. Columns: direction, row_offset, col_offset.
- data/blocks.csv — estimated metal ore concentration (in percent) for each block in the mine. Columns: level, row, col, ore_concentration_pct.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains full_metal_block_value.
