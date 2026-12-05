Sets
- U: set of thermal generating units (data/units.csv: unit)
- K_u = {0, 1, …, m_u}: ordered breakpoint index set for unit u ∈ U, with m_u segments
- B_u = {0, 1, …, G_u − 1}: Gray-code binary bit indices for unit u ∈ U, where G_u = ⌈log_2(m_u)⌉

Parameters
- a_u, b_u, c_u, e_u, f_u: quadratic and sinusoidal valve-point fuel cost parameters of unit u ∈ U (data/units.csv: a, b, c, e, f)
- p^{min}_u, p^{max}_u: minimum and maximum generation limits of unit u ∈ U (data/units.csv: p_min, p_max)
- d, n: total power demand and subintervals per valve cycle (data/parameters.csv: demand, num_subintervals)
- (X_{u,k}, Y_{u,k}): ordered breakpoint power abscissas and fuel-cost ordinates Y_{u,k} = a_u + b_u X_{u,k} + c_u X_{u,k}^2 + |e_u sin(f_u (p^{min}_u − X_{u,k}))| across [p^{min}_u, p^{max}_u] with step π / (f^{eff}_u n)
- O_{u,r} = {k ∈ {1, …, m_u} : bit_r(gray(k)) = 1 ∧ bit_r(gray(k−1)) = 1}, Z_{u,r} = {0} ∪ {k ∈ {1, …, m_u} : bit_r(gray(k)) = 0 ∧ bit_r(gray(k−1)) = 0}, where gray(s) = s ⊕ ⌊s/2⌋, ∀ u ∈ U, r ∈ B_u

Variables
- p^{min}_u ≤ p_u ≤ p^{max}_u, continuous: power output of unit u, ∀ u ∈ U
- F_u ≥ 0, continuous: piecewise-linear fuel cost of unit u, ∀ u ∈ U
- 0 ≤ z_{u,k} ≤ 1, continuous: convex-combination weight at breakpoint k of unit u, ∀ u ∈ U, k ∈ K_u
- g_{u,r} ∈ {0, 1}, binary: Gray-code bit r selecting the active adjacent breakpoint pair for unit u, ∀ u ∈ U, r ∈ B_u

Objective
- min Σ_{u∈U} F_u

Constraints
- System load balance: Σ_{u∈U} p_u = d
- Power interpolation: Σ_{k∈K_u} X_{u,k} · z_{u,k} − p_u = 0, ∀ u ∈ U
- Fuel-cost interpolation: Σ_{k∈K_u} Y_{u,k} · z_{u,k} − F_u = 0, ∀ u ∈ U
- Convexity weights: Σ_{k∈K_u} z_{u,k} = 1, ∀ u ∈ U
- Adjacent-pair SOS2 Gray-code one-bits: Σ_{k∈O_{u,r}} z_{u,k} − g_{u,r} ≤ 0, ∀ u ∈ U, r ∈ B_u
- Adjacent-pair SOS2 Gray-code zero-bits: Σ_{k∈Z_{u,r}} z_{u,k} + g_{u,r} ≤ 1, ∀ u ∈ U, r ∈ B_u
