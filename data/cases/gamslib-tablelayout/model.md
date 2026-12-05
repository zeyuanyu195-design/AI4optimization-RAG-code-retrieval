Sets
- R: table rows appearing in data/configurations.csv (column row)
- C: table columns appearing in data/configurations.csv (column col)
- H: candidate heights appearing in data/configurations.csv (column height)
- K: set of candidate cell configurations (r, c, w, h) (data/configurations.csv: row, col, width, height)
- RH = {(r, h) ∈ R × H : ∃ (c, w) with (r, c, w, h) ∈ K and ∀ c ∈ C, ∃ (w', h') with (r, c, w', h') ∈ K and nh_{h'} ≤ nh_h}: feasible (row, height) assignments

Parameters
- pw: maximum allowed total table width (data/parameters.csv: page_width)
- nw_w, nh_h: numerical width and height values of configuration entries w, h (data/configurations.csv: width, height)
- m_{r,c,h} = min { nw_w : (r, c, w, h') ∈ K, nh_{h'} ≤ nh_h }: minimum width required by cell (r, c) when row r takes height h, ∀ (r, h) ∈ RH, c ∈ C

Variables
- bRH_{r,h} ∈ {0, 1}, binary: 1 if row r selects height h, ∀ (r, h) ∈ RH
- xRCw_{r,c} ∈ ℝ, continuous: width of cell (r, c), ∀ r ∈ R, c ∈ C
- xCw_c ∈ ℝ, continuous: width of column c, ∀ c ∈ C

Objective
- min Σ_{(r,h)∈RH} nh_h · bRH_{r,h}

Constraints
- Row height selection: Σ_{h:(r,h)∈RH} bRH_{r,h} = 1, ∀ r ∈ R
- Cell width definition: xRCw_{r,c} − Σ_{h:(r,h)∈RH} m_{r,c,h} · bRH_{r,h} = 0, ∀ r ∈ R, c ∈ C
- Column width envelope: xCw_c − xRCw_{r,c} ≥ 0, ∀ r ∈ R, c ∈ C
- Page width limit: Σ_{c∈C} xCw_c ≤ pw
