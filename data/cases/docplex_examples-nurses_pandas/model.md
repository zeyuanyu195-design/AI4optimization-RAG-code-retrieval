Sets
- N: nurses (data/nurses.csv: nurse)
- S: shifts (data/shifts.csv: shift_id)
- V: nurse–day vacation records (data/vacations.csv: nurse, day)
- A: associated nurse pairs (data/associations.csv: nurse_1, nurse_2)
- K: incompatible nurse pairs (data/incompatibilities.csv: nurse_1, nurse_2)

Parameters
- p_i: hourly pay rate of nurse i (data/nurses.csv: pay_rate)
- d_s ∈ {0, …, 6}: day-of-week index of shift s with Monday = 0, …, Sunday = 6 (data/shifts.csv: day)
- st_s, et_s: clock start and end hours of shift s (data/shifts.csv: start_time, end_time)
- m_s: minimum required nurses on shift s (data/shifts.csv: min_req)
- H_max: maximum weekly hours per nurse (data/parameters.csv: max_work_time)
- a_s = 24 · d_s + st_s: absolute weekly start hour of shift s
- e_s = 24 · d_s + et_s + 24 · I[st_s ≥ et_s]: absolute weekly end hour of shift s
- h_s = e_s − a_s: duration in hours of shift s
- O_ov = {(s_1, s_2) ∈ S × S : s_1 < s_2, a_{s_1} < e_{s_2}, a_{s_2} < e_{s_1}}: overlapping shift pairs
- w_avg = (Σ_{s∈S} m_s) / |N|: reference average number of shifts per nurse

Variables
- x_{i,s} ∈ {0, 1}, binary: 1 if nurse i is assigned to shift s, ∀ i ∈ N, s ∈ S
- 0 ≤ t_i ≤ H_max, continuous: weekly hours worked by nurse i, ∀ i ∈ N
- w_i ≥ 0, continuous: number of shifts assigned to nurse i, ∀ i ∈ N
- o_i ≥ 0, continuous: shifts worked above w_avg by nurse i, ∀ i ∈ N
- u_i ≥ 0, continuous: shifts worked below w_avg by nurse i, ∀ i ∈ N

Objective
- min Σ_{i∈N} (p_i · t_i + o_i + u_i)

Constraints
- Non-overlapping shifts: x_{i,s_1} + x_{i,s_2} ≤ 1, ∀ (s_1, s_2) ∈ O_ov, ∀ i ∈ N
- Vacation days off: x_{i,s} = 0, ∀ (i, day) ∈ V, ∀ s ∈ S with d_s = dow(day)
- Nurse team associations: x_{i_1,s} − x_{i_2,s} = 0, ∀ (i_1, i_2) ∈ A, ∀ s ∈ S
- Nurse incompatibilities: x_{i_1,s} + x_{i_2,s} ≤ 1, ∀ (i_1, i_2) ∈ K, ∀ s ∈ S
- Weekly hours accounting: t_i − Σ_{s∈S} h_s · x_{i,s} = 0, ∀ i ∈ N
- Minimum shift staffing: Σ_{i∈N} x_{i,s} ≥ m_s, ∀ s ∈ S
- Shift count accounting: w_i − Σ_{s∈S} x_{i,s} = 0, ∀ i ∈ N
- Fairness deviation balance: w_i − o_i + u_i = w_avg, ∀ i ∈ N
