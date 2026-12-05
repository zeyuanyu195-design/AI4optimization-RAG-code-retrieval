A mining company plans an opencast pit excavation discretized into rectangular blocks arranged across depth levels in an upturned pyramid. Each block has a known estimated net profit (in USD, possibly zero or negative when extraction cost exceeds ore value) earned if the block is excavated.

Soil slope stability requires that pit walls never exceed the maximum safe angle of slip: consequently, a deeper block cannot be excavated unless every block directly above it in the precedence graph is also excavated. Because the precedence constraint matrix is totally unimodular, block extraction decisions are modeled as continuous extraction fractions in the interval [0, 1], with each deeper block's extraction fraction bounded above by the extraction fraction of each overlying block.

Determine the extraction level of every block so as to maximize total net extraction profit (in USD).

Available input files (paths relative to working directory):
- data/blocks.csv — one row per candidate excavation block. Columns: block, profit (estimated net profit or loss in USD).
- data/arcs.csv — one row per precedence pair (block, above_block) indicating that above_block lies directly above block and must be excavated at least to the same extent as block. Columns: block, above_block.
