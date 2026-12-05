A grid-connected battery storage operator schedules charging and discharging over a discrete multi-period horizon to maximize electricity price-arbitrage profit. Each time step in `tariffs.csv` has duration `dt_h` hours, a grid electricity purchase tariff `import_price` (in monetary units per kWh charged from the grid), and a grid electricity feed-in tariff `export_price` (in monetary units per kWh discharged to the grid).

During each time step `t`, battery charging power `x_ch[t]` and discharging power `x_dis[t]` (both in kW) are non-negative and each bounded above by `p_max_kw`. The battery's end-of-step state of charge `SoC[t]` (in kWh) must remain between zero and usable energy capacity `e_max_kwh`. Charging converts grid power into stored energy with efficiency `eta_ch`, while discharging draws stored energy at factor `1 / eta_dis` per unit of delivered power: starting from initial stored energy `soc_initial_kwh` prior to the first time step, the state of charge satisfies `SoC[0] = soc_initial_kwh + eta_ch * x_ch[0] * dt_h - (1 / eta_dis) * x_dis[0] * dt_h` in the first step and `SoC[t] = SoC[t-1] + eta_ch * x_ch[t] * dt_h - (1 / eta_dis) * x_dis[t] * dt_h` in every subsequent step. At the end of the final time step, `SoC` must be at least `soc_terminal_kwh`.

Determine the charging power, discharging power, and state of charge in every time step so as to maximize total net arbitrage profit over the horizon.

Available input files (paths relative to working directory):
- data/tariffs.csv — time-step electricity tariffs in chronological order. Columns: period, import_price, export_price.
- data/parameters.csv — scalar parameters (parameter, value): dt_h, e_max_kwh, p_max_kw, eta_ch, eta_dis, soc_initial_kwh, soc_terminal_kwh.
