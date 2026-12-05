An oil refinery purchases crude oils up to daily availability limits and refines them through distillation, reforming, catalytic cracking, and blending to maximize daily profit across commercial end products.

Total crude distilled cannot exceed daily distillation capacity; each barrel of crude separates into fixed barrel yields of light/medium/heavy naphthas, light/heavy oils, and residuum (remainder is waste). Distilled naphthas are split between motor-fuel blending and a catalytic reformer (capped at daily reforming capacity) that converts each naphtha into reformed gasoline at its reforming yield. Distilled light and heavy oils are split among jet-fuel blending, fuel-oil blending, and a catalytic cracker (capped at daily cracking capacity) that jointly yields cracked oil and cracked gasoline. Reformed gasoline and cracked gasoline are completely blended into motor fuels; cracked oil goes to jet fuel and fuel oil; residuum is split among lube-oil processing (yielding lube oil at a fixed factor, with daily lube-oil output bounded between minimum and maximum limits), jet fuel, and fuel oil.

Premium and regular motor fuels equal the sum of their blended motor-fuel components, satisfy linear volume-weighted minimum octane ratings, and keep premium output at least a required fraction of regular output. Jet fuel equals the sum of its blended oil streams and satisfies a linear volume-weighted maximum vapor pressure. Fuel oil consumes fixed barrel shares of each oil stream per barrel produced. All variables are continuous.

Available input files:
- data/crudes.csv — crude, buy_limit (barrels/day).
- data/yields.csv — process (distillation, reforming, cracking), input_stream, output_stream, yield.
- data/blending_components.csv — component, group (motor_fuel or oil), octane, vapor_pressure, fuel_oil_share.
- data/end_products.csv — product, profit (dollars/barrel), min_output, max_output, min_octane.
- data/parameters.csv — parameter, value (distill_cap, reform_cap, crack_cap, lube_oil_factor, pmf_rmf_ratio, jet_fuel_max_vapor_pressure).
