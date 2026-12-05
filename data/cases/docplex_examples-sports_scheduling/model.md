Sets
- T = {1, …, 2N}: league teams, with Division 1 = {1, …, N} and Division 2 = {N + 1, …, 2N}
- M = {(i, j) ∈ T × T : i < j}: unordered team pairings
- M_div = {(i, j) ∈ M : j ≤ N or i > N}: intradivisional pairings
- W = {1, …, W_tot}: weeks of the season
- W_1 = {1, …, ⌊W_tot / 2⌋}: first-half weeks of the season

Parameters
- N: number of teams per division (data/parameters.csv: nb_teams_in_division)
- g_intra: games played between each intradivisional pair (data/parameters.csv: nb_intra_divisional)
- g_inter: games played between each interdivisional pair (data/parameters.csv: nb_inter_divisional)
- W_tot = (N − 1) · g_intra + N · g_inter: total weeks in the season
- h_min = ⌊W_tot / 3⌋: minimum first-half intradivisional games per team
- r_{i,j} = g_intra if (i, j) ∈ M_div else g_inter: required season games for pair (i, j) ∈ M

Variables
- x_{i,j,w} ∈ {0, 1}, binary: 1 if pairing (i, j) plays in week w, ∀ (i, j) ∈ M, w ∈ W

Objective
- max Σ_{(i,j)∈M_div} Σ_{w∈W} w^2 · x_{i,j,w}

Constraints
- Season series count: Σ_{w∈W} x_{i,j,w} = r_{i,j}, ∀ (i, j) ∈ M
- One game per team per week: Σ_{(i,j)∈M : i=t or j=t} x_{i,j,w} = 1, ∀ w ∈ W, ∀ t ∈ T
- No consecutive-week rematches: x_{i,j,w} + x_{i,j,w+1} ≤ 1, ∀ w ∈ {1, …, W_tot − 1}, ∀ (i, j) ∈ M
- First-half intradivisional quota: Σ_{w∈W_1} Σ_{(i,j)∈M_div : i=t or j=t} x_{i,j,w} ≥ h_min, ∀ t ∈ T
