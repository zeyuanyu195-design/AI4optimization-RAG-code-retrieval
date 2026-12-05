Sets
- S: network stations (network.stations[].id)
- N: reschedulable tasks i with dt_i ≥ t_res and i ∉ C_disr (tasks, disruption)
- Δ = Δ_A ∪ Δ_R: unfinished active and reserve duties δ (active_duties, reserve_duties)
- K^δ: deduplicated feasible completions k for duty δ generated from candidate routes {∅, O_δ} ∪ {[i] : i ∈ N}, where O_δ = [i ∈ tasks_δ : i ∈ N]

Parameters (from data/instance.json)
- t_res: rescheduling time in minutes (disruption.rescheduling_time_minutes)
- ds_i, as_i, dt_i, at_i, rs_i, type_i: endpoints, times, rolling stock, and type of task i ∈ N
- b_δ, e_δ, R_δ, L_δ: crew base, planned end time, route-knowledge stations, and rolling-stock licenses of duty δ
- (s^0_δ, τ^0_δ): duty δ initial station and available time at t_res; H_δ = e_δ + max_overtime_minutes
- τ_taxi(u, v): taxi travel time between stations u and v (network.taxi_connections, symmetric if bidirectional); Δt_min = min_connection_time_minutes
- a^δ_{ik} ∈ {0,1}: 1 if task i ∈ N appears in completion k ∈ K^δ
- c^δ_k: completion cost, equal to 0 if route_k = O_δ and ¬taxi_k and ¬rel_k, else cost_duty_changed + cost_task_reassigned · |{i ∈ route_k : i ∉ O_δ}| + cost_new_transfer · |{(u,v) ∈ pairs(route_k) : (u,v) ∉ pairs(O_δ)}| + cost_taxi · I(taxi_k)
- f_i: cancellation cost of task i ∈ N (cost_cancel_A_to_A if type_i = "A_to_A", else cost_cancel_A_to_B)

Variables
- x^δ_k ∈ {0,1}: 1 if completion k ∈ K^δ is chosen for duty δ ∈ Δ
- y_i ∈ {0,1}: 1 if task i ∈ N is canceled

Objective
- Minimize total duty-completion and task-cancellation cost:
  min Σ_{δ∈Δ} Σ_{k∈K^δ} c^δ_k · x^δ_k + Σ_{i∈N} f_i · y_i

Constraints
- Duty completion selection: Σ_{k∈K^δ} x^δ_k = 1, ∀ δ ∈ Δ
- Task set covering: Σ_{δ∈Δ} Σ_{k∈K^δ} a^δ_{ik} · x^δ_k + y_i ≥ 1, ∀ i ∈ N
