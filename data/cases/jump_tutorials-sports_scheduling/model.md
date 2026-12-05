Sets
- M: teams in list order (data/teams.csv: team); f = first team in M
- W = {1, …, T} with T = |M| − 1: weeks of the season (derived)

Parameters
- T = |M| − 1: number of weeks (derived)
- h = ⌊T/2⌋: minimum home games per team (derived)
- o_1, …, o_T: the teams of M \ {f} in list order (opponents in the fixed schedule of team f)

Variables
- x_mnt ∈ {0,1}: 1 if team m hosts team n in week t, ∀ m, n ∈ M, t ∈ W

Objective
- min 0 (feasibility; equivalently 0 · Σ_{m∈M} Σ_{n∈M} Σ_{t∈W} x_mnt)

Constraints
- No self-play: x_mmt = 0, ∀ m ∈ M, t ∈ W
- One game per week: Σ_{n∈M} x_mnt + Σ_{n∈M} x_nmt ≤ 1, ∀ m ∈ M, t ∈ W
- Home balance: h ≤ Σ_{n∈M} Σ_{t∈W} x_mnt ≤ h + 1, ∀ m ∈ M
- Away window: Σ_{n∈M} Σ_{s=t}^{t+2} x_nms ≤ 2, ∀ m ∈ M, t = 1, …, T − 2
- Meet once: Σ_{t∈W} (x_mnt + x_nmt) = 1, ∀ m, n ∈ M, m ≠ n
- Fixed team schedule: x_{f,o_t,t} = 1 for odd t, x_{o_t,f,t} = 1 for even t, ∀ t ∈ W
