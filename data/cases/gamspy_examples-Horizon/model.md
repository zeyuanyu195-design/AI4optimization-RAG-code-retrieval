Sets
- T: ordered planning years (data/periods.csv: year), with initial period t_0 (first) and terminal period t_H (last); T_active = T \setminus \{t_H\}
- I: candidate bonds (data/bonds.csv: bond)

Parameters
- y_0: initial calendar year (data/parameters.csv: current_year)
- s: borrowing spread over the reinvestment rate (data/parameters.csv: borrowing_spread)
- B: initial investment budget (data/parameters.csv: initial_budget)
- \tau_t = \text{ord}(t) - 1: elapsed time in years for period t \in T, with H = |T| - 1
- p_i = \text{price}_i / 100: unit purchase price per unit face value of bond i (data/bonds.csv: price)
- c_i = \text{coupon}_i / 100: annual coupon per unit face value of bond i (data/bonds.csv: coupon)
- m_i = \text{maturity\_year}_i - y_0: years to maturity of bond i (data/bonds.csv: maturity_year)
- F_{t,i} = \mathbb{I}(\tau_t = m_i) + c_i \cdot \mathbb{I}(0 < \tau_t \le m_i): cash inflow per unit face value of bond i in period t
- L_t: liability due in period t (data/periods.csv: liability)
- r_t: one-period reinvestment rate in period t (data/periods.csv: reinvestment_rate)

Variables
- x_i \ge 0, continuous: face value of bond i purchased initially, \forall i \in I
- u_t \ge 0, continuous: surplus cash reinvested for one year in period t, \forall t \in T_active
- v_t \ge 0, continuous: cash borrowed for one year in period t, \forall t \in T_active
- R \in (-\infty, +\infty), continuous: terminal horizon return at t_H

Objective
- \max R

Constraints
- Initial cash balance (t = t_0, \tau_t = 0):
  \sum_{i \in I} (F_{t_0,i} - p_i) x_i + v_{t_0} - u_{t_0} = -B
- Intermediate cash balances (\forall t \in T, 0 < \tau_t < H, with predecessor t-1):
  \sum_{i \in I} F_{t,i} x_i + v_t + (1 + r_{t-1}) u_{t-1} - u_t - (1 + r_{t-1} + s) v_{t-1} = L_t
- Terminal cash balance (t = t_H, \tau_t = H, with predecessor t_H - 1):
  \sum_{i \in I} F_{t_H,i} x_i + (1 + r_{t_H-1}) u_{t_H-1} - R - (1 + r_{t_H-1} + s) v_{t_H-1} = L_{t_H}
