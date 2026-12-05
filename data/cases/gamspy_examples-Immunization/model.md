Sets
- T: ordered annual periods (data/periods.csv: year)
- I: candidate bonds (data/bonds.csv: bond)

Parameters
- y_0: current calendar year (data/parameters.csv: current_year)
- \tau_t = \text{ord}(t) - 1: elapsed years at period t \in T
- L_t: liability payment at period t (data/periods.csv: liability)
- r_t: continuously compounded spot rate at period t (data/periods.csv: spot_rate)
- c_i = \text{coupon}_i / 100: unit annual coupon of bond i (data/bonds.csv: coupon)
- m_i = \text{maturity\_year}_i - y_0: years to maturity of bond i (data/bonds.csv: maturity_year)
- y_i: yield rate of bond i (data/bonds.csv: yield_rate)
- F_{t,i} = \mathbb{I}(\tau_t = m_i) + c_i \cdot \mathbb{I}(0 < \tau_t \le m_i): cashflow per unit face value of bond i at period t
- PV_i = \sum_{t \in T} F_{t,i} e^{-r_t \tau_t}, \; D_i = \frac{1}{PV_i}\sum_{t \in T} \tau_t F_{t,i} e^{-r_t \tau_t}, \; Q_i = \frac{1}{PV_i}\sum_{t \in T} \tau_t^2 F_{t,i} e^{-r_t \tau_t}: present value, Fisher-Weil duration, and convexity of bond i
- PV_L = \sum_{t \in T} L_t e^{-r_t \tau_t}, \; D_L = \frac{1}{PV_L}\sum_{t \in T} \tau_t L_t e^{-r_t \tau_t}, \; Q_L = \frac{1}{PV_L}\sum_{t \in T} \tau_t^2 L_t e^{-r_t \tau_t}: present value, duration, and convexity of liabilities

Variables
- x_i \ge 0, continuous: face value held in bond i, \forall i \in I

Objective
- \max \sum_{i \in I} \frac{D_i \cdot PV_i \cdot y_i}{PV_L \cdot D_L} x_i

Constraints
- Present value match: \sum_{i \in I} PV_i \cdot x_i = PV_L
- Duration match: \sum_{i \in I} D_i \cdot PV_i \cdot x_i = PV_L \cdot D_L
- Convexity match: \sum_{i \in I} Q_i \cdot PV_i \cdot x_i \ge PV_L \cdot Q_L
