Sets
- S: scheduled daily shifts (data/shifts.csv: shift)
- W: employed workers (data/workers.csv: worker)
- A ⊆ W × S: available (worker, shift) pairs (data/availability.csv: worker, shift)
- A_s = {w ∈ W : (w, s) ∈ A} for s ∈ S; S_w = {s ∈ S : (w, s) ∈ A} for w ∈ W

Parameters
- r_s: number of workers required on shift s ∈ S (data/shifts.csv: requirement)
- τ: relative degradation tolerance on minimum temporary staffing (data/parameters.csv: rel_tol)
- S^* = Σ_{s∈S} max(0, r_s − |A_s|): exact minimum total temporary workers from the primary objective

Variables
- x_{w,s} ∈ {0, 1}, binary: 1 if employed worker w is assigned to shift s, ∀ (w, s) ∈ A
- Slack_s ≥ 0, continuous: extra temporary workers hired for shift s, ∀ s ∈ S
- totSlack ≥ 0, continuous: total temporary workers hired across all shifts
- TotShifts_w ≥ 0, continuous: total shifts assigned to employed worker w, ∀ w ∈ W
- minShift ≥ 0, maxShift ≥ 0, continuous: lower and upper bounds on shifts worked across employed workers

Objective
- min maxShift − minShift

Constraints
- Shift staffing requirement: Σ_{w∈A_s} x_{w,s} + Slack_s = r_s, ∀ s ∈ S
- Total temporary workers: totSlack − Σ_{s∈S} Slack_s = 0
- Primary-objective relative tolerance cap: totSlack ≤ (1 + τ) · S^*
- Worker shift count: TotShifts_w − Σ_{s∈S_w} x_{w,s} = 0, ∀ w ∈ W
- Minimum and maximum workload bounds: minShift − TotShifts_w ≤ 0 and maxShift − TotShifts_w ≥ 0, ∀ w ∈ W
