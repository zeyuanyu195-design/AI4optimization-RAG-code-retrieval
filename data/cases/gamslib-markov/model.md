Sets
- S: ordered discrete reserve states, ord(s) ∈ {1,…,|S|} (data/reserve_states.csv: state)
- I: world oil market states (data/market_states.csv: market_state), subset I_dis = {i ∈ I : is_disrupted = 1}

Parameters
- b, β, g, e, q, d, k, pn, h, Δ_s (data/parameters.csv: discount_factor, initial_state_weight, us_demand_share, demand_elasticity, world_supply, demand_intercept, demand_scale, normal_price, storage_cost, reserve_step)
- dis_i: supply disruption in market state i (market_states.csv: supply_disruption)
- pr_{ij}: transition probability from market state i to j (transitions.csv: probability)
- lev_s = Δ_s · (ord(s) − 1): stockpile volume of reserve state s
- p_{s,s'',i} = (k / (q − dis_i − d − (lev_{s''} − lev_s)))^{1/e}: market-clearing oil price
- c_{s,s'',i} = g · [ d · (p_{s,s'',i} − pn) + k · (p_{s,s'',i}^{1−e} − pn^{1−e}) / (1 − e) ] + p_{s,s'',i} · (lev_{s''} − lev_s) + h · lev_{s''}: single-period expected cost

Variables
- z_{s,i,s''} ≥ 0, continuous: discounted state-action weight for choosing next reserve s'' in state (s,i), ∀ s ∈ S, i ∈ I, s'' ∈ S

Objective
- min Σ_{s∈S} Σ_{i∈I} Σ_{s''∈S} c_{s,s'',i} · z_{s,i,s''}

Constraints
- Discounted Markov balance: Σ_{s''∈S} z_{s',j,s''} − b · Σ_{s∈S} Σ_{i∈I} pr_{ij} · z_{s,i,s'} = β, ∀ s' ∈ S, j ∈ I
- No stockpiling during disruption: (ord(s'') − ord(s)) · z_{s,i,s''} ≤ 0, ∀ i ∈ I_dis, s ∈ S, s'' ∈ S with s'' ≠ s
