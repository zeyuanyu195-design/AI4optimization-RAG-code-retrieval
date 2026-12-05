A government agency designs an optimal infinite-horizon stockpiling and drawdown policy for a strategic petroleum reserve via a discounted Markov decision linear program. Each system state is a pair consisting of an ordered discrete reserve level and a world oil market state (such as normal or disrupted). Starting from index zero for the first reserve state, the physical volume of a reserve state equals its zero-based ordinal position multiplied by the reserve step size. The world oil market transitions between market states from one period to the next according to known Markov transition probabilities, independently of the chosen stockpile action.

In any state (current reserve s, market state i), choosing next-period reserve state s'' changes the reserve by lev(s'') − lev(s). World oil supply is fixed at world_supply minus market state i's supply_disruption, and world oil demand as a function of price p follows d + k · p^(−e), where d is demand_intercept, k is demand_scale, and e is demand_elasticity. Clearing supply net of reserve additions against world demand yields the market-clearing oil price
p(s, s'', i) = (k / (world_supply − supply_disruption_i − d − (lev(s'') − lev(s))))^(1 / e).

The single-period economic cost c(s, s'', i) of transitioning from reserve s to s'' in market state i is the sum of three terms:
- domestic consumer-surplus loss relative to the reference normal_price pn, equal to us_demand_share · [ d · (p(s, s'', i) − pn) + k · (p(s, s'', i)^(1 − e) − pn^(1 − e)) / (1 − e) ];
- net stockpile purchase expenditure (or drawdown revenue if negative), equal to p(s, s'', i) · (lev(s'') − lev(s));
- annual storage holding cost on the ending reserve, equal to storage_cost · lev(s'').

For each state (s, i) and target reserve s'', choose a nonnegative discounted state-action frequency weight z(s, i, s'') such that:
- for every next-period state (s', j), total outflow Σ_{s''} z(s', j, s'') minus discount_factor times expected inflow Σ_{s,i} pr(i, j) · z(s, i, s') equals initial_state_weight;
- in any market state flagged with is_disrupted = 1, the reserve is never allowed to grow: (ord(s'') − ord(s)) · z(s, i, s'') ≤ 0 for all reserve pairs (s, s'').

Minimize the total present value of expected cost Σ_{s,i,s''} c(s, s'', i) · z(s, i, s'').

Available input files (paths relative to working directory):
- data/reserve_states.csv — discrete reserve states in ascending order of volume. Columns: state.
- data/market_states.csv — world oil market states. Columns: market_state, supply_disruption, is_disrupted (1 if disrupted, 0 otherwise).
- data/transitions.csv — Markov transition probabilities between market states. Columns: from_state, to_state, probability.
- data/parameters.csv — scalar parameters. Columns: parameter, value. Contains discount_factor, initial_state_weight, us_demand_share, demand_elasticity, world_supply, demand_intercept, demand_scale, normal_price, storage_cost, reserve_step.
