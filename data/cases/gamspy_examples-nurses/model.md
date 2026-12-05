Sets
- N: nurses (data/nurses.csv: name)
- S: shifts (data/shifts.csv: shift_id)
- P ⊆ N × N: associated nurse pairs (data/associations.csv: nurse1, nurse2)
- I ⊆ N × N: incompatible nurse pairs (data/incompatibilities.csv: nurse1, nurse2)
- V = {(n, s) ∈ N × S : (n, day_s) ∈ vacations.csv}: nurse-shift vacation pairs
- C = {(s_1, s_2) ∈ S × S : ord(s_1) < ord(s_2) ∧ wstart_{s_1} < wend_{s_2} ∧ wstart_{s_2} < wend_{s_1}}: overlapping shift pairs

Parameters
- dow_s ∈ {0,…,6}: weekday index of shift s (`Monday`=0 … `Sunday`=6, from data/shifts.csv: day)
- wstart_s = 24 · dow_s + start_s, wend_s = 24 · dow_s + end_s + 24 · I(start_s ≥ end_s), d_s = wend_s − wstart_s: absolute start, absolute end, and duration in hours of shift s (data/shifts.csv: start_time, end_time)
- req_s: minimum required nurses on shift s (data/shifts.csv: min_req)
- r_n: hourly pay rate of nurse n (data/nurses.csv: pay_rate)
- H_max: maximum weekly hours per nurse (data/parameters.csv: max_weekly_hours)
- μ = (Σ_{s∈S} req_s) / |N|: average required shifts per nurse

Variables
- x_{n,s} ∈ {0,1}: 1 if nurse n is assigned to shift s, ∀ n ∈ N, s ∈ S
- 0 ≤ y_n ≤ H_max, continuous: total weekly hours worked by nurse n, ∀ n ∈ N
- o_n ≥ 0, u_n ≥ 0, continuous: overworked and underworked shift deviations of nurse n above and below μ, ∀ n ∈ N

Objective
- min Σ_{n∈N} (r_n · y_n + o_n + u_n)

Constraints
- Overlapping shift conflicts: x_{n,s_1} + x_{n,s_2} ≤ 1, ∀ n ∈ N, (s_1, s_2) ∈ C
- Vacation exclusions: x_{n,s} = 0, ∀ (n, s) ∈ V
- Pair associations: x_{n_1,s} − x_{n_2,s} = 0, ∀ (n_1, n_2) ∈ P, s ∈ S
- Pair incompatibilities: x_{n_1,s} + x_{n_2,s} ≤ 1, ∀ (n_1, n_2) ∈ I, s ∈ S
- Weekly working hours: y_n − Σ_{s∈S} d_s · x_{n,s} = 0, ∀ n ∈ N
- Minimum shift staffing: Σ_{n∈N} x_{n,s} ≥ req_s, ∀ s ∈ S
- Shift-count deviation balance: Σ_{s∈S} x_{n,s} − o_n + u_n = μ, ∀ n ∈ N
